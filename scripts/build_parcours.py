"""
Construit les cours écrits pour les parcours (IA : maths, ml, dl ; web : bdd, back, react) :
  - content/decks/<cours>.json et content/decks/<cours>/<chapitre>.json  (pages de lecture)
  - public/cours/<cours>/<chapitre>.html                                 (mode présentation)
  - content/quizzes/<cours>.json                                         (quiz de fin de chapitre)

    python scripts/build_parcours.py [maths|ml|dl|bdd|back|react ...]

Un chapitre est un fichier scripts/authored/parcours/<dossier>/cNN_*.py qui définit S (la séance)
et QUIZ (les questions). Les autres cours du site ne sont ni lus ni modifiés. Ensuite :
python scripts/make_pdfs_chrome.py <cours> pour les PDF.
"""

import json
import random
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "scripts" / "authored" / "parcours"
sys.path[:0] = [str(ROOT / "scripts"), str(SRC)]
import paginate  # noqa: E402
import pk  # noqa: E402
from online_terms import online  # noqa: E402
from xr_slides import _load_shell, render_deck  # noqa: E402

COURSES = {
    "maths": {
        "id": "mathematiques-pour-ia",
        "title": "Mathématiques pour l’intelligence artificielle",
        "level": "debutant",
        "hoursPerSession": 3,
        "prerequisites": [
            "Les mathématiques du lycée : fonctions, équations, puissances",
            "Quelques bases de Python : variables, listes, boucles, fonctions",
        ],
        "description": (
            "Les mathématiques dont l’apprentissage automatique se sert vraiment, avec des calculs à la main et leur version "
            "NumPy : vecteurs et matrices, valeurs propres et SVD, dérivées et gradient, optimisation, probabilités, "
            "vraisemblance et théorie de l’information."
        ),
    },
    "ml": {
        "id": "machine-learning-pratique",
        "title": "Machine learning en pratique",
        "level": "intermediaire",
        "hoursPerSession": 3,
        "prerequisites": [
            "Python avec NumPy et pandas",
            "Les algorithmes classiques : régression, arbres, k plus proches voisins",
            "Moyenne, variance, probabilité conditionnelle",
        ],
        "description": (
            "La démarche complète d’un projet de machine learning avec scikit-learn : poser le problème, préparer les données "
            "sans fuite, valider honnêtement, régler, interpréter, puis mettre en service et surveiller le modèle."
        ),
    },
    "dl": {
        "id": "deep-learning",
        "title": "Deep learning : des neurones aux transformers",
        "level": "avance",
        "hoursPerSession": 3,
        "prerequisites": [
            "Produit matriciel, gradient et règle de la chaîne",
            "Régression logistique, softmax et entropie croisée",
            "Python avec NumPy ; PyTorch est présenté dans le cours",
        ],
        "description": (
            "Les réseaux de neurones construits pas à pas : perceptron, rétropropagation calculée à la main, entraînement, "
            "PyTorch, convolutions, réseaux récurrents, attention et transformers, modèles génératifs et adaptation de "
            "modèles préentraînés."
        ),
    },
    "bdd": {
        "id": "bases-de-donnees-sql",
        "title": "Bases de données et SQL",
        "level": "debutant",
        "hoursPerSession": 3,
        "prerequisites": [
            "Savoir programmer : variables, conditions, fonctions",
            "Aucune connaissance de SQL",
        ],
        "description": (
            "Les bases de données relationnelles avec PostgreSQL, sur la base d’une boutique en ligne : interroger, joindre, "
            "agréger, concevoir un schéma avec ses contraintes, écrire des transactions sûres, puis lire un plan d’exécution "
            "et poser les bons index. Chaque résultat affiché vient d’une vraie exécution."
        ),
    },
    "back": {
        "id": "developpement-back-end-api",
        "title": "Développement back-end et API",
        "level": "intermediaire",
        "hoursPerSession": 3,
        "prerequisites": [
            "JavaScript : fonctions, objets, tableaux, promesses et modules",
            "HTTP et les formulaires, vus dans Développement web : les bases",
            "SQL : jointures, contraintes et transactions",
        ],
        "description": (
            "Une API construite de bout en bout avec Node.js, Express et PostgreSQL : routes, conception REST, validation, "
            "accès à la base, connexion et droits, tests, sécurité et mise en service."
        ),
    },
    "react": {
        "id": "react-typescript",
        "title": "React et TypeScript",
        "level": "intermediaire",
        "hoursPerSession": 3,
        "prerequisites": [
            "HTML, CSS et JavaScript",
            "Les premiers pas avec React, vus dans Développement web : les bases",
            "Savoir ce qu’est une API HTTP",
        ],
        "description": (
            "Une application web complète avec React et TypeScript : types, composants, état, effets, routage, données du "
            "serveur, formulaires accessibles, tests d’interface, vitesse et publication."
        ),
    },
}
# Mentions de la couverture du mode présentation : (parcours, outil).
COVER = {"bdd": ("Parcours web", "PostgreSQL"), "back": ("Parcours web", "Node.js"), "react": ("Parcours web", "TypeScript")}


def quiz(slug, items):
    out = []
    for i, (question, options, answer, explanation) in enumerate(items, 1):
        assert 0 <= answer < len(options) and len(set(options)) == len(options), (slug, question)
        order = list(range(len(options)))
        random.Random(f"{slug}-{i}").shuffle(order)
        out.append({
            "id": f"{slug}-q{i}", "question": question,
            "options": [{"id": "ABCDEF"[j], "text": options[k]} for j, k in enumerate(order)],
            "correctOptionId": "ABCDEF"[order.index(answer)], "explanation": explanation,
        })
    return out


def nbsp(html):
    """Espace insécable dans les grands nombres (10 000), sauf dans le code et dans les balises (viewBox…)."""
    parts = re.split(r'(<pre>.*?</pre>|<div class="out">.*?</div>|<[^>]*>)', html, flags=re.S)
    return "".join(p if i % 2 else re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u202f", p) for i, p in enumerate(parts))


def load(f):
    pk.Plot._clips = 0  # mêmes identifiants, quel que soit l’ordre de construction
    g = runpy.run_path(str(f))
    for b in g["S"].blocks:
        for k in ("html", "question", "explanation"):
            if k in b:
                b[k] = nbsp(b[k])
    return f, g


def dump(path, data, **kw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(online(json.dumps(data, ensure_ascii=False, **kw)), encoding="utf-8", newline="\n")


def build(key):
    c = COURSES[key]
    files = sorted((SRC / key).glob("c*.py"))
    decks, public = ROOT / "content" / "decks", ROOT / "public" / "cours" / c["id"]
    for d, pat in ((decks / c["id"], "*.json"), (public, "*.html")):
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob(pat):
            old.unlink()
    cover, tool = COVER.get(key, ("Parcours IA", "Python"))
    sessions, quizzes = [], {}
    loaded = [load(f) for f in files]
    heights = paginate.measure([u for _, g in loaded for b in g["S"].blocks if b["kind"] == "section"
                                for u in paginate.units(b["html"])], _load_shell()[0])
    for n, (f, g) in enumerate(loaded, 1):
        S, blocks = g["S"], g["S"].blocks
        assert S.course == c["id"], f
        for b in blocks:
            if b["kind"] == "quiz":
                assert b["answer"] in [o["id"] for o in b["options"]], b["title"]
        deck = public / f"{S.slug}.html"
        slides = render_deck(c["title"], n, len(files), {"session": S.meta, "blocks": paginate.paginate(blocks, heights)}, deck)
        page = deck.read_text(encoding="utf-8")
        page = page.replace("Réalité étendue (XR)", cover).replace("Labo XR", tool)
        page = page.replace("</head>", paginate.FIT_CSS + "\n</head>", 1)
        deck.write_text(online(page), encoding="utf-8", newline="\n")
        dump(decks / c["id"] / f"{S.slug}.json", {"blocks": blocks}, separators=(",", ":"))
        assert len(g["QUIZ"]) >= 5, f"{f} : au moins cinq questions"
        quizzes[S.slug] = quiz(S.slug, g["QUIZ"])
        sessions.append({
            "n": n, "slug": S.slug, "deck": f"/cours/{c['id']}/{S.slug}.html", "slides": slides, **{k: S.meta[k] for k in ("part", "title", "summary")},
            "sections": sum(b["kind"] != "chapter" for b in blocks),
            "questions": sum(b["kind"] == "quiz" for b in blocks),
            "corrections": sum(bool(b.get("folded")) for b in blocks),
            "minutes": c["hoursPerSession"] * 60,
        })
    dump(decks / f"{c['id']}.json", {**c, "sessions": sessions}, indent=2)
    dump(ROOT / "content" / "quizzes" / f"{c['id']}.json", quizzes, indent=1)
    print(f"{c['id']}: {len(sessions)} chapitres, {sum(s['sections'] for s in sessions)} sections, "
          f"{sum(s['corrections'] for s in sessions)} corrigés, {sum(map(len, quizzes.values()))} questions de quiz")


if __name__ == "__main__":
    keys = sys.argv[1:] or list(COURSES)
    for k in keys:
        build(k)
    if not sys.argv[1:]:
        pk.prune()
