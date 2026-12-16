"""
What a course loses when it leaves the classroom: the timetable, the dates, the logo, and the
notion of class sessions. Online, a course is read chapter by chapter, at the reader's pace.

Used by scripts/import_decks.py and scripts/build_xr.py, on the slide decks and on the reading
blocks alike, so the presentation mode and the reading pages say the same thing.
"""

import re

MONTHS = "janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre"
DAYS = "lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche"
CLOCK = r"(?:[01]?\d|2[0-3])h\d{2}"
DATE = rf"(?:\d{{1,2}}/\d{{1,2}}/20\d\d|\d{{1,2}} (?:{MONTHS})(?: 20\d\d)?)"


# --- timetable and dates ----------------------------------------------------------------------
def strip_schedule(s: str) -> str:
    # Agenda tables: drop the « Heure » column.
    def agenda(m):
        t = m.group(0)
        t = t.replace("<th>Heure</th>", "", 1)
        return re.sub(r"(<tr[^>]*>)<td>[^<]*</td>", r"\1", t)

    s = re.sub(r'<table class="tbl agenda">[\s\S]*?</table>', agenda, s)
    # Chips and step titles that are only a time or a time range.
    s = re.sub(rf'<span class="chip tag ?">{CLOCK}\s*[–-]\s*{CLOCK}</span>', "", s)
    s = re.sub(rf"<h4>{CLOCK}</h4>", "", s)
    # Pause boxes, reprise, the length of the class.
    s = re.sub(rf"De <b>{CLOCK} à {CLOCK}</b>, ", "Un quart d’heure, ", s)
    s = re.sub(rf"([Rr]eprise) à {CLOCK}", r"\1", s)
    s = re.sub(rf",? de {CLOCK} à {CLOCK}", "", s)
    s = re.sub(rf"\s*{CLOCK}\s*[–-]\s*{CLOCK}", "", s)
    # Appointments: « rendez-vous : jeudi 29 octobre, 14h30, … », « Mercredi 14/10/2026, 08h30 ».
    s = re.sub(rf"(?i:\s*:?\s*(?:{DAYS}) {DATE}(?:\s*,\s*{CLOCK})?\s*,?)", "", s)
    s = re.sub(rf"<p>(?:{DAYS.title()}) <b>{DATE}</b>, {CLOCK}, ", "<p>", s, flags=re.I)
    s = re.sub(rf"(Prochain rendez-vous) · {DATE}(</div><div class=\"bd\">)Ensuite, \d{{1,2}}/\d{{1,2}} : ", r"\1\2Ensuite, ", s)
    # Dated next sessions and deadlines.
    s = re.sub(rf"((?:[Pp]rochaine|[Dd]ernière) séance) · {DATE}", r"\1", s)
    s = re.sub(r"((?:Prochaine|Dernière) séance) · \d{2}/\d{2}\b", r"\1", s)
    s = re.sub(rf"\s*\({DATE}\)", "", s)
    s = re.sub(r'À rendre le(</div><div class="bd"><p[^>]*>)\d{1,2}/\d{1,2}/20\d\d', r"À rendre\1Avant le chapitre suivant", s)
    s = re.sub(rf"Rendu le {DATE}", "À rendre", s)
    s = re.sub(rf"livré le (<b>)?{DATE}(</b>)?", "livré à la fin du cours", s)
    s = re.sub(rf"(\d+) semaines, un (?:{DAYS}) par semaine, du {DATE} au {DATE}", r"\1 chapitres", s)
    s = re.sub(rf"Une seule semaine est supprimée : le {DATE}, férié \([^)]*\)\. ", "", s)
    return s


def leftover_dates(s: str):
    visible = re.sub(r"<(script|style|svg)[\s\S]*?</\1>", "", s)
    visible = re.sub(r"<[^>]+>", " ", visible)
    # Clock times have two-digit hours (08h30); « 1h30 » or « 4h30 » is a length, and stays.
    return re.findall(rf".{{0,50}}(?:\b(?:[01]\d|2[0-3])h\d{{2}}\b|\b\d{{1,2}}/\d{{1,2}}/20\d\d\b).{{0,30}}", visible)


# --- logo -----------------------------------------------------------------------------------
def strip_logo(s: str) -> str:
    s = re.sub(r'<div class="av">\s*<span class="mono">[^<]*</span>\s*</div>', "", s)
    return re.sub(r'<span class="mark">[^<]*</span>', "", s)


# --- sessions become chapters ---------------------------------------------------------------
# Longest forms first; French gender changes with the noun (la séance → le chapitre).
CHAPTER_RULES = [
    (r"\bde la prochaine séance\b", "du chapitre suivant"),
    (r"\bà la prochaine séance\b", "au chapitre suivant"),
    (r"\bla prochaine séance\b", "le chapitre suivant"),
    (r"\bLa prochaine séance\b", "Le chapitre suivant"),
    (r"\bProchaine séance\b", "Chapitre suivant"),
    (r"\bprochaine séance\b", "chapitre suivant"),
    (r"\bde la séance précédente\b", "du chapitre précédent"),
    (r"\bla séance précédente\b", "le chapitre précédent"),
    (r"\bséance précédente\b", "chapitre précédent"),
    (r"\bSéance précédente\b", "Chapitre précédent"),
    (r"\bde la séance suivante\b", "du chapitre suivant"),
    (r"\bla séance suivante\b", "le chapitre suivant"),
    (r"\bséance suivante\b", "chapitre suivant"),
    (r"\bde la dernière séance\b", "du dernier chapitre"),
    (r"\bla dernière séance\b", "le dernier chapitre"),
    (r"\bDernière séance\b", "Dernier chapitre"),
    (r"\bdernière séance\b", "dernier chapitre"),
    (r"\bde la première séance\b", "du premier chapitre"),
    (r"\bla première séance\b", "le premier chapitre"),
    (r"\bPremière séance\b", "Premier chapitre"),
    (r"\bpremière séance\b", "premier chapitre"),
    (r"\bde la séance\b", "du chapitre"),
    (r"\bà la séance\b", "au chapitre"),
    (r"\bÀ la séance\b", "Au chapitre"),
    (r"\bla séance\b", "le chapitre"),
    (r"\bLa séance\b", "Le chapitre"),
    (r"\bcette séance\b", "ce chapitre"),
    (r"\bCette séance\b", "Ce chapitre"),
    (r"\bune séance\b", "un chapitre"),
    (r"\bUne séance\b", "Un chapitre"),
    (r"\bdes séances\b", "des chapitres"),
    (r"\baux séances\b", "aux chapitres"),
    (r"\bséances\b", "chapitres"),
    (r"\bSéances\b", "Chapitres"),
    (r"\bséance\b", "chapitre"),
    (r"\bSéance\b", "Chapitre"),
]


def chapters(s: str) -> str:
    for old, new in CHAPTER_RULES:
        s = re.sub(old, new, s)
    return s


def online(s: str) -> str:
    """Everything at once: no timetable, no dates, no logo, chapters instead of sessions."""
    s = chapters(strip_logo(strip_schedule(s)))
    # A renamed first session can read « Devenir X : devenir X »; keep one.
    # Only inside the <title> and the header title, where it occurs: a free pattern on the
    # whole page backtracks for minutes on the embedded images.
    def dedupe(m):
        return re.sub(r"([^—:]{12,}?) : \1$", r"\1", m.group(2), flags=re.I).join((m.group(1), m.group(3)))

    s = re.sub(r'(<title>|<div class="ttl">)([^<]{0,300})(</)', dedupe, s)
    return s.replace('<span class="chip ">Inaugurale</span>', "")
