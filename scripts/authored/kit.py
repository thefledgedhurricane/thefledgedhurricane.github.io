"""
Authoring kit for sessions written directly for the site.

It produces the same blocks and the same component vocabulary as the imported slide decks
(callouts .co, code .code, tables .tbl, figures svg.fig, steps .rv[data-step]), so the
lesson page, its styles and its step player work unchanged. Figures are computed from the
data they show, in plain Python.

    python scripts/authored/<session>.py   → content/authored/<course>/<slug>.json
"""

import html
import json
import math
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "content" / "authored"

# Colours of the house palette (see src/styles/deck-house.css).
NAVY, STEEL, AMBER, GREEN, RED, VIOLET = "#1C3A66", "#56769A", "#C98A12", "#1E6B47", "#A23B2E", "#4B3F8F"
INK, INK2, INK3, LINE, CANVAS = "#15171B", "#41454C", "#7A7F88", "#CFD1D5", "#F2F5F8"
SERIES = [NAVY, AMBER, GREEN, RED, VIOLET, STEEL]


def esc(s) -> str:
    return html.escape(str(s), quote=False)


def slugify(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def num(x, d=2) -> str:
    """French decimal notation."""
    s = f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}"
    s = "0" if s in ("-0", "") else s
    return s.replace(".", ",").replace("-", "−")


# --- icons (stroke icons, 24×24) ---------------------------------------------------------
_ICON = {
    "def": '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
    "key": '<path d="M11.5 2.3a.5.5 0 0 1 1 0l2.3 4.7a2.1 2.1 0 0 0 1.6 1.2l5.2.7a.5.5 0 0 1 .3.9l-3.8 3.6a2.1 2.1 0 0 0-.6 1.9l.9 5.1a.5.5 0 0 1-.8.6l-4.6-2.4a2.1 2.1 0 0 0-2 0l-4.6 2.4a.5.5 0 0 1-.8-.6l.9-5.1a2.1 2.1 0 0 0-.6-1.9L2.2 9.8a.5.5 0 0 1 .3-.9l5.2-.7a2.1 2.1 0 0 0 1.6-1.2z"/>',
    "warn": '<path d="m21.7 18-8-14a2 2 0 0 0-3.4 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.7-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "tip": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
    "ex": '<path d="M20 6 9 17l-5-5"/>',
    "plain": '<circle cx="12" cy="12" r="9"/><path d="M12 8h.01"/><path d="M11 12h1v4h1"/>',
}


def icon(kind: str) -> str:
    return (
        '<svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{_ICON.get(kind, _ICON["plain"])}</svg>'
    )


# --- steps -------------------------------------------------------------------------------
def rv(inner: str, step: int, until: int | None = None, tag: str = "div", cls: str = "") -> str:
    """Show `inner` from `step` (until `until`, excluded) when the animation plays."""
    u = f' data-until="{until}"' if until is not None else ""
    return f'<{tag} class="rv {cls}".strip() data-step="{step}"{u}>{inner}</{tag}>'.replace('".strip()', '"')


def _rv_attrs(step, until, cls=""):
    if step is None:
        return f' class="{cls}"' if cls else ""
    u = f' data-until="{until}"' if until is not None else ""
    return f' class="rv{(" " + cls) if cls else ""}" data-step="{step}"{u}'


# --- text components ---------------------------------------------------------------------
def co(kind: str, title: str, body: str, tight: bool = False) -> str:
    """Callout: def (définition), ex (exemple), warn (attention), key (à retenir), tip, plain."""
    t = " tight" if tight else ""
    if not body.lstrip().startswith("<"):
        body = f"<p>{body}</p>"
    return f'<div class="co {kind}{t}"><span class="ic">{icon(kind)}</span><div class="tt">{title}</div><div class="bd">{body}</div></div>'


def ul(items, cls: str = "") -> str:
    return f'<ul class="l {cls}".strip()>'.replace('".strip()', '"') + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def lead(s: str) -> str:
    return f'<p class="lead">{s}</p>'


def cols(*children, c: str = "1fr 1fr", gap: int | None = None) -> str:
    g = f";--g:{gap}px" if gap else ""
    return f'<div class="cols" style="--c:{c}{g}">' + "".join(children) + "</div>"


def stack(*children, gap: int = 14) -> str:
    return f'<div class="stack" style="--g:{gap}px">' + "".join(children) + "</div>"


def eq(s: str, step=None, until=None) -> str:
    return f'<div{_rv_attrs(step, until, "eq")}>{s}</div>'


def qbox(s: str) -> str:
    return f'<div class="qbox">{s}</div>'


def steps_row(items) -> str:
    """Numbered sequence: [(title, text), ...]."""
    out = "".join(
        f'<div class="st"><span class="no">{i}</span><h4>{t}</h4><p>{p}</p></div>' for i, (t, p) in enumerate(items, 1)
    )
    return f'<div class="steps" style="--n:{len(items)}">{out}</div>'


def cards(items, n: int | None = None, small: bool = False) -> str:
    """Concept cards: [(title, text, colour, example_or_None), ...]."""
    out = []
    for t, p, colour, eg in items:
        e = f'<div class="eg">{eg}</div>' if eg else ""
        out.append(f'<div class="k" style="--kc:{colour}"><div class="t">{t}</div><p>{p}</p>{e}</div>')
    sm = " sm" if small else ""
    return f'<div class="kc{sm}" style="--n:{n or len(items)}">' + "".join(out) + "</div>"


def tbl(head, rows, cls: str = "", steps=None, hl_rows=()) -> str:
    """Table. `steps[i]` (optional) is the step at which row i appears."""
    th = "".join(f"<th>{h}</th>" for h in head)
    body = []
    for i, r in enumerate(rows):
        st = steps[i] if steps else None
        attrs = _rv_attrs(st, None, "hlr" if i in hl_rows else "")
        body.append(f"<tr{attrs}>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return f'<div class="tw"><table class="tbl {cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def reveal(inner: str, label: str = "Voir la solution") -> str:
    return f'<details class="lx-reveal"><summary>{label}</summary><div class="lx-reveal-bd">{inner}</div></details>'


def corr(steps, answer: str | None = None, animate: bool = True) -> str:
    """Worked solution, step by step."""
    out = []
    for i, s in enumerate(steps, 1):
        item = f'<div class="st"><span class="no">{i}</span><div>{s}</div></div>'
        out.append(f'<div{_rv_attrs(i if animate else None, None)}>{item}</div>')
    if answer:
        a = f'<div class="ans"><b>Réponse :</b> {answer}</div>'
        out.append(f'<div{_rv_attrs(len(steps) + 1 if animate else None, None)}>{a}</div>')
    return '<div class="corr">' + "".join(out) + "</div>"


def captions(items) -> str:
    """Step captions, shown one at a time while the animation plays (as a list otherwise)."""
    out = "".join(
        f'<div class="rv" data-step="{i}" data-until="{i + 1}"><div class="cap-box"><div>{c}</div></div></div>'
        for i, c in enumerate(items, 1)
    )
    return f'<div class="capx">{out}</div>'


# --- code ----------------------------------------------------------------------------------
_LANG_KW = {
    "python": set(
        "False None True and as assert break class continue def del elif else except finally for from global if import in "
        "is lambda nonlocal not or pass raise return try while with yield".split()
    ),
    "csharp": set(
        "abstract as base bool break byte case catch char checked class const continue decimal default delegate do double "
        "else enum event explicit extern false finally fixed float for foreach goto if implicit in int interface internal "
        "is lock long namespace new null object operator out override params private protected public readonly ref return "
        "sbyte sealed short sizeof stackalloc static string struct switch this throw true try typeof uint ulong unchecked "
        "unsafe ushort using var virtual void volatile while async await".split()
    ),
    "glsl": set(
        "attribute const uniform varying layout centroid flat smooth noperspective patch sample break continue do for "
        "while switch case default if else subroutine in out inout float double int void bool true false invariant discard "
        "return mat2 mat3 mat4 vec2 vec3 vec4 ivec2 ivec3 ivec4 bvec2 bvec3 bvec4 uint uvec2 uvec3 uvec4 sampler2D "
        "samplerCube struct precision highp mediump lowp".split()
    ),
    "js": set(
        "async await break case catch class const continue debugger default delete do else export extends false finally "
        "for from function if import in instanceof let new null of return static super switch this throw true try typeof "
        "undefined var void while with yield".split()
    ),
    "cpp": set(
        "alignas auto bool break case catch char class const constexpr continue default delete do double else enum "
        "explicit export extern false float for friend goto if inline int long mutable namespace new noexcept nullptr "
        "operator private protected public register return short signed sizeof static struct switch template this throw "
        "true try typedef typename union unsigned using virtual void volatile while".split()
    ),
}
_LANG_FN = {
    "python": set("print range len sum min max abs zip enumerate sorted list dict set round float int map isinstance".split()),
    "csharp": set("Awake Start Update FixedUpdate LateUpdate Debug Log Clamp Lerp Slerp Dot Cross Normalize".split()),
    "glsl": set("normalize dot cross reflect pow max min clamp mix length distance texture smoothstep".split()),
    "js": set("console requestAnimationFrame setAnimationLoop addEventListener querySelector Promise Math".split()),
    "cpp": set("xrCreateSession xrLocateSpace xrWaitFrame xrBeginFrame xrEndFrame std printf".split()),
}


def _highlight_markup(src: str, lang: str) -> str:
    """HTML, CSS, shell, JSON and plain text, with the same classes as highlight()."""
    if lang == "text":
        return esc(src)
    if lang == "html":
        pat = r"(?P<c><!--[\s\S]*?-->)|(?P<k></?[A-Za-z][A-Za-z0-9-]*|/?>|<!DOCTYPE)|(?P<s>\"[^\"\n]*\"|'[^'\n]*')|(?P<o>[\s\S])"
    elif lang == "css":
        pat = r"(?P<c>/\*[\s\S]*?\*/)|(?P<k>@[a-z-]+|![a-z]+)|(?P<s>\"[^\"\n]*\"|'[^'\n]*')|(?P<n>-?\b\d+(?:\.\d+)?(?:px|rem|em|%|vh|vw|fr|s|ms|deg)?\b|#[0-9A-Fa-f]{3,8}\b)|(?P<f>[a-z-]+(?=\s*:[^:]))|(?P<o>[\s\S])"
    elif lang == "json":
        pat = r"(?P<f>\"[^\"\n]*\"(?=\s*:))|(?P<s>\"[^\"\n]*\")|(?P<n>-?\b\d+(?:\.\d+)?\b)|(?P<k>\btrue\b|\bfalse\b|\bnull\b)|(?P<o>[\s\S])"
    else:  # bash
        pat = r"(?P<c>#[^\n]*)|(?P<s>\"[^\"\n]*\"|'[^'\n]*')|(?P<k>^\s*[a-z][a-z0-9-]*|(?<=\|)\s*[a-z][a-z0-9-]*)|(?P<o>[\s\S])"
    out = []
    for m in re.finditer(pat, src, re.M):
        kind, val = m.lastgroup, m.group(0)
        out.append(esc(val) if kind == "o" else f'<span class="{kind}">{esc(val)}</span>')
    return "".join(out)


def highlight(src: str, lang: str = "python") -> str:
    """Minimal highlighter for the deck classes k (keyword), s (string), c (comment), n (number), f (function)."""
    lang = {"ts": "js", "javascript": "js", "typescript": "js", "cs": "csharp", "c#": "csharp", "c++": "cpp",
            "sh": "bash", "shell": "bash"}.get(lang, lang)
    if lang in ("html", "css", "bash", "json", "text"):
        return _highlight_markup(src, lang)
    kw = _LANG_KW.get(lang, _LANG_KW["python"])
    fn = _LANG_FN.get(lang, _LANG_FN["python"])
    comment_pat = r"#[^\n]*" if lang == "python" else r"//[^\n]*|/\*[\s\S]*?\*/"
    tokens = re.compile(
        rf"(?P<c>{comment_pat})|(?P<s>'[^'\n]*'|\"[^\"\n]*\"|`[^`\n]*`)|(?P<n>\b\d+(?:\.\d+)?(?:e-?\d+)?f?\b)|(?P<w>[A-Za-z_][A-Za-z_0-9]*)|(?P<o>.)",
        re.S,
    )
    out = []
    for m in tokens.finditer(src):
        kind, val = m.lastgroup, m.group(0)
        if kind == "c":
            out.append(f'<span class="c">{esc(val)}</span>')
        elif kind == "s":
            out.append(f'<span class="s">{esc(val)}</span>')
        elif kind == "n":
            out.append(f'<span class="n">{esc(val)}</span>')
        elif kind == "w":
            if val in kw:
                out.append(f'<span class="k">{val}</span>')
            elif val in fn or re.match(r"\s*\(", src[m.end():m.end() + 2] or ""):
                out.append(f'<span class="f">{val}</span>')
            else:
                out.append(val)
        else:
            out.append(esc(val))
    return "".join(out)


def code(src: str, name: str = "", out: str | None = None, size: str = "sm", lang: str = "python", marks=()) -> str:
    """Code block. `marks` = [(line_index, step, until), ...] draws line highlights for the player."""
    src = src.strip("\n")
    bands = "".join(
        f'<div class="hlband rv" data-step="{st}" data-until="{un}" '
        f'style="top:calc(14px + {ln * 1.5}em - 1px);height:calc(1.5em + 2px)"></div>'
        for ln, st, un in marks
    )
    o = f'<div class="out">{esc(out)}</div>' if out is not None else ""
    bar = f'<div class="bar"><span>{esc(name)}</span><span></span></div>' if name else ""
    return f'<div class="code {size}">{bar}<pre>{bands}{highlight(src, lang)}</pre>{o}</div>'


def traced_code(src: str, name: str, trace, out: str | None = None, size: str = "sm", lang: str = "python") -> str:
    """Code read line by line: trace = [(line_index, caption_html), ...]."""
    marks = [(ln, i, i + 1) for i, (ln, _) in enumerate(trace, 1)]
    return stack(code(src, name, out, size, lang=lang, marks=marks), captions([c for _, c in trace]), gap=12)


# --- figures -------------------------------------------------------------------------------
class Plot:
    """A 2-D chart in data coordinates, drawn as an SVG figure with optional animation steps."""

    def __init__(self, x0, x1, y0, y1, w=760, h=380, pad=(52, 24, 22, 44), label="Figure"):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.w, self.h = w, h
        self.l, self.r, self.t, self.b = pad
        self.parts = []
        self.axes_svg = ""
        self.label = label

    def sx(self, x):
        return self.l + (x - self.x0) / (self.x1 - self.x0) * (self.w - self.l - self.r)

    def sy(self, y):
        return self.h - self.b - (y - self.y0) / (self.y1 - self.y0) * (self.h - self.t - self.b)

    def add(self, svg: str, step=None, until=None, cls=""):
        if step is None and not cls:
            self.parts.append(svg)
        else:
            self.parts.append(f"<g{_rv_attrs(step, until, cls)}>{svg}</g>")
        return self

    def axes(self, xticks=(), yticks=(), xlabel="", ylabel="", grid=True, fmt=lambda v: num(v, 2)):
        g = []
        X0, X1, Y0, Y1 = self.sx(self.x0), self.sx(self.x1), self.sy(self.y0), self.sy(self.y1)
        for v in yticks:
            y = self.sy(v)
            if grid:
                g.append(f'<line x1="{X0:.1f}" y1="{y:.1f}" x2="{X1:.1f}" y2="{y:.1f}" stroke="#E3E4E6" stroke-width="1"/>')
            g.append(self._text(X0 - 8, y, fmt(v), size=12, anchor="end", fill=INK3))
        for v in xticks:
            x = self.sx(v)
            if grid:
                g.append(f'<line x1="{x:.1f}" y1="{Y0:.1f}" x2="{x:.1f}" y2="{Y1:.1f}" stroke="#EFEFED" stroke-width="1"/>')
            g.append(self._text(x, Y0 + 18, fmt(v), size=12, anchor="middle", fill=INK3))
        g.append(f'<line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X1:.1f}" y2="{Y0:.1f}" stroke="{INK3}" stroke-width="1.2"/>')
        g.append(f'<line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X0:.1f}" y2="{Y1:.1f}" stroke="{INK3}" stroke-width="1.2"/>')
        if xlabel:
            g.append(self._text(X1, Y0 + 36, xlabel, size=13, anchor="end", fill=INK2))
        if ylabel:
            g.append(self._text(X0 + 6, Y1 + 2, ylabel, size=13, anchor="start", fill=INK2))
        self.axes_svg = "".join(g)
        return self

    @staticmethod
    def _text(x, y, s, size=14, anchor="start", fill=INK, weight=500, cls=""):
        c = f' class="{cls}"' if cls else ""
        return (
            f'<text{c} x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central" '
            f'style="fill:{fill}" font-weight="{weight}">{esc(s)}</text>'
        )

    def text(self, x, y, s, size=14, anchor="start", fill=INK, weight=500, step=None, until=None, data=True):
        X, Y = (self.sx(x), self.sy(y)) if data else (x, y)
        return self.add(self._text(X, Y, s, size, anchor, fill, weight), step, until)

    def dots(self, pts, fill=NAVY, r=6, step=None, until=None, stroke="#fff", shape="o", opacity=1):
        out = []
        for x, y in pts:
            X, Y = self.sx(x), self.sy(y)
            if shape == "x":
                d = r * 0.85
                out.append(
                    f'<path d="M{X-d:.1f},{Y-d:.1f}L{X+d:.1f},{Y+d:.1f}M{X-d:.1f},{Y+d:.1f}L{X+d:.1f},{Y-d:.1f}" '
                    f'stroke="{fill}" stroke-width="2.6" stroke-linecap="round" opacity="{opacity}"/>'
                )
            elif shape == "s":
                out.append(f'<rect x="{X-r:.1f}" y="{Y-r:.1f}" width="{2*r}" height="{2*r}" fill="{fill}" stroke="{stroke}" stroke-width="2" opacity="{opacity}"/>')
            else:
                out.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2" opacity="{opacity}"/>')
        return self.add("".join(out), step, until)

    def line(self, pts, stroke=NAVY, width=2.5, dash=None, step=None, until=None, opacity=1, arrow=False):
        d = "M" + "L".join(f"{self.sx(x):.1f},{self.sy(y):.1f}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        mk = f' marker-end="url(#ah-{stroke[1:]})"' if arrow else ""
        svg = (
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}"{da} stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{opacity}"{mk}/>'
        )
        if arrow:
            svg = (
                f'<defs><marker id="ah-{stroke[1:]}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{stroke}"/></marker></defs>' + svg
            )
        return self.add(svg, step, until)

    def fn(self, f, stroke=NAVY, width=2.5, step=None, until=None, n=160, lo=None, hi=None, dash=None, clip=True):
        lo = self.x0 if lo is None else lo
        hi = self.x1 if hi is None else hi
        pts = []
        for i in range(n + 1):
            x = lo + (hi - lo) * i / n
            y = f(x)
            if clip:
                y = max(self.y0 - (self.y1 - self.y0) * 0.02, min(self.y1 + (self.y1 - self.y0) * 0.02, y))
            pts.append((x, y))
        return self.line(pts, stroke, width, dash, step, until)

    def rect(self, x, y, w, h, fill, opacity=0.12, step=None, until=None, stroke="none"):
        X, Y = self.sx(x), self.sy(y + h)
        W, H = self.sx(x + w) - self.sx(x), self.sy(y) - self.sy(y + h)
        return self.add(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{W:.1f}" height="{H:.1f}" fill="{fill}" opacity="{opacity}" stroke="{stroke}"/>', step, until)

    def regions(self, classify, colours, nx=60, ny=40, opacity=0.16, step=None, until=None):
        """Colour the plane by predicted class: classify(x, y) -> index into colours (or None)."""
        cw = (self.x1 - self.x0) / nx
        ch = (self.y1 - self.y0) / ny
        out = []
        for i in range(nx):
            for j in range(ny):
                k = classify(self.x0 + (i + 0.5) * cw, self.y0 + (j + 0.5) * ch)
                if k is None:
                    continue
                X, Y = self.sx(self.x0 + i * cw), self.sy(self.y0 + (j + 1) * ch)
                W, H = self.sx(self.x0 + (i + 1) * cw) - X, self.sy(self.y0 + j * ch) - Y
                out.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{W + 0.6:.1f}" height="{H + 0.6:.1f}" fill="{colours[k]}"/>')
        return self.add(f'<g opacity="{opacity}">{"".join(out)}</g>', step, until)

    def raw(self, svg, step=None, until=None):
        return self.add(svg, step, until)

    _clips = 0

    def svg(self, clip: bool = True) -> str:
        """Data layers are clipped to the plot frame (with a small margin for markers)."""
        Plot._clips += 1
        cid = f"clip-{Plot._clips}"
        m = 8
        x, y = self.l - m, self.t - m
        w, h = self.w - self.l - self.r + 2 * m, self.h - self.t - self.b + 2 * m
        body = "".join(self.parts)
        if clip:
            body = (f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>'
                    f'<g clip-path="url(#{cid})">{body}</g>')
        return (
            f'<svg class="fig" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.label)}">'
            + self.axes_svg + body + "</svg>"
        )


def legend(items) -> str:
    """Legend under a figure: [(colour, label, shape)]."""
    out = []
    for colour, label, shape in items:
        sw = (
            f'<span style="display:inline-block;width:18px;height:3px;background:{colour};vertical-align:middle"></span>'
            if shape == "line"
            else f'<span style="display:inline-block;width:11px;height:11px;border-radius:{"50%" if shape == "o" else "2px"};'
            f'background:{colour};vertical-align:middle"></span>'
        )
        out.append(f'<span style="display:inline-flex;align-items:center;gap:8px;margin-right:18px">{sw}{label}</span>')
    return f'<p class="cap" style="text-align:left;font-weight:500">{"".join(out)}</p>'


def caption(s: str) -> str:
    return f'<p class="cap" style="text-align:left;font-weight:400">{s}</p>'


# --- linear algebra and small numerics, enough for the figures -----------------------------
def solve(A, b):
    """Gaussian elimination with partial pivoting."""
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def lstsq(X, y, lam=0.0, penalize_first=False):
    """(XᵀX + λI)⁻¹Xᵀy, the intercept column (first) left unpenalised by default."""
    p = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(p)] for i in range(p)]
    for i in range(p):
        if i > 0 or penalize_first:
            A[i][i] += lam
    b = [sum(r[i] * yy for r, yy in zip(X, y)) for i in range(p)]
    return solve(A, b)


def sigmoid(z):
    return 1 / (1 + math.exp(-z)) if z > -60 else 0.0


def logistic_fit(X, y, alpha=0.5, iters=2000, lam=0.0, snapshots=()):
    """Batch gradient descent on the binary cross-entropy. X rows start with 1.
    Returns the weights, and the weights at the iterations listed in `snapshots`."""
    p = len(X[0])
    w = [0.0] * p
    snaps = {}
    for it in range(1, iters + 1):
        pr = [sigmoid(sum(a * b for a, b in zip(r, w))) for r in X]
        g = [sum((pi - yi) * r[j] for pi, yi, r in zip(pr, y, X)) / len(X) + (lam * w[j] if j else 0) for j in range(p)]
        w = [wj - alpha * gj for wj, gj in zip(w, g)]
        if it in snapshots:
            snaps[it] = list(w)
    return w, snaps


def log_loss(X, y, w):
    eps = 1e-12
    s = 0.0
    for r, yi in zip(X, y):
        pi = min(max(sigmoid(sum(a * b for a, b in zip(r, w))), eps), 1 - eps)
        s -= yi * math.log(pi) + (1 - yi) * math.log(1 - pi)
    return s / len(X)


def softmax(z):
    m = max(z)
    e = [math.exp(v - m) for v in z]
    t = sum(e)
    return [v / t for v in e]


def mse(y, yhat):
    return sum((a - b) ** 2 for a, b in zip(y, yhat)) / len(y)


class Rng:
    """Small seeded generator (LCG) so figures are identical on every run."""

    def __init__(self, seed=7):
        self.s = seed

    def uniform(self, a=0.0, b=1.0):
        self.s = (1103515245 * self.s + 12345) % 2**31
        return a + (b - a) * self.s / 2**31

    def gauss(self, mu=0.0, sd=1.0):
        u1, u2 = max(self.uniform(), 1e-12), self.uniform()
        return mu + sd * math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)


# --- the session file ---------------------------------------------------------------------
class Session:
    def __init__(self, course: str, slug: str, title: str, summary: str, part: str = ""):
        self.course, self.slug = course, slug
        self.meta = {"title": title, "summary": summary, "part": part}
        self.blocks, self._used = [], set()

    def _id(self, title):
        base = "s-" + (slugify(title)[:60] or "section")
        a, i = base, 2
        while a in self._used:
            a, i = f"{base}-{i}", i + 1
        self._used.add(a)
        return a

    def chapter(self, title: str, sub: str = ""):
        self.blocks.append({"kind": "chapter", "id": self._id(title), "title": title, "sub": sub})

    def section(self, title: str, body: str, tag: str = "", tone: str = "", notes: str = "", folded: bool = False):
        marks = [int(m) for m in re.findall(r'data-step="(\d+)"', body)]
        steps = max(marks, default=0)
        # Final state: what is visible at the last step carries the class "on".
        body = re.sub(r'<[a-z]+[^>]*?class="rv[^"]*"[^>]*?data-step="((\d+))"(?:[^>]*?data-until="((\d+))")?[^>]*>',
                      lambda m: mark_tag(m, steps), body)
        if notes and not notes.lstrip().startswith("<"):
            notes = "".join(f"<p>{p}</p>" for p in notes.split("\n\n"))
        self.blocks.append({
            "kind": "section", "id": self._id(title), "title": title, "tag": tag, "tone": tone,
            "folded": folded, "html": body, "steps": steps, "notes": notes,
        })

    def exercise(self, n: int, title: str, statement: str, solution: str, minutes: int | None = None, notes: str = ""):
        """An exercise and its folded correction, as in the decks."""
        tag = f"À vous · {minutes} min" if minutes else "À vous"
        self.section(f"Exercice {n} · {title}", statement, tag=tag, tone="v")
        self.section(f"Corrigé {n} · {title}", solution, tag="Corrigé", tone="g", folded=True, notes=notes)

    def vote(self, title: str, question: str, options, answer: str, explanation: str, notes: str = ""):
        self.blocks.append({
            "kind": "quiz", "id": self._id(title), "title": title, "tag": "Vote", "notes": notes,
            "question": question if question.startswith("<") else f"<p>{question}</p>",
            "options": [{"id": chr(65 + i), "html": f"<span>{o}</span>"} for i, o in enumerate(options)],
            "answer": answer,
            "explanation": explanation if explanation.startswith("<") else f"<p>{explanation}</p>",
        })

    def write(self):
        d = OUT / self.course
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{self.slug}.json").write_text(
            json.dumps({"session": self.meta, "blocks": self.blocks}, ensure_ascii=False, indent=1), encoding="utf-8",
            newline="\n"
        )
        n = sum(1 for b in self.blocks if b["kind"] != "chapter")
        print(f"{self.course}/{self.slug}: {n} sections")


def mark_tag(m, steps):
    tag_open = m.group(0)
    start = int(m.group(2))
    until = m.group(4)
    vis = start <= steps and (until is None or steps < int(until))
    return tag_open.replace('class="rv', 'class="rv on', 1) if vis else tag_open
