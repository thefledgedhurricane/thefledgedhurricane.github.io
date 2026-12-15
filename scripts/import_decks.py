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
        "description": "Classes, encapsulation, associations, héritage, polymorphisme et interfaces en Java, "
        "puis C++, Python, concurrence, interfaces graphiques, JDBC et un projet complet.",
        "retitle": {
            "s07-cc-exceptions": ("s07-exceptions", "Les exceptions",
                                  "try/catch/finally, throw, exceptions personnalisées"),
            "s15-examen-livraison-bilan": ("s15-livraison-et-bilan", "Livraison et bilan",
                                           "Méthode, livraison du projet, bilan et révision comparative"),
        },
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
    s = re.sub(r'<img alt="Logo de l’ESEF Oujda" src="\x00\d+\x00">', '<span class="mono">IA</span>', s)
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
    s = re.sub(r"(Séance \d+) · (?:lundi|mardi|mercredi|jeudi|vendredi|samedi) \d+ [^<\d]+ \d{4}", r"\1", s)
    s = re.sub(r"Salle [^<]*", "Diapositives interactives, notes incluses", s)
    # PDF buttons: the PDFs are not published (the deck's own Print button remains).
    s = re.sub(r'\s*<a class="pill-btn[^"]*" href="[^"]+\.pdf"[^>]*>[\s\S]*?</a>', "", s)
    # Palette.
    s = re.sub(r"#0866FF", "#1F4E8C", s, flags=re.I)
    s = s.replace("</head>", THEME + "\n</head>", 1)

    visible = re.sub(r"/\*[\s\S]*?\*/", "", s)  # CSS/JS comments are not shown
    leftover = re.findall(rf"(?i:esef)|Mohammed Premier|\b{code}\b", visible)
    if leftover:
        ctx = [visible[max(0, m.start() - 80):m.end() + 40] for m in re.finditer(rf"ESEF|Mohammed Premier|\b{code}\b", visible)]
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
        for row in parse_index(folder / "index.html"):
            slug = slugify(Path(row["file"]).stem)
            if slug in c.get("skip", ()):
                continue
            raw = (folder / row["file"]).read_text(encoding="utf-8")
            new_slug, new_title, new_summary = c.get("retitle", {}).get(slug, (None, None, None))
            deck = drop_exam_slides(rebrand(raw, c))
            if new_title:
                deck = deck.replace(row["title"], new_title)
            slug = new_slug or slug
            (out / f"{slug}.html").write_text(deck, encoding="utf-8")
            light = DATA_URI.sub("", deck)
            all_decks.append(light)
            found[slug] = {
                "meta": {
                    "slug": slug,
                    "deck": f"/cours/{c['id']}/{slug}.html",
                    "part": c.get("parts", {}).get(slug, row["part"]),
                    "title": new_title or row["title"],
                    "summary": new_summary or row["summary"],
                    "slides": len(re.findall(r'<section class="slide[ "]', deck)),
                },
                "blocks": extract_blocks(light),
            }
        for f in sorted((AUTHORED / c["id"]).glob("*.json")) if (AUTHORED / c["id"]).exists() else []:
            doc = json.loads(f.read_text(encoding="utf-8"))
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
        meta = {k: c[k] for k in ("id", "title", "level", "description", "hoursPerSession")}
        meta["sessions"] = sessions
        (OUT_JSON / f"{c['id']}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{c['id']}: {len(sessions)} séances, {sum(x['slides'] for x in sessions)} diapositives")
    CSS_OUT.write_text("/* Generated by scripts/import_decks.py from the decks' own styles. Do not edit. */\n"
                       + deck_css(all_decks), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "E:/Projects/Teaching/Courses 2026-2027")
