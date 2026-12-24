"""Printable page (A4) of a chapter's reading version, used by scripts/make_pdfs.py."""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PRINT_CSS = """
@page { size: A4; margin: 16mm 15mm 17mm; @bottom-right { content: counter(page); font: 9pt 'Segoe UI', sans-serif; color: #7a7f88; } }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font: 15px/1.5 Figtree, 'Segoe UI', system-ui, sans-serif; color: #15171b; --font-sans: Figtree, 'Segoe UI'; }
.cover { border-bottom: 2px solid #1c3a66; padding-bottom: 18px; margin-bottom: 8px; }
.cover p { margin: 0; color: #41454c; }
.cover h1 { font-size: 34px; line-height: 1.12; margin: 10px 0 12px; color: #0e2547; }
h2.part { font-size: 27px; line-height: 1.15; color: #0e2547; border-top: 2px solid #1c3a66; padding-top: 14px; margin: 44px 0 0; break-after: avoid; }
h2.part + p { color: #41454c; margin: 6px 0 0; break-after: avoid; }
section { margin-top: 30px; }
.hd3 { display: flex; justify-content: space-between; align-items: baseline; gap: 20px; border-top: 1px solid #cfd1d5; padding-top: 12px; margin-bottom: 14px; break-after: avoid; break-inside: avoid; }
.hd3 h3 { font-size: 20px; line-height: 1.2; margin: 0; }
.hd3 span { font-size: 12.5px; color: #56769a; white-space: nowrap; }
.hd3 + .lx, .hd3 + .lx > .s-body > :first-child { break-before: avoid; }
.lx svg.fig + .cap, .lx :has(> svg.fig) + .cap { padding-top: 22px; }
section.hand .hd3 { border-top: 2px solid #c98a12; } section.hand .hd3 span { color: #7d5310; }
section.first .hd3 { border-top: 2px solid #1e6b47; } section.first .hd3 span { color: #1e6b47; }
.lx .co, .lx .eq, .lx tr, .lx svg.fig, .lx .st, .lx .k, .lx .code, .lx .ans, .lx .qbox { break-inside: avoid; }
.lx .cols { grid-template-columns: minmax(0, 1fr) !important; }
.lx .cols > *, .lx .stack > * { min-width: 0; }
.lx svg.fig { max-height: 330px; }
.lx .code pre { white-space: pre-wrap; }
.lx .tw { overflow: visible; }
.lx p math, .lx li math { display: inline-math; overflow: visible; padding: 0; vertical-align: baseline; }
.lx-reveal > summary { list-style: none; font-weight: 600; }
.opts { list-style: none; padding: 0; margin: 10px 0; } .opts li { margin: 5px 0; }
"""


def page(course: dict, session: dict) -> str:
    blocks = json.loads((ROOT / "content" / "decks" / course["id"] / f"{session['slug']}.json").read_text(encoding="utf-8"))["blocks"]
    css = "".join((ROOT / "src" / "styles" / f).read_text(encoding="utf-8") for f in ("deck-base.css", "deck-house.css"))
    e = html.escape
    out = []
    for b in blocks:
        if b["kind"] == "chapter":
            out.append(f'<h2 class="part">{e(b["title"])}</h2>' + (f'<p>{e(b["sub"])}</p>' if b.get("sub") else ""))
            continue
        cls = "" if not b["id"].startswith("e-") else ("first" if b["title"].startswith("L’essentiel") else "hand")
        tag = "Question" if b["kind"] == "quiz" else b.get("tag", "")
        if b["kind"] == "quiz":
            opts = "".join(f'<li><b>{o["id"]}.</b> {o["html"]}</li>' for o in b["options"])
            body = f'{b["question"]}<ul class="opts">{opts}</ul><div class="ans"><b>Réponse : {b["answer"]}.</b> {b["explanation"]}</div>'
        else:
            body = re.sub(r"<details(?![^>]*\bopen\b)", "<details open", b["html"])
        out.append(f'<section class="{cls}"><div class="hd3"><h3>{e(b["title"])}</h3><span>{e(tag)}</span></div>'
                   f'<div class="lx"><div class="s-body">{body}</div></div></section>')
    return (f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>{e(session["title"])}</title>'
            f"<style>{css}{PRINT_CSS}</style></head><body><div class=\"cover\"><p>{e(course['title'])} · Chapitre {session['n']}</p>"
            f'<h1>{e(session["title"])}</h1><p>{e(session["summary"])}</p><p>Pr Ihababdelbasset ANNAKI</p></div>'
            + "".join(out) + "</body></html>")
