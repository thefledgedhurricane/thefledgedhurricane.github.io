"""Write content/quizzes/<course>.json from the quiz modules, checking every session has one."""

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import algorithmique_programmation  # noqa: E402
import developpement_logiciel_professionnel  # noqa: E402
import developpement_web_101  # noqa: E402
import intelligence_artificielle  # noqa: E402
import programmation_orientee_objet  # noqa: E402
import realite_etendue  # noqa: E402

LETTERS = "ABCDEF"


def main():
    out_dir = ROOT / "content" / "quizzes"
    out_dir.mkdir(parents=True, exist_ok=True)
    for mod in (algorithmique_programmation, programmation_orientee_objet, intelligence_artificielle, realite_etendue,
                developpement_logiciel_professionnel, developpement_web_101):
        meta = json.loads((ROOT / "content" / "decks" / f"{mod.COURSE}.json").read_text(encoding="utf-8"))
        slugs = [s["slug"] for s in meta["sessions"]]
        missing = [s for s in slugs if s not in mod.QUIZ]
        extra = [s for s in mod.QUIZ if s not in slugs]
        if missing or extra:
            raise SystemExit(f"{mod.COURSE}: quiz manquants {missing}, en trop {extra}")
        data = {}
        for slug in slugs:
            qs = []
            for i, (question, options, answer, explanation) in enumerate(mod.QUIZ[slug], 1):
                assert 0 <= answer < len(options), (slug, question)
                # Shuffle the options (seeded, so rebuilds are stable): the right answer moves around.
                order = list(range(len(options)))
                random.Random(f"{slug}-{i}").shuffle(order)
                qs.append({
                    "id": f"{slug}-q{i}",
                    "question": question,
                    "options": [{"id": LETTERS[j], "text": options[k]} for j, k in enumerate(order)],
                    "correctOptionId": LETTERS[order.index(answer)],
                    "explanation": explanation,
                })
            data[slug] = qs
        (out_dir / f"{mod.COURSE}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        print(f"{mod.COURSE}: {len(data)} quiz, {sum(len(v) for v in data.values())} questions")


if __name__ == "__main__":
    main()
