r"""
Small LaTeX → MathML converter for the course formulas (real fractions, sums, roots, matrices).

    tex(r"\frac{1}{n}\sum_i e_i^2")            → <math>…</math>, inline
    eqm(r"\hat{y} = w x + b", size="sm")       → <div class="eq m sm"><math display="block">…

Same markup and classes as the formulas of the imported decks, so the site's styles apply.
Decimals use the French comma (0,5); separate the items of a list with « ; ».
"""

import re

_GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "varepsilon": "ε", "epsilon": "ε", "eta": "η", "theta": "θ",
    "lambda": "λ", "mu": "μ", "pi": "π", "rho": "ρ", "sigma": "σ", "phi": "φ", "Sigma": "Σ",
}
_OPS = {
    "cdot": "·", "times": "×", "leftarrow": "←", "to": "→", "le": "≤", "ge": "≥", "approx": "≈", "propto": "∝",
    "pm": "±", "dots": "…", "in": "∈", "Rightarrow": "⇒", "ne": "≠",
}
_IDENT = {"partial": "∂", "nabla": "∇", "infty": "∞", "cN": "𝒩"}
_FUNCS = {"log", "ln", "min", "max", "exp"}
_BIG = {"sum": "∑", "prod": "∏"}
_TOKEN = re.compile(r"\\\\|\\[A-Za-z]+|\\[,;{}|]|\d+(?:,\d+)?|[^\s]")


def _bold(ch):
    """Upright bold letter of the mathematical alphabet: math fonts have no bold weight."""
    if "A" <= ch <= "Z":
        return chr(0x1D400 + ord(ch) - 65)
    if "a" <= ch <= "z":
        return chr(0x1D41A + ord(ch) - 97)
    return ch


class _Parser:
    def __init__(self, src):
        self.src = src
        # \text{…} is kept whole, spaces included.
        self.texts = []
        src = re.sub(r"\\text\{([^}]*)\}", self._keep, src)
        self.t = _TOKEN.findall(src)
        self.i = 0

    def _keep(self, m):
        self.texts.append(m.group(1))
        return f" \\TEXT{chr(65 + len(self.texts) - 1)} "

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        tok = self.peek()
        if tok is None:
            raise ValueError(f"formule incomplète : {self.src}")
        self.i += 1
        return tok

    def row(self, stop=()):
        out = []
        while self.peek() is not None and self.peek() not in stop:
            out.append(self.scripted(first=not out or out[-1].startswith("<mo")))
        return "<mrow>" + "".join(out) + "</mrow>"

    def group(self):
        if self.peek() == "{":
            self.next()
            r = self.row(("}",))
            self.next()
            return r
        return self.atom(True)[0]

    def scripted(self, first):
        base, big = self.atom(first)
        sub = sup = None
        while self.peek() in ("_", "^"):
            if self.next() == "_":
                sub = self.group()
            else:
                sup = self.group()
        if sub is None and sup is None:
            return base
        a, b = ("munder", "mover") if big else ("msub", "msup")
        if sub is not None and sup is not None:
            tag = "munderover" if big else "msubsup"
            return f"<{tag}>{base}{sub}{sup}</{tag}>"
        return f"<{a}>{base}{sub}</{a}>" if sub is not None else f"<{b}>{base}{sup}</{b}>"

    def atom(self, first):
        """(MathML, is a big operator)"""
        k = self.next()
        if k == "{":
            r = self.row(("}",))
            self.next()
            return r, False
        if k[0].isdigit():
            return f"<mn>{k}</mn>", False
        if k[0] == "\\" and len(k) > 1:
            return self.command(k[1:], first)
        if k in "-−":
            unary = ' form="prefix" lspace="0" rspace="0"' if first else ""
            return f"<mo{unary}>−</mo>", False
        if k == "'":
            return "<mo>′</mo>", False
        if k in "|‖":  # absolute value, norm, « sachant »: no operator spacing
            return f'<mo stretchy="false" lspace="0" rspace="0">{k}</mo>', False
        if k in "()[]":
            return f'<mo stretchy="false">{k}</mo>', False
        if k == "<":
            return "<mo>&lt;</mo>", False
        if k in "+=,;:>/…%":
            return f"<mo>{k}</mo>", False
        return f"<mi>{k}</mi>", False

    def command(self, c, first):
        if c.startswith("TEXT"):
            # Browsers trim ordinary spaces at both ends of <mtext>.
            words = re.sub(r"^ | $", "\u00a0", self.texts[ord(c[4]) - 65])
            return f"<mtext>{words}</mtext>", False
        if c in _GREEK:
            return f"<mi>{_GREEK[c]}</mi>", False
        if c in _IDENT:
            return f"<mi>{_IDENT[c]}</mi>", False
        if c in _OPS:
            return f"<mo>{_OPS[c]}</mo>", False
        if c in _FUNCS:
            before = "" if first else '<mspace width="0.17em"/>'
            after = "" if self.peek() == "(" else '<mspace width="0.17em"/>'
            return f"{before}<mi>{c}</mi>{after}", False
        if c in _BIG:
            return f'<mo largeop="true" movablelimits="false">{_BIG[c]}</mo>', True
        if c == ",":
            return '<mspace width="0.17em"/>', False
        if c == ";":
            return '<mspace width="0.28em"/>', False
        if c == "quad":
            return '<mspace width="2em"/>', False
        if c in ("{", "}"):
            return f'<mo stretchy="false">{c}</mo>', False
        if c == "|":
            return '<mo stretchy="false" lspace="0" rspace="0">‖</mo>', False
        if c == "frac":
            return f"<mfrac>{self.group()}{self.group()}</mfrac>", False
        if c == "sqrt":
            return f"<msqrt>{self.group()}</msqrt>", False
        if c in ("hat", "bar"):
            mark = "ˆ" if c == "hat" else "¯"
            return f'<mover accent="true">{self.group()}<mo stretchy="false">{mark}</mo></mover>', False
        if c == "b":  # vectors and matrices, upright bold
            inner = re.sub(r"</?m\w+[^>]*>", "", self.group())
            return "<mi>" + "".join(_bold(ch) for ch in inner) + "</mi>", False
        if c == "T":  # transpose
            return '<mi mathvariant="normal">T</mi>', False
        if c == "left":
            opening = self.next().lstrip("\\")
            body = self.row(("\\right",))
            self.next()
            closing = self.next().lstrip("\\")
            return (f'<mrow><mo fence="true" stretchy="true">{opening}</mo>{body}'
                    f'<mo fence="true" stretchy="true">{closing}</mo></mrow>'), False
        if c == "mat":  # \mat{a & b \\ c & d}
            self.next()
            rows, cells = [], []
            while True:
                cells.append(f"<mtd>{self.row(('&', chr(92) * 2, '}'))}</mtd>")
                k = self.next()
                if k != "&":
                    rows.append(f"<mtr>{''.join(cells)}</mtr>")
                    cells = []
                if k == "}":
                    break
            return ('<mrow><mo fence="true" stretchy="true">(</mo>'
                    f'<mtable>{"".join(rows)}</mtable><mo fence="true" stretchy="true">)</mo></mrow>'), False
        raise ValueError(f"commande inconnue \\{c} dans : {self.src}")


def _convert(src):
    p = _Parser(src)
    r = p.row()
    if p.peek() is not None:
        raise ValueError(f"formule mal fermée : {src}")
    return r


def tex(src: str) -> str:
    # Fractions keep their full size inside a sentence: they are read, not skimmed.
    big = ' displaystyle="true"' if "\\frac" in src else ""
    return f"<math{big}>{_convert(src)}</math>"


def eqm(src: str, size: str = "sm", step=None, until=None) -> str:
    rv = "" if step is None else " rv"
    data = "" if step is None else f' data-step="{step}"' + (f' data-until="{until}"' if until is not None else "")
    # The kit looks for class="rv…" first, so that class leads when the formula is a step.
    cls = f"rv eq m {size}" if rv else f"eq m {size}"
    return f'<div class="{cls.strip()}"{data}><math display="block">{_convert(src)}</math></div>'
