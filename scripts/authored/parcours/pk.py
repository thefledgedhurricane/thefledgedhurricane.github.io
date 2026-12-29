"""
Boîte à outils des cours écrits pour les parcours : celle de kit.py et mathml.py, plus
`demo`, un bloc de code dont la sortie affichée est la sortie réelle du programme.

Les sorties sont gardées dans outputs/. Quand un exemple change, relancer la construction avec
un Python qui a numpy, pandas, scipy, scikit-learn et torch ; un fichier de chapitre peut aussi
être lancé seul, et plusieurs en parallèle :

    PARCOURS_PY=/chemin/venv/bin/python python scripts/build_parcours.py
"""

import hashlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import mathml  # noqa: E402
from kit import *  # noqa: E402,F401,F403
from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET,  # noqa: E402,F401
                 Plot, Session, code, esc, num)
from mathml import eqm, tex  # noqa: E402,F401

mathml._GREEK.update({"delta": "δ", "tau": "τ", "omega": "ω", "kappa": "κ", "psi": "ψ", "Delta": "Δ", "Lambda": "Λ",
                      "ell": "ℓ", "Phi": "Φ"})
mathml._OPS.update({"odot": "⊙", "sim": "∼", "mapsto": "↦", "ll": "≪", "gg": "≫", "forall": "∀"})
mathml._IDENT.update({"R": "ℝ", "E": "𝔼", "N": "𝒩", "L": "ℒ"})
mathml._BIG.update({"int": "∫"})

_STORE = HERE / "outputs"
used = set()


def demo(src: str, name: str, size: str = "sm") -> str:
    src = src.strip("\n")
    key = hashlib.sha1(src.encode()).hexdigest()[:16]
    used.add(key)
    f = _STORE / f"{key}.txt"
    if not f.exists():
        py = os.environ.get("PARCOURS_PY")
        if not py:
            raise SystemExit(f"{name} : exemple nouveau ou modifié, définir PARCOURS_PY pour l’exécuter")
        r = subprocess.run([py, "-W", "ignore", "-c", src], capture_output=True, text=True, timeout=600)
        if r.returncode:
            raise SystemExit(f"{name} : échec\n{r.stderr}")
        _STORE.mkdir(exist_ok=True)
        f.write_text(r.stdout.rstrip() + "\n", encoding="utf-8", newline="\n")
    return code(src, name, out=f.read_text(encoding="utf-8").rstrip("\n"), size=size)


def project(step, items, result):
    """Étape du projet fil rouge, à la fin de chaque chapitre."""
    from kit import co, corr, lead
    return lead(step) + corr(items, animate=False) + co("ex", "Vous avez réussi si…", result)


def prune():
    """Retire les sorties qui ne servent plus à aucun chapitre."""
    for f in _STORE.glob("*.txt"):
        if f.stem not in used:
            f.unlink()


def goals(items):
    from kit import co, ul
    return co("key", "À la fin du chapitre, vous saurez…", ul(items))


def boxes(items, w=760, h=150, colour=NAVY, label="Schéma"):
    """Chaîne de boîtes reliées par des flèches : [(titre, sous-titre[, couleur]), ...], révélées une à une."""
    n = len(items)
    gap = 34
    bw = (w - 20 - gap * (n - 1)) / n
    out = []
    for i, it in enumerate(items):
        t, s = it[0], it[1]
        c = it[2] if len(it) > 2 else colour
        x = 10 + i * (bw + gap)
        g = (f'<rect x="{x:.1f}" y="30" width="{bw:.1f}" height="{h - 60}" rx="10" fill="{CANVAS}" stroke="{c}" stroke-width="2"/>'
             f'<text x="{x + bw / 2:.1f}" y="{h / 2 - 11}" font-size="15" text-anchor="middle" style="fill:{c}" font-weight="700">{esc(t)}</text>'
             f'<text x="{x + bw / 2:.1f}" y="{h / 2 + 14}" font-size="12.5" text-anchor="middle" style="fill:{INK2}">{esc(s)}</text>')
        if i:
            g += (f'<path d="M{x - gap + 4:.1f},{h / 2}H{x - 9:.1f}" stroke="{INK3}" stroke-width="2"/>'
                  f'<path d="M{x - 11:.1f},{h / 2 - 5}L{x - 3:.1f},{h / 2}L{x - 11:.1f},{h / 2 + 5}z" fill="{INK3}"/>')
        out.append(f'<g class="rv" data-step="{i + 1}">{g}</g>')
    return f'<svg class="fig" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{"".join(out)}</svg>'


def network(layers, names=(), w=560, h=300, label="Réseau de neurones"):
    """Réseau dense : layers = tailles des couches ; une couche par étape."""
    cs = [STEEL] + [NAVY] * (len(layers) - 2) + [GREEN]
    pos = []
    for i, n in enumerate(layers):
        x = 50 + i * (w - 100) / (len(layers) - 1)
        pos.append([(x, (h - 30) / 2 + (j - (n - 1) / 2) * min(58, (h - 70) / max(n, 1))) for j in range(n)])
    out = []
    for i, layer in enumerate(pos):
        g = ""
        if i:
            g += "".join(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{LINE}" stroke-width="1.3"/>'
                         for a, b in pos[i - 1] for x, y in layer)
        g += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="{cs[i]}" stroke="#fff" stroke-width="2"/>' for x, y in layer)
        if i:  # les traits passent sous les neurones de la couche précédente
            g += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="{cs[i - 1]}" stroke="#fff" stroke-width="2"/>' for x, y in pos[i - 1])
        if i < len(names):
            g += f'<text x="{layer[0][0]:.1f}" y="{h - 12}" font-size="13" text-anchor="middle" style="fill:{INK2}">{esc(names[i])}</text>'
        out.append(f'<g class="rv" data-step="{i + 1}">{g}</g>')
    return f'<svg class="fig" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{"".join(out)}</svg>'


def grid(rows, w=300, cell=44, hot=(), title="", fmt=lambda v: num(v, 2), shade=False):
    """Matrice dessinée ; hot = cases mises en avant ; shade colore selon la valeur (0 à 1)."""
    H = len(rows) * cell + (28 if title else 6)
    W = len(rows[0]) * cell + 6
    y0 = 24 if title else 3
    g = f'<text x="{W / 2}" y="13" font-size="13" text-anchor="middle" style="fill:{INK2}" font-weight="600">{esc(title)}</text>' if title else ""
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            on = (i, j) in hot
            fill = "#FEF1D8" if on else CANVAS
            col, op = (AMBER if on else INK), 1
            extra = ""
            if shade:
                extra = f'<rect x="{3 + j * cell}" y="{y0 + i * cell}" width="{cell}" height="{cell}" fill="{NAVY}" opacity="{max(0, min(1, v)):.2f}"/>'
                col = "#fff" if v > 0.45 else INK
            t = v if isinstance(v, str) else fmt(v)
            g += (f'<rect x="{3 + j * cell}" y="{y0 + i * cell}" width="{cell}" height="{cell}" fill="{fill}" stroke="{LINE}"/>{extra}'
                  f'<text x="{3 + (j + .5) * cell}" y="{y0 + (i + .5) * cell}" font-size="13" text-anchor="middle" '
                  f'dominant-baseline="central" style="fill:{col}" font-weight="600">{esc(t)}</text>')
    return f'<svg class="fig" viewBox="0 0 {W} {H}" style="max-width:{w}px" role="img" aria-label="{esc(title or "Matrice")}">{g}</svg>'
