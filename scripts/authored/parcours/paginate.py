"""
Répartit les longues sections sur plusieurs diapositives. La page de lecture n’est pas concernée.

Chaque bloc (paragraphe, tableau, figure, code…) est mesuré une fois par Chrome dans la mise en page
réelle des diapositives ; les hauteurs sont gardées dans heights.json, ce qui permet de reconstruire sans Chrome.
"""

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path

STORE = Path(__file__).resolve().parent / "heights.json"
GAP = 20         # espace entre deux blocs (.s-body)
SQUEEZE = 1.1    # le lecteur réduit une diapositive un peu trop pleine ; au-delà, on coupe
TIGHT = 1.2      # réduction acceptée pour éviter une diapositive presque vide
CODE_LINES = 25  # lignes de code au plus par diapositive
# Le cadre .panel coupe déjà ce qui dépasse : .s-body doit rester visible quand le lecteur le réduit.
FIT_CSS = "<style>.s-body { overflow: visible; } .s-body > * { flex-shrink: 0; }</style>"


class _Top(HTMLParser):
    """Positions de début et de fin des éléments de premier niveau."""

    VOID = {"br", "hr", "img", "path", "line", "rect", "circle"}

    def __init__(self, s):
        super().__init__(convert_charrefs=False)
        self.lines = [0]
        for m in re.finditer("\n", s):
            self.lines.append(m.end())
        self.depth, self.start, self.spans = 0, 0, []
        self.feed(s)
        assert self.depth == 0, s[:200]
        bords = [0, *(x for a_b in self.spans for x in a_b), len(s)]
        perdu = "".join(s[a:b] for a, b in zip(bords[::2], bords[1::2])).strip()
        assert not perdu, f"hors de tout bloc, donc absent des diapositives : {perdu[:200]}"

    def pos(self):
        ln, col = self.getpos()
        return self.lines[ln - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            if self.depth == 0:  # une image seule est un bloc
                self.spans.append((self.pos(), self.pos() + len(self.get_starttag_text())))
            return
        if self.depth == 0:
            self.start = self.pos()
        self.depth += 1

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        self.depth -= 1
        if self.depth == 0:
            self.spans.append((self.start, self.pos() + len(tag) + 3))


def _split_code(u):
    """Coupe un long bloc de code, de préférence sur une ligne vide ; la sortie reste avec la fin."""
    m = re.fullmatch(r'(<div class="code (?:sm|xs)">)(<div class="bar"><span>)(.*?)(</span><span></span></div>)?<pre>(.*?)</pre>(<div class="out">.*</div>)?</div>', u, re.S)
    if not m or m.group(5).count("\n") < CODE_LINES or "hlband" in u:
        return [u]
    opening, bar, name, bar_end, src, out = m.groups()
    lines, parts = src.split("\n"), []
    while len(lines) > CODE_LINES:
        aim = len(lines) / -(-len(lines) // CODE_LINES)      # des morceaux de taille proche
        blanks = [i for i in range(8, CODE_LINES + 1) if not lines[i].strip() and len(lines) - i > 5]
        cut = min(blanks, key=lambda i: abs(i - aim), default=round(aim))
        parts.append(lines[:cut])
        lines = lines[cut:]
        while lines and not lines[0].strip():
            lines = lines[1:]
    parts.append(lines)
    n = len(parts)
    return [f"{opening}{bar}{name} ({i}/{n}){bar_end}<pre>{chr(10).join(p)}</pre>{out or '' if i == n else ''}</div>"
            for i, p in enumerate(parts, 1)]


def units(html):
    return [c for a, b in _Top(html).spans for c in _split_code(html[a:b])]


key = lambda u: hashlib.sha1(re.sub(r"clip-\d+", "clip", u).encode()).hexdigest()[:16]  # noqa: E731


def measure(all_units, shell_head):
    """Hauteur de chaque bloc et hauteur disponible, en pixels."""
    known = json.loads(STORE.read_text()) if STORE.exists() else {}
    todo = {key(u): u for u in all_units if key(u) not in known}
    if todo:
        chrome = next((p for p in map(shutil.which, ("google-chrome", "chromium", "chrome")) if p), None)
        if not chrome:
            raise SystemExit("paginate : nouveaux blocs à mesurer, Chrome est nécessaire")
        styles = "".join(re.findall(r"<style[^>]*>[\s\S]*?</style>", shell_head))
        slide = ('<section class="slide active"><div class="panel"><div class="s-head"><div><h2>Titre</h2></div></div>'
                 '<div class="s-body" id="{}">{}</div><div class="s-foot"></div></div></section>')
        body = slide.format("m", "".join(f'<div class="mu" id="u{k}" style="flex:none">{u}</div>' for k, u in todo.items()))
        js = ("<script>document.fonts.ready.then(function(){var b=document.getElementById('m'),o={avail:b.clientHeight-30};"
              "document.querySelectorAll('.mu').forEach(function(e){o[e.id.slice(1)]=Math.ceil(e.getBoundingClientRect().height)});"
              "document.body.innerHTML='<pre id=res>'+JSON.stringify(o)+'</pre>'})</script>")
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "m.html"
            page.write_text(f'<!doctype html><html><head><meta charset="utf-8">{styles}{FIT_CSS}'
                            f"<style>.rv[data-until]:not(.on){{display:none}}</style></head><body>{body}{js}</body></html>", encoding="utf-8")
            dom = subprocess.run([chrome, "--headless", "--disable-gpu", f"--user-data-dir={d}/p", "--window-size=1280,720",
                                  "--virtual-time-budget=8000", "--dump-dom", page.as_uri()], capture_output=True, text=True, timeout=120).stdout
        known.update(json.loads(re.search(r'<pre id="res">(.*?)</pre>', dom).group(1)))
        assert not [k for k in todo if k not in known]
        STORE.write_text(json.dumps(known, indent=0, sort_keys=True) + "\n")
    return known


def _renumber(html):
    """Chaque diapositive recommence son animation à l’étape 1."""
    steps = sorted({int(x) for x in re.findall(r'data-step="(\d+)"', html)})
    if not steps:
        return html, 0
    low = steps[0] - 1
    html = re.sub(r'data-(step|until)="(\d+)"', lambda m: f'data-{m.group(1)}="{int(m.group(2)) - low}"', html)
    return html, steps[-1] - low


def _cut(us, H, limit):
    """Coupe en pages d’au plus `limit` pixels ; rend les pages et leur hauteur."""
    pages, cur, used = [], [], 0
    for i, u in enumerate(us):
        h = H[key(u)]
        # Une phrase d’introduction ou une légende ne reste pas séparée de son bloc.
        follow = H[key(us[i + 1])] if u.startswith('<p class="lead"') and i + 1 < len(us) else 0
        tail = u.startswith('<p class="cap"')
        if cur and used + GAP + h + (GAP + follow if follow else 0) > limit * (1.08 if tail else 1):
            pages.append((cur, used))
            cur, used = [], 0
        used += h + (GAP if cur else 0)
        cur.append(u)
    return pages + [(cur, used)]


def _pages(us, H):
    """Le moins de diapositives possible, sans en laisser une presque vide, et de hauteurs proches."""
    avail = H["avail"]
    best = _cut(us, H, avail * SQUEEZE)
    if len(best) > 1 and min(h for _, h in best) < avail * .4:
        tight = _cut(us, H, avail * TIGHT)
        if len(tight) < len(best):
            best = tight
    if len(best) > 1:  # à nombre de pages égal, la limite la plus basse équilibre les hauteurs
        for k in range(50, int(SQUEEZE * 100), 5):
            even = _cut(us, H, avail * k / 100)
            if len(even) == len(best) and max(h for _, h in even) <= max(max(h for _, h in best), avail * SQUEEZE):
                return [p for p, _ in even]
    return [p for p, _ in best]


def paginate(blocks, H):
    out = []
    for b in blocks:
        if b["kind"] != "section":
            out.append(b)
            continue
        pages = _pages(units(b["html"]), H)
        for i, p in enumerate(pages, 1):
            html, steps = _renumber("".join(p))
            out.append({**b, "html": html, "steps": steps, "notes": b["notes"] if i == 1 else "",
                        "title": b["title"] if len(pages) == 1 else f"{b['title']} ({i}/{len(pages)})"})
    return out
