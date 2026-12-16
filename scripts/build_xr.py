"""
Build the authored Extended Reality (XR) course into:
  - content/authored/realite-etendue/<slug>.json   (raw authored session)
  - public/cours/realite-etendue/<slug>.html       (interactive 1280×720 "Mode présentation" slide deck)
  - content/decks/realite-etendue/<slug>.json      (reading page blocks)
  - content/decks/realite-etendue.json             (course manifest)

    python scripts/build_xr.py
"""

import json
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from xr_slides import render_deck  # noqa: E402
from online_terms import chapters, online  # noqa: E402

AUTHORED_DIR = ROOT / "scripts" / "authored"
AUTHORED_OUT = ROOT / "content" / "authored" / "realite-etendue"
DECKS_OUT = ROOT / "content" / "decks"
COURSE_DIR = DECKS_OUT / "realite-etendue"
PUBLIC_DECKS = ROOT / "public" / "cours" / "realite-etendue"

COURSE = {
    "id": "realite-etendue",
    "title": "Réalité étendue : VR, AR et systèmes immersifs",
    "level": "intermediaire",
    "hoursPerSession": 3,
    "prerequisites": [
        "La programmation orientée objet, idéalement en C# ou en Java",
        "Algèbre linéaire : vecteurs et matrices",
        "Géométrie dans l’espace : repères, angles, distances",
    ],
    "description": (
        "Du continuum réalité-virtualité aux systèmes immersifs complets : perception humaine, optique et affichage, "
        "géométrie 3D et quaternions, suivi 6 DoF et SLAM, rendu temps réel et optimisation, interaction et locomotion, "
        "Unity / OpenXR, AR mobile et WebXR, confort, éthique et analyse de trajectoires en VR."
    ),
}

ORDER = [
    ("xr_s01_introduction.py", "s01-introduction-continuum-xr"),
    ("xr_s02_perception.py", "s02-perception-visuelle-sensorielle"),
    ("xr_s03_optique_materiel.py", "s03-materiel-optique-affichage"),
    ("xr_s04_geometrie_quaternions.py", "s04-geometrie-3d-transformations-quaternions"),
    ("xr_s05_suivi_slam.py", "s05-suivi-spatial-6dof-slam"),
    ("xr_s06_rendu_optimisation.py", "s06-rendu-temps-reel-shaders-optimisation"),
    ("xr_s07_interaction_locomotion.py", "s07-interaction-locomotion-ergonomie"),
    ("xr_s08_unity_openxr.py", "s08-developpement-unity-openxr"),
    ("xr_s09_ar_webxr.py", "s09-realite-augmentee-webxr"),
    ("xr_s10_confort_ethique.py", "s10-confort-cybermaladie-ethique"),
    ("xr_s11_xr_ia_trajectoires.py", "s11-xr-ia-analyse-comportementale"),
    ("xr_s12_conception_projet.py", "s12-conception-evaluation-projet-xr"),
]


def main():
    sys.path.insert(0, str(AUTHORED_DIR))
    for d, pat in ((COURSE_DIR, "*.json"), (PUBLIC_DECKS, "*.html")):
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob(pat):
            old.unlink()

    total_sessions = len(ORDER)
    sessions = []
    for n, (script_name, slug) in enumerate(ORDER, start=1):
        runpy.run_path(str(AUTHORED_DIR / script_name), run_name="__main__")
        src = AUTHORED_OUT / f"{slug}.json"
        if not src.exists():
            raise SystemExit(f"Fichier généré introuvable : {src}")
        doc = json.loads(online(src.read_text(encoding="utf-8")))
        blocks = doc["blocks"]

        deck_file = PUBLIC_DECKS / f"{slug}.html"
        slide_count = render_deck(COURSE["title"], n, total_sessions, doc, deck_file)
        deck_file.write_text(online(deck_file.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")

        (COURSE_DIR / f"{slug}.json").write_text(
            json.dumps({"blocks": blocks}, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
            newline="\n",
        )
        sessions.append({
            "n": n,
            "slug": slug,
            "deck": f"/cours/{COURSE['id']}/{slug}.html",
            "slides": slide_count,
            "part": doc["session"]["part"],
            "title": doc["session"]["title"],
            "summary": doc["session"]["summary"],
            "sections": sum(1 for b in blocks if b["kind"] != "chapter"),
            "questions": sum(1 for b in blocks if b["kind"] == "quiz"),
            "corrections": sum(1 for b in blocks if b.get("folded")),
            "minutes": COURSE["hoursPerSession"] * 60,
        })

    meta = {**COURSE, "sessions": sessions}
    (DECKS_OUT / f"{COURSE['id']}.json").write_text(
        chapters(json.dumps(meta, ensure_ascii=False, indent=2)),
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"{COURSE['id']}: {len(sessions)} chapitres, "
        f"{sum(s['slides'] for s in sessions)} diapositives, "
        f"{sum(s['sections'] for s in sessions)} sections, "
        f"{sum(s['corrections'] for s in sessions)} corrigés, "
        f"{sum(s['questions'] for s in sessions)} votes"
    )


if __name__ == "__main__":
    main()
