"""
Turn a rebranded slide deck into lesson content: an ordered list of blocks the site renders
as a reading page (chapters, lesson sections, inline questions), plus the deck's component
styles rewritten for the site.
"""

import re
import unicodedata
from html import unescape as html_unescape

from minidom import element, parse, text_node

# Section tags that only give classroom timing.
DURATION = re.compile(r"^\d+\s*(min|minutes|heures?)$|^\d+h\d*$", re.I)
TAG_RENAME = {
    "Animé · ligne par ligne": "Ligne par ligne",
    "Exécution animée": "Exécution pas à pas",
    "Taquin · animé": "Taquin",
}
# Graded tests (DS, contrôle continu, examen) belong to the classroom, not to the online course.
EXAM_DROP = re.compile(
    r"(?i:devoir surveillé)|\bDS\d?\b|Contrôle continu|Ce que le contrôle|^Examen|L’examen de la semaine|"
    r"Consignes de l’examen|Sur quoi porte l’examen|Structure type de l’épreuve|^Bon courage|"
    r"Évaluation du module|Préparer le DS"
)
EXAM_TAGS = {"Examen", "Évaluation"}
EXAM_RENAME = [
    ("Corrigé type : exercice d’examen", "Corrigé : exercice de synthèse"),
    ("sujet type d’examen", "exercice de synthèse"),
    ("sujet type « prédire la sortie »", "« prédire la sortie »"),
    ("Corrigé type : ", "Corrigé : "),
    ("Les concepts à maîtriser pour l’examen", "Les concepts à maîtriser"),
]


def is_exam(title: str, tag: str = "") -> bool:
    return bool(EXAM_DROP.search(title)) or tag in EXAM_TAGS


# Sentences, rows and list items that still mention a graded test inside kept slides.
EXAM_WORD = re.compile(r"(?i)devoir surveillé|contrôle continu|\bexamens?\b|\bDS\s*(?:n°\s*)?\d?\b|\bl’épreuve\b")
INLINE = {"b", "i", "em", "strong", "span", "code", "a", "br", "sup", "sub", "u", "small", "mark", "kbd"}


def drop_exam_sentences(text: str) -> str:
    parts = re.split(r"(?<=[.!?…])\s+", text)
    return " ".join(p for p in parts if not EXAM_WORD.search(p))


def scrub_exam(root):
    """Remove what announces or prepares a graded test, keeping the rest of the slide."""
    for n in root.find_all(lambda n: n.tag in ("tr", "li") and EXAM_WORD.search(n.get_text())):
        n.remove()
    for n in root.find_all(lambda n: n.tag is not None and n.tag not in INLINE
                           and n.tag not in ("script", "style")
                           and EXAM_WORD.search(n.get_text())
                           and all(c.text is not None or c.tag in INLINE for c in n.children)):
        kept = drop_exam_sentences(n.get_text()).strip()
        if not kept:
            n.remove()
        elif kept != n.get_text().strip():
            n.children = []
            n.append(text_node(kept))
    return root


def scrub_exam_html(fragment: str) -> str:
    if not EXAM_WORD.search(fragment):
        return fragment
    return scrub_exam(parse(fragment)).inner_html()


# Deck titles, covers and chapter strips that named a test.
EXAM_TEXT = [
    (r"Devoir surveillé n° ?\d, puis premiers pas", "Premiers pas"),
    (r"DS \d, puis premiers pas", "Premiers pas"),
    (r"DS · Langage C", "Langage C"),
    (r"Révision éclair, examen final et bilan", "Révision éclair et bilan"),
    (r"Révision éclair, examen et bilan", "Révision éclair et bilan"),
    (r'(<span class="chip ?">)Examen(</span>)', r"\1Révision\2"),
    (r"Examen final, l", "L"),
    (r'<span class="[^"]*">Examen final</span>', ""),
    (r" · corrigé type examen", ""),
    (r" : à savoir lire à l’examen", ""),
]


def exam_free_title(title: str) -> str:
    for a, b in EXAM_RENAME:
        title = title.replace(a, b)
    return title


def drop_exam_slides(deck: str) -> str:
    """The same cut in the slide deck used by the presentation mode."""
    def keep(m):
        title = html_unescape(m.group(1))
        tag = re.search(r'<span class="chip tag[^"]*">([^<]*)</span>', m.group(0))
        if "slide cover" not in m.group(0)[:40] and is_exam(title, tag.group(1).strip() if tag else ""):
            return ""
        out = scrub_exam_html(m.group(0))
        new = exam_free_title(title)
        return out.replace(title, new) if new != title else out

    deck = re.sub(r'<section class="slide[^"]*"[^>]*?\sdata-title="([^"]*)"[^>]*>[\s\S]*?</section>', keep, deck)
    for old, new in EXAM_TEXT:
        deck = re.sub(old, new, deck)
    # The session progress bar marked test weeks in amber.
    return re.sub(r'<i class="([^"]*)">',
                  lambda m: '<i class="%s">' % " ".join(t for t in m.group(1).split() if t != "ds"), deck)


ANSWER = re.compile(r"^\s*(réponse|solution|corrig|correction|le bug|bug\b|verdict)", re.I)
HTML_SIZE_PROPS = {"height", "min-height", "max-height", "font-size", "width", "top"}


def slugify(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def in_svg(n):
    return any(a.tag == "svg" for a in n.ancestors())


def clean_style(n):
    style = n.attrs.get("style")
    if not style or n.tag == "svg" or in_svg(n) or n.has("hlband"):
        return  # line highlights are placed in em from the top of their code block
    keep = []
    for decl in style.split(";"):
        if ":" not in decl:
            continue
        prop = decl.split(":", 1)[0].strip().lower()
        if prop not in HTML_SIZE_PROPS:
            keep.append(decl.strip())
    if keep:
        n.attrs["style"] = ";".join(keep)
    else:
        del n.attrs["style"]


def reveal_box(content_nodes, label):
    box = element("details", {"class": "lx-reveal"})
    box.append(element("summary", {}, [text_node(label)]))
    inner = box.append(element("div", {"class": "lx-reveal-bd"}))
    for c in content_nodes:
        inner.append(c)
    return box


def is_answer(rv):
    head = rv.find(lambda n: n.has("tt") or n.has("bar"))
    if head is not None and ANSWER.match(head.get_text()):
        return True
    return rv.find(lambda n: n.has("ans")) is not None


def unstep(n):
    """Take an element (and what it holds) out of the step-by-step animation."""
    for x in [n, *n.iter()]:
        if x.has("rv"):
            x.attrs["class"] = " ".join(c for c in x.classes if c != "rv")
        for k in ("data-step", "data-until"):
            x.attrs.pop(k, None)


PRESENTER = re.compile(r"(?:Cliquez|Appuyez) sur (?:<(b|kbd|span)[^>]*>)?→(?:</(?:b|kbd|span)>)?\s*(?:pour [^.:<]*)?\s*[:.]?\s*((?:<[^>]+>)*)(\w?)")


def drop_presenter_lines(html: str) -> str:
    """'Cliquez sur → : …' only made sense with a slide remote."""
    html = PRESENTER.sub(lambda m: (m.group(2) or "") + m.group(3).upper(), html)
    # Captions left empty by that.
    return re.sub(r'<div class="cap-box">(?:<div>\s*</div>|\s*)</div>', "", html)


def step_count(body) -> int:
    """Steps of the slide's animation: the player on the page replays them."""
    marks = [n.attrs.get("data-step") or n.attrs.get("data-at") or "0" for n in body.iter()]
    return max((int(m) for m in marks if m.isdigit()), default=0)


def mark_final(body) -> int:
    """Flag (class "on") what the animation shows at its last step, so the page can show
    that state before, or without, its player. Returns the number of steps."""
    last = step_count(body)
    for n in body.find_all(lambda n: n.has("rv")):
        start = int(n.attrs.get("data-step") or 0)
        until = int(n.attrs["data-until"]) if (n.attrs.get("data-until") or "").isdigit() else None
        if start <= last and (until is None or last < until):
            n.attrs["class"] = " ".join([*n.classes, "on"])
    return last


def clean_body(body, corrige: bool):
    """Tidy a slide body for reading. The animation markup (.rv, data-step, data-until,
    data-at) stays: the page shows the final state, and its player replays the steps."""
    for n in body.find_all(lambda n: n.has("noprint") or n.has("anim")):
        n.remove()
    for n in body.find_all(lambda n: True):
        clean_style(n)
        if n.tag == "svg" and n.has("fig"):
            n.attrs.pop("width", None)
            n.attrs.pop("height", None)
        # The final state already carries the classes added along the way.
        if "data-at" in n.attrs:
            cls = n.attrs.get("data-cls") or "mk"
            if cls not in n.classes:
                n.attrs["class"] = " ".join([*n.classes, cls])

    # Wide tables scroll inside their own frame on small screens.
    for t in body.find_all(lambda n: n.tag == "table"):
        if not (t.parent is not None and t.parent.has("tw")):
            slot = element("span")
            t.replace_with(slot)
            slot.replace_with(element("div", {"class": "tw"}, [t]))

    # Answers that were revealed step by step in class become "show the answer" toggles,
    # unless the whole section is already a correction (it is folded as a whole).
    if not corrige:
        for rv in body.find_all(lambda n: n.has("rv") and n.tag == "div"):
            if rv.parent is not None and is_answer(rv) and not any(a.tag == "details" for a in rv.ancestors()):
                label = "Voir la solution" if rv.find(lambda n: n.has("code")) else "Voir la réponse"
                unstep(rv)
                slot = element("span")
                rv.replace_with(slot)
                slot.replace_with(reveal_box([rv], label))
    return body


def parse_quiz(body):
    """A vote slide: one question, lettered options, an answer revealed after the vote."""
    def heading(co):
        tt = co.find(lambda n: n.has("tt"))
        return squash(tt.get_text()) if tt is not None else ""

    callouts = body.find_all(lambda n: n.has("co"))
    question = next((c for c in callouts if heading(c) == "Question"), None)
    answer = next((c for c in callouts if re.match(r"Réponse\s*:", heading(c))), None)
    letters = body.find_all(lambda n: n.has("chip") and n.has("lg"))
    if question is None or len(letters) < 2 or answer is None:
        return None
    m = re.match(r"Réponse\s*:\s*([A-F])\b", heading(answer))
    if not m:
        return None
    options = []
    for chip in letters:
        row = chip.parent
        rest = [c for c in row.children if c is not chip]
        options.append({"id": squash(chip.get_text()), "html": squash("".join(c.outer_html() for c in rest))})
    return {
        "question": question.find(lambda n: n.has("bd")).inner_html().strip(),
        "options": options,
        "answer": m.group(1),
        "explanation": answer.find(lambda n: n.has("bd")).inner_html().strip(),
    }


def extract_blocks(deck: str):
    root = parse(deck)
    blocks, used = [], set()

    def anchor(title):
        base = "s-" + (slugify(title)[:60] or "section")
        a, i = base, 2
        while a in used:
            a, i = f"{base}-{i}", i + 1
        used.add(a)
        return a

    for sec in root.find_all(lambda n: n.tag == "section" and n.has("slide")):
        title = exam_free_title(squash(sec.attrs.get("data-title", "")))
        if sec.has("cover") or re.match(r"^Pause\b", title):
            continue
        head_tag = sec.find(lambda n: n.has("chip") and n.has("tag"))
        if is_exam(title, squash(head_tag.get_text()) if head_tag is not None else ""):
            continue
        if sec.has("secs"):
            h2 = sec.find(lambda n: n.tag == "h2")
            sub = sec.find(lambda n: n.tag == "p" and n.has("sb"))
            blocks.append({
                "kind": "chapter",
                "id": anchor(title),
                "title": squash(h2.get_text()) if h2 else title,
                "sub": re.sub(r"\s*[·:]\s*[^·:]*\bexamen\b[^·]*", "", squash(sub.get_text())) if sub else "",
            })
            continue

        body = sec.find(lambda n: n.has("s-body"))
        if body is None:
            continue
        scrub_exam(sec)
        notes_el = sec.find(lambda n: n.tag == "aside" and n.has("notes"))
        notes = notes_el.inner_html().strip() if notes_el is not None else ""
        chip = sec.find(lambda n: n.has("chip") and n.has("tag"))
        tag = squash(chip.get_text()) if chip is not None else ""
        tag = TAG_RENAME.get(tag, tag)
        if DURATION.match(tag):
            tag = ""
        tone = next((c for c in (chip.classes if chip is not None else []) if c in ("v", "g", "a", "r", "n")), "")
        corrige = title.startswith("Corrigé") or tag == "Corrigé"

        quiz = parse_quiz(body)
        if quiz is not None:
            for k in ("question", "explanation"):
                quiz[k] = clean_fragment(quiz[k])
            for o in quiz["options"]:
                o["html"] = clean_fragment(o["html"])
            blocks.append({"kind": "quiz", "id": anchor(title), "title": title, "tag": tag, "notes": notes, **quiz})
            continue

        clean_body(body, corrige)
        blocks.append({
            "kind": "section",
            "id": anchor(title),
            "title": title,
            "tag": tag,
            "tone": tone,
            "folded": corrige,
            "html": drop_presenter_lines(body.inner_html().strip()),
            "steps": mark_final(body),
            "notes": notes,
        })
    return blocks


def clean_fragment(fragment: str) -> str:
    holder = parse(f"<div>{fragment}</div>").elements()[0]
    clean_body(holder, corrige=True)
    unstep(holder)
    return holder.inner_html().strip()


# --- styles ------------------------------------------------------------------------------

# Deck chrome: the player, the slide frame, print and presenter views. Not lesson content.
CHROME = re.compile(
    r"(^|[\s>+~,(])(html|body|button|page|\*|::selection|:focus-visible)(?=$|[\s.:#\[>+~,)])"
    r"|\.(actions|app|av|bh|brand|controls|cover|cz-btn|laser|notes|notespane|overview|panel|pill-btn|printonly|profile|prog"
    r"|rbtn|s-foot|s-head|scaler|secs|side|slide|slide-host|tab|tabs|tbtn|thumb|tools|topbar|tsep|viewport|wbtn|workspace"
    r"|zoomchip|rv|anim|present|cursor-hide|stepbadge|stepchip|stepcopy|noprint|print-steps)\b"
)
FONT_PX = re.compile(r"(font-size\s*:\s*)([\d.]+)px")
FONT_SHORT = re.compile(r"(font\s*:\s*(?:[\w-]+\s+)*?)([\d.]+)px")


def scale_px(m):
    return f"{m.group(1)}{round(float(m.group(2)) * 0.78, 1):g}px"


def deck_css(decks):
    """Union of the decks' component rules, scoped to .lx and scaled from slide to page size."""
    rules, seen, tokens = [], set(), {}
    for deck in decks:
        for css in re.findall(r"<style[^>]*>([\s\S]*?)</style>", deck):
            css = re.sub(r"/\*[\s\S]*?\*/", "", css)
            css = re.sub(r"@font-face\s*\{[^}]*\}", "", css)
            css = re.sub(r"@(media|keyframes|supports|page)[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
            for sel, decl in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
                sel = squash(sel)
                if sel.startswith("@") or not decl.strip():
                    continue
                if sel == ":root":
                    for k, v in re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", decl):
                        tokens.setdefault(k, v.strip())
                    continue
                parts = [p.strip() for p in sel.split(",") if p.strip() and not CHROME.search(" " + p.strip())]
                if not parts:
                    continue
                key = (tuple(parts), squash(decl))
                if key in seen:
                    continue
                seen.add(key)
                decl = FONT_PX.sub(scale_px, decl)
                decl = FONT_SHORT.sub(scale_px, decl)
                rules.append(", ".join(f".lx {p}" for p in parts) + " { " + squash(decl) + " }")
    head = ".lx { " + " ".join(f"{k}: {v};" for k, v in tokens.items()) + " }"
    return head + "\n" + "\n".join(rules) + "\n"
