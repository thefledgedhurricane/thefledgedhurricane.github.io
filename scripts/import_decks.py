"""
Import the slide-deck courses into the site, without the institution's branding.

Reads the session decks (1_Cours/Sxx_*.html) and the course index of each source folder,
writes rebranded copies to public/cours/<course>/ and a course description to
content/decks/<course>.json. The source folders are only read, never modified.

    python scripts/import_decks.py "E:/Projects/Teaching/Courses 2026-2027"
"""

import html
import json
import re
import sys
import unicodedata
from pathlib import Path

from deck_lessons import deck_css, drop_exam_slides, extract_blocks
import ia_essentiel
import ia_slides
from online_terms import chapters, leftover_dates, online

ROOT = Path(__file__).resolve().parent.parent
OUT_DECKS = ROOT / "public" / "cours"
OUT_JSON = ROOT / "content" / "decks"
CSS_OUT = ROOT / "src" / "styles" / "deck-base.css"
# Sessions written for the site (no slides): content/authored/<course>/<slug>.json
AUTHORED = ROOT / "content" / "authored"

COURSES = [
    {
        "folder": "M115 - Algorithmique_et_Programmation",
        "code": "M115",
        "source_title": "Algorithmique et Programmation",
        "id": "algorithmique-programmation",
        "title": "Algorithmique et programmation",
        "level": "debutant",
        "hoursPerSession": 3,
        "prerequisites": [
            "Aucune expérience de la programmation",
            "Savoir utiliser un ordinateur : fichiers, dossiers, navigateur",
            "Les mathématiques du lycée",
        ],
        "description": "Du problème à l’algorithme, puis au code : variables, conditions, boucles, fonctions, "
        "récursivité et complexité, mis en pratique en C et en Python.",
        "retitle": {
            "s08-ds1-et-langage-c": ("s08-premiers-pas-en-c", "Premiers pas en C",
                                     "Chaîne de compilation, types, printf et scanf"),
            "s14-revision-examen-et-bilan": ("s14-revision-et-bilan", "Révision et bilan",
                                             "Révision éclair, pièges à éviter, bilan du cours"),
        },
    },
    {
        "folder": "M355 - Intelligence Artificielle 1",
        "code": "M355",
        "source_title": "Intelligence Artificielle 1",
        "id": "intelligence-artificielle",
        "title": "Intelligence artificielle : les fondements",
        "level": "intermediaire",
        "hoursPerSession": 3,
        "prerequisites": [
            "Programmer en Python : fonctions, listes, dictionnaires",
            "Structures de données : piles, files, graphes",
            "Probabilités et statistiques de base",
        ],
        "description": "Représenter un problème et le résoudre par la recherche, jouer avec minimax et alpha-bêta, "
        "puis apprendre à partir des données : la régression, la classification sous toutes ses formes, "
        "l’évaluation des modèles et l’apprentissage non supervisé, jusqu’aux espaces latents.",
        # Operations research (and the revision session built around it) left the course;
        # supervised and unsupervised learning get the room, with sessions written for the site.
        "skip": {"s12-recherche-operationnelle", "s13-synthese-revision"},
        "order": [
            "s01-introduction-ia", "s02-representation-recherche-aveugle", "s03-recherche-informee",
            "s04-programmation-dynamique", "s05-jeux-minimax", "s06-jeux-alpha-beta",
            "s08-aa-regression", "regression-approfondie", "classification-regression-logistique",
            "s09-aa-svm-knn-arbres", "classification-bayes-ensembles", "s11-evaluation-modeles",
            "s10-aa-non-supervise", "non-supervise-representations",
        ],
        "retitle": {
            "s08-aa-regression": (None, "Apprentissage supervisé : la régression",
                                  "Types d’apprentissage, régression linéaire, moindres carrés, descente de gradient"),
            "s09-aa-svm-knn-arbres": (None, "Classification (2) : KNN, arbres, SVM",
                                      "Voisins, arbres de décision, marges et noyaux, forêts aléatoires"),
            "s10-aa-non-supervise": (None, "Non supervisé (1) : k-means, ACP, anomalies",
                                     "Clustering par k-means, réduction de dimension, détection d’anomalies"),
        },
        "parts": {
            "s08-aa-regression": "Apprentissage supervisé", "regression-approfondie": "Apprentissage supervisé",
            "classification-regression-logistique": "Apprentissage supervisé",
            "s09-aa-svm-knn-arbres": "Apprentissage supervisé", "classification-bayes-ensembles": "Apprentissage supervisé",
            "s11-evaluation-modeles": "Apprentissage supervisé",
            "s10-aa-non-supervise": "Apprentissage non supervisé", "non-supervise-representations": "Apprentissage non supervisé",
        },
    },
    {
        "folder": "M356 - Programmation_Orientee_Objet",
        "code": "M356",
        "source_title": "Programmation Orientée Objet",
        "id": "programmation-orientee-objet",
        "title": "Programmation orientée objet",
        "level": "intermediaire",
        "hoursPerSession": 3,
        "prerequisites": [
            "Les bases de la programmation : variables, conditions, boucles, fonctions",
            "Avoir écrit de petits programmes en C ou en Python",
        ],
        "description": "Classes, encapsulation, associations, héritage, polymorphisme et interfaces en Java, "
        "puis C++, Python, concurrence, interfaces graphiques, JDBC et un projet complet.",
        "retitle": {
            "s07-cc-exceptions": ("s07-exceptions", "Les exceptions",
                                  "try/catch/finally, throw, exceptions personnalisées"),
            "s15-examen-livraison-bilan": ("s15-livraison-et-bilan", "Livraison et bilan",
                                           "Méthode, livraison du projet, bilan et révision comparative"),
        },
    },
    {
        "folder": "SUP351 - Developpement_avance_des_applications",
        "code": "SUP351",
        "source_title": "Développement avancé des applications",
        "id": "developpement-logiciel-professionnel",
        "title": "Développement logiciel professionnel",
        "level": "intermediaire",
        "hoursPerSession": 3,
        "prerequisites": [
            "Programmer avec aisance dans un langage : Java, Python ou JavaScript",
            "La programmation orientée objet",
            "Les bases du web : HTTP, HTML, appeler une API",
        ],
        "description": "Les pratiques qui font passer du code qui marche au logiciel qu’une équipe peut faire vivre : "
        "Git et GitHub, code propre, architecture et API, tests, sécurité, CI/CD et Docker, l’IA comme outil, "
        "la conduite de projet agile, la documentation et la maintenance.",
        # The degree-project session and the in-class demo day belong to the school year.
        "skip": {"s10-preparer-son-pfe", "s12-demo-entretiens-bilan"},
        # Classroom logistics: room exercises, the dated calendar, grading, team forming, demo day.
        "drop_slides": {
            "Placez-vous dans la salle", "Le calendrier : 12 jeudis", "Évaluation (proposition)",
            "Les règles du jeu", "Atelier : formez vos équipes", "Pitch éclair : 1 minute par équipe",
            "La démo du 07/01 : la check-list",
        },
        # Session numbers and progress bars count the sessions published online.
        "recount": True,
        "mark": "DL",
        "retitle": {
            "s01-seance-inaugurale": ("s01-devenir-developpeur-professionnel",
                                      "Devenir un développeur professionnel",
                                      "Les profils IT, le plan du cours, le travail en équipe et le projet fil rouge"),
        },
    },
    {
        # Sessions 1 to 6 are written from the course book (scripts/authored/web_book.py);
        # the two SUP231 decks close the course: a full recap, then React.
        "folder": "SUP231 - Framework Web",
        "code": "SUP231",
        "source_title": "Framework Web",
        "id": "developpement-web-101",
        "title": "Développement web : les bases",
        "level": "debutant",
        "hoursPerSession": 3,
        "prerequisites": [
            "Aucune expérience du code",
            "Un ordinateur avec un navigateur récent et VS Code",
            "Savoir créer, nommer et ranger des fichiers",
        ],
        "description": "Comprendre ce qui se passe entre le navigateur et le serveur, structurer une page en HTML, "
        "la mettre en forme et en page avec CSS, la rendre vivante avec JavaScript, puis faire ses premiers "
        "pas avec React. Fil rouge : Souqly, une vitrine d’artisans marocains.",
        "rows": [
            {"file": "S01_Rappel_HTML_CSS_JS.html", "part": "Synthèse et suite",
             "title": "Rappel détaillé : HTML, CSS et JavaScript", "summary": ""},
            {"file": "S02_Frontend_React_Fondamentaux.html", "part": "Synthèse et suite",
             "title": "Front-end moderne : de JavaScript à React", "summary": ""},
        ],
        "retitle": {
            "s01-rappel-html-css-js": ("s07-revision-html-css-javascript", "Révision : HTML, CSS et JavaScript",
                                       "Tout le front-end en une séance : HTTP, HTML sémantique, cascade, Flexbox, Grid, "
                                       "responsive, JavaScript et le DOM"),
            "s02-frontend-react-fondamentaux": ("s08-premiers-pas-avec-react", "Premiers pas avec React",
                                                "Le modèle déclaratif, JSX, composants et props, état, formulaires "
                                                "et effets, Souqly en React"),
        },
        "recount": True,
        "mark": "WEB",
        "deck_total": 16,
        "numbers": {1: (7, 8), 2: (8, 8)},
        "book_refs": True,
        "order": [
            "s01-comment-fonctionne-le-web", "s02-html-structurer-le-contenu", "s03-css-regles-cascade-boites",
            "s04-css-mise-en-page-responsive", "s05-javascript-le-langage", "s06-javascript-dans-le-navigateur",
            "s07-revision-html-css-javascript", "s08-premiers-pas-avec-react",
        ],
    },
]

DATA_URI = re.compile(r"data:[a-z/+0-9.-]+;base64,[A-Za-z0-9+/=]+")

# The site's navy replaces the decks' blue, so slides and platform read as one product.
THEME = """<style id="house-theme">
:root {
  --blue: #0B1E3B; --blue-d: #061327; --blue-t: #E9EEF5; --blue-ink: #1F4E8C;
}
.av .mono { font: 800 30px/1 var(--font); letter-spacing: -.04em; color: #0B1E3B; }
</style>"""


def slugify(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def protect(s: str):
    """Swap base64 payloads for placeholders so text replacements never touch them."""
    store = []

    def keep(m):
        store.append(m.group(0))
        return f"\x00{len(store) - 1}\x00"

    return DATA_URI.sub(keep, s), store


def restore(s: str, store) -> str:
    return re.sub(r"\x00(\d+)\x00", lambda m: store[int(m.group(1))], s)


def rebrand(s: str, c: dict) -> str:
    s, store = protect(s)
    code, src, title = c["code"], c["source_title"], c["title"]

    # Logo → a plain monogram.
    s = re.sub(r'<img alt="Logo[^"]*(?:ESEF|SupMTI)[^"]*" src="\x00\d+\x00">', '<span class="mono">IA</span>', s)
    # SupMTI decks: affiliation lines and footers.
    s = s.replace("Enseignant-chercheur · Professeur vacataire<br>SupMTI Oujda",
                  "Enseignant-chercheur<br>Intelligence artificielle et développement avancé")
    s = re.sub(r"ANNAK(</?[^>]*>)*I, SupMTI Oujda", lambda m: "ANNAK" + (m.group(1) or "") + "I", s)
    s = s.replace(" · SupMTI Oujda", "").replace(", SupMTI Oujda", "")
    # Profile examples: a student headline names the school.
    s = s.replace("Étudiant à SupMTI Oujda", "Étudiant en informatique").replace("Étudiant à SupMTI", "Étudiant en informatique")
    s = s.replace(" à SupMTI Oujda", "").replace(" à SupMTI", "")
    # Sample e-mail addresses on the school's domain.
    s = s.replace("@esef.ma", "@exemple.ma").replace("@supmti.ma", "@exemple.ma")
    # Sample project named after the school (README example).
    s = s.replace("l'ESEF Oujda", "l'université").replace("Notes ESEF", "Notes Université")
    s = s.replace("notes-esef", "notes-universite")
    s = s.replace("Maître de conférences<br>ESEF Oujda — Université Mohammed Premier",
                  "Maître de conférences<br>Intelligence artificielle et développement avancé")
    s = s.replace("Maître de conférences · ESEF Oujda", "Maître de conférences")
    s = s.replace("Pr Ihababdelbasset ANNAKI · ESEF Oujda", "Pr Ihababdelbasset ANNAKI")
    # The footer name is sometimes split across two text runs; drop the institution either way.
    s = re.sub(r"ANNAK(</?[^>]*>)*I, ESEF Oujda", lambda m: "ANNAK" + (m.group(1) or "") + "I", s)
    s = s.replace(", ESEF Oujda", "")
    # Case studies set at the school keep working with a generic university.
    s = s.replace("l’inscription à l’ESEF", "l’inscription à l’université")
    s = s.replace("l’ESEF", "l’université").replace("L’ESEF", "L’université")
    # Code examples named after the school: package and database names.
    s = s.replace("ma.ump.esef", "ma.univ.cours").replace("esef_db", "universite_db")
    # Programme lines (degree, year, semester) belong to the institution's catalogue.
    s = re.sub(r"Licence (?:d’|en )éducation[^<]*", "Cours en ligne", s)
    # Course code and title.
    s = s.replace(f"Module {code} · {src}", title)
    s = s.replace(f"Module {code}", "Cours en ligne")
    s = s.replace(f"Le module {code} en un coup d’œil", "Le cours en un coup d’œil")
    s = s.replace(f"{code} · {src}", title)
    s = re.sub(rf"\b{code} · ", "", s)
    s = s.replace(f"« Bonjour {code} »", "« Bonjour ! »")
    s = s.replace(f"{code} en ", "Le cours en ")
    s = re.sub(rf"\b([Mm])odule {code}\b", lambda m: "Cours" if m.group(1) == "M" else "cours", s)
    # Cover card: classroom logistics (date, room) mean nothing online.
    s = re.sub(r"(Séance \d+(?:/\d+)?) · (?:lundi|mardi|mercredi|jeudi|vendredi|samedi) \d+ [^<\d]+ \d{4}"
               r"(?: · \d+h\d* – \d+h\d*)?", r"\1", s)
    s = re.sub(r" · 20\d\d-20\d\d", "", s)  # school year
    s = re.sub(r"Salle [^<]*", "Diapositives interactives, notes incluses", s)
    # PDF buttons: the PDFs are not published (the deck's own Print button remains).
    s = re.sub(r'\s*<a class="pill-btn[^"]*" href="[^"]+\.pdf"[^>]*>[\s\S]*?</a>', "", s)
    # The deck badge (two or three letters) follows the online title.
    if c.get("mark"):
        s = re.sub(r'<span class="mark">[A-Z]{1,3}</span>', f'<span class="mark">{c["mark"]}</span>', s)
    # Palette. SupMTI decks are green: their accent and tinted canvas move to the site's navy too.
    s = re.sub(r"#0866FF", "#1F4E8C", s, flags=re.I)
    for green, navy in (("#0A9F55", "#1F4E8C"), ("#077A41", "#0B1E3B"), ("#07703C", "#1F4E8C"),
                        ("#E3F6EC", "#E9EEF5"), ("#EEF4F0", "#EEF1F6"), ("#0F1D17", "#0E1A2B"),
                        ("#08150F", "#0A1424"), ("#7FD9A4", "#8DB6FF"), ("#9CD3E0", "#A8D8B0"), ("#1B3A2B", "#1B2C45"),
                        ("#DDF3E6", "#E1ECFF")):
        s = re.sub(green, navy, s, flags=re.I)
    s = s.replace("</head>", THEME + "\n</head>", 1)

    visible = re.sub(r"/\*[\s\S]*?\*/", "", s)  # CSS/JS comments are not shown
    brand = rf"(?i:esef|supmti)|Mohammed Premier|\b{code}\b"
    leftover = re.findall(brand, visible)
    if leftover:
        ctx = [visible[max(0, m.start() - 80):m.end() + 40] for m in re.finditer(brand, visible)]
        raise SystemExit(f"Branding left in a deck: {ctx}")
    return restore(s, store)


def text(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def parse_index(path: Path):
    s = path.read_text(encoding="utf-8")
    s = DATA_URI.sub("", s)
    rows = []
    for m in re.finditer(r'<div class="row[^"]*"><div class="n">(\d+)</div>([\s\S]*?)(?=<div class="row|</div>\s*</div>\s*<footer|$)', s):
        body = m.group(2)
        file = re.search(r'href="(S\d+[^"]*\.html)"', body)
        if not file:
            continue  # exam weeks: no slides
        part = re.search(r"<i>(.*?)</i>", body)
        rows.append({
            "file": file.group(1),
            "part": text(part.group(1)) if part else "",
            "title": text(re.search(r"<h2>(.*?)</h2>", body).group(1)),
            "summary": text(re.search(r"<p>(.*?)</p>", body).group(1)),
        })
    return rows


# Web course: book chapter → session, and the exercises of chapter 3, split over sessions 3 and 4.
BOOK_SESSION = {1: 1, 2: 2, 3: 3, 4: 5, 5: 6}
BOOK_EXO = {(3, 1): (3, 1), (3, 2): (3, 2), (3, 5): (3, 3), (3, 3): (4, 1), (3, 4): (4, 2), (3, 6): (4, 3)}


def book_refs(deck: str) -> str:
    """The decks cite the course book; online, the same material is in the course's sessions."""
    def exo(m):
        ch, k = int(m.group(2)), int(m.group(1))
        sess, k2 = BOOK_EXO.get((ch, k), (BOOK_SESSION.get(ch, ch), k))
        return f"xercice {k2} de la séance {sess}"

    deck = re.sub(r"xercice (\d+) du chapitre (\d+)(?: du livre)?", exo, deck)
    deck = re.sub(r"xercice (\d+) · chapitre (\d+)", lambda m: exo(m).replace(" de la séance", " · séance"), deck)
    # Homework card and next-session boxes: online, React follows the recap and closes the course.
    deck = deck.replace("Livre</h4><p>Chapitres <b>1 à 5</b> et leurs <b>QCM</b></p>",
                        "Révision</h4><p>Séances <b>1 à 6</b> et leurs <b>questions</b></p>")
    deck = re.sub(r'(Prochaine séance</div><div class="bd">)Node\.js et npm[^<]*',
                  r"\1Premiers pas avec React : composants, JSX, état et événements, la vitrine Souqly en React.", deck)
    deck = re.sub(r'Prochaine séance front-end(</div><div class="bd">)React application[^<]*',
                  r"Pour aller plus loin\1Routage, contexte, appels d’API robustes et organisation d’une application "
                  r"React complète.", deck)
    deck = deck.replace(" Le parcours complet est dans le livre (« Souqly en seize étapes »).", "")
    deck = deck.replace("du livre", "du cours").replace("Le livre ", "Le cours ")
    deck = re.sub(r"de S01\b", "de la séance 7", deck)
    deck = re.sub(r"\(chapitre (\d+) du (?:livre|cours)\)", lambda m: f"(séance {BOOK_SESSION[int(m.group(1))]})", deck)
    deck = re.sub(r"du chapitre (\d+)(?: du (?:livre|cours))?", lambda m: f"de la séance {BOOK_SESSION[int(m.group(1))]}", deck)
    deck = deck.replace("le livre du cours, chapitres 1 à 5", "les séances 1 à 6 du cours")
    deck = re.sub(r"Relire les chapitres 1 à 5 du (?:livre|cours)", "Relire les séances 1 à 6", deck)
    deck = deck.replace("des chapitres 3 à 5", "des séances 3 à 6")
    deck = deck.replace("QCM de fin de chapitre", "questions de fin de séance")
    return deck


def recount(deck: str, n: int, total: int, new_n: int, new_total: int) -> str:
    """Number a session among the sessions published online: "Séance 11/12" becomes "Séance 10/10"
    when two sessions are skipped, and the progress bar is redrawn with the online count."""
    deck = re.sub(rf"Séance {n}/\d+\b", f"Séance {new_n}/{new_total}", deck)
    # Recap slides give the next class date ("Prochaine séance · 29/10").
    deck = re.sub(r"((?:Prochaine|Dernière) séance) · \d{2}/\d{2}", r"\1", deck)
    if new_n != n:
        deck = re.sub(rf"\bSéance {n}\b", f"Séance {new_n}", deck)
        deck = re.sub(rf"\bS{n:02d}\b", f"S{new_n:02d}", deck)

    def ticks(m):
        if len(re.findall(r"<i[^>]*></i>", m.group(1))) != total:
            return m.group(0)
        marks = ("past" if k < new_n else "cur" if k == new_n else "" for k in range(1, new_total + 1))
        return '<span class="seg">' + "".join(f'<i class="{c}"></i>' for c in marks) + "</span>"

    return re.sub(r'<span class="seg">((?:<i[^>]*></i>)+)</span>', ticks, deck)

def main(src_root: str):
    src_root = Path(src_root)
    OUT_JSON.mkdir(parents=True, exist_ok=True)
    all_decks = []
    for c in COURSES:
        lessons_dir = OUT_JSON / c["id"]
        out = OUT_DECKS / c["id"]
        for d in (lessons_dir, out):
            d.mkdir(parents=True, exist_ok=True)
            for old in d.glob("*.*"):
                old.unlink()  # sessions that were renamed or dropped must not linger
        folder = src_root / c["folder"] / "1_Cours"
        found = {}
        rows = c.get("rows") or parse_index(folder / "index.html")
        skipped = [int(re.match(r"S(\d+)", r["file"]).group(1)) for r in rows
                   if slugify(Path(r["file"]).stem) in c.get("skip", ())]
        # Number of ticks in the decks' progress bar: the school calendar (12 or 16 weeks).
        deck_total = c.get("deck_total", len(rows))
        for row in rows:
            slug = slugify(Path(row["file"]).stem)
            if slug in c.get("skip", ()):
                continue
            raw = (folder / row["file"]).read_text(encoding="utf-8")
            new_slug, new_title, new_summary = c.get("retitle", {}).get(slug, (None, None, None))
            deck = drop_exam_slides(rebrand(raw, c))
            if c.get("drop_slides"):
                deck = re.sub(r'<section class="slide[^"]*"[^>]*?\sdata-title="([^"]*)"[^>]*>[\s\S]*?</section>',
                              lambda m: "" if html.unescape(m.group(1)) in c["drop_slides"] else m.group(0), deck)
            if c.get("recount"):
                k = int(re.match(r"S(\d+)", row["file"]).group(1))
                new_n, new_total = c.get("numbers", {}).get(k) or (k - sum(1 for x in skipped if x < k),
                                                                    deck_total - len(skipped))
                deck = recount(deck, k, deck_total, new_n, new_total)
            if c.get("book_refs"):
                deck = book_refs(deck)
            if new_title:
                deck = deck.replace(row["title"], new_title)
            # Online: no timetable, no dates, no logo, chapters rather than class sessions.
            deck = online(deck)
            if c["id"] == ia_essentiel.COURSE:
                deck = ia_essentiel.clean(deck)
            for left in leftover_dates(DATA_URI.sub("", deck)):
                print(f"  ! date ou horaire restant ({slug}) : {left.strip()}")
            slug = new_slug or slug
            (out / f"{slug}.html").write_text(deck, encoding="utf-8", newline="\n")
            light = DATA_URI.sub("", deck)
            all_decks.append(light)
            found[slug] = {
                "meta": {
                    "slug": slug,
                    "deck": f"/cours/{c['id']}/{slug}.html",
                    "part": chapters(c.get("parts", {}).get(slug, row["part"])),
                    "title": chapters(new_title or row["title"]),
                    "summary": chapters(new_summary or row["summary"]),
                    "slides": len(re.findall(r'<section class="slide[ "]', deck)),
                },
                "blocks": extract_blocks(light),
            }
        for f in sorted((AUTHORED / c["id"]).glob("*.json")) if (AUTHORED / c["id"]).exists() else []:
            doc = json.loads(online(f.read_text(encoding="utf-8")))
            meta = {"slug": f.stem, "deck": None, "slides": 0, **doc["session"]}
            meta["part"] = c.get("parts", {}).get(f.stem, meta.get("part", ""))
            found[f.stem] = {"meta": meta, "blocks": doc["blocks"]}
        order = c.get("order") or list(found)
        missing = [x for x in order if x not in found]
        if missing:
            raise SystemExit(f"{c['id']}: séances introuvables : {missing}")
        sessions = []
        for n, slug in enumerate(order, start=1):
            blocks = found[slug]["blocks"]
            if c["id"] == ia_essentiel.COURSE:
                blocks = ia_essentiel.enrich(slug, blocks)
            (lessons_dir / f"{slug}.json").write_text(
                json.dumps({"blocks": blocks}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
            )
            sessions.append({
                "n": n,
                **found[slug]["meta"],
                "sections": sum(1 for b in blocks if b["kind"] != "chapter"),
                "questions": sum(1 for b in blocks if b["kind"] == "quiz"),
                "corrections": sum(1 for b in blocks if b.get("folded")),
                "minutes": c["hoursPerSession"] * 60,
            })
        meta = {k: c[k] for k in ("id", "title", "level", "description", "hoursPerSession", "prerequisites")}
        meta["sessions"] = sessions
        if c["id"] == ia_essentiel.COURSE:
            for s in sessions:
                if s["slug"] in ia_essentiel.EXTRA:
                    blocks = ia_essentiel.enrich(s["slug"], found[s["slug"]]["blocks"])
                    s["deck"] = f"/cours/{c['id']}/{s['slug']}.html"
                    s["slides"] = ia_slides.slides(meta, s, blocks)
        (OUT_JSON / f"{c['id']}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
        print(f"{c['id']}: {len(sessions)} chapitres, {sum(x['slides'] for x in sessions)} diapositives")
    CSS_OUT.write_text("/* Generated by scripts/import_decks.py from the decks' own styles. Do not edit. */\n"
                       + deck_css(all_decks), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "E:/Projects/Teaching/Courses 2026-2027")
