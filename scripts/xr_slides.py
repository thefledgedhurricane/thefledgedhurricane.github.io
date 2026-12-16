"""
Compile an authored kit.py Session document ({"session": ..., "blocks": [...]})
into a standalone interactive 1280×720 HTML slide deck under public/cours/<course>/<slug>.html,
reusing the exact house presentation shell, fonts, annotation tools, zoom, notes drawer,
and step-animation runtime.
"""

import html
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DECK = ROOT / "public" / "cours" / "intelligence-artificielle" / "s03-recherche-informee.html"

EXTRA_SLIDE_CSS = """<style id="xr-slide-fit">
.s-body { min-height: 0; overflow: hidden; }
.s-body svg.fig { max-height: 315px; width: 100%; height: auto; margin: 0 auto; }
.s-body .cols svg.fig { max-height: 360px; }
.s-body details.lx-reveal { background: var(--canvas); border-radius: 12px; padding: 10px 16px; border-left: 4px solid var(--blue); }
.s-body details.lx-reveal > summary { cursor: pointer; font-weight: 700; color: var(--blue-ink); font-size: 17px; }
.s-body details.lx-reveal > .lx-reveal-bd { margin-top: 8px; font-size: 17px; }
</style>"""

AUTOFIT_BODY_JS = """<script>
(function () {
  function fitBodies() {
    var slides = document.querySelectorAll('.slide:not(.cover):not(.secs)');
    slides.forEach(function (s) {
      var panel = s.querySelector('.panel');
      var head = s.querySelector('.s-head');
      var body = s.querySelector('.s-body');
      var foot = s.querySelector('.s-foot');
      if (!panel || !body || s.dataset.bfDone) return;
      var was = s.classList.contains('active');
      s.classList.add('active', 'measuring');
      var rvs = s.querySelectorAll('.rv');
      var saved = [];
      var mx = 0;
      rvs.forEach(function (e, i) {
        saved[i] = e.classList.contains('on');
        mx = Math.max(mx, +e.dataset.step || 0);
      });
      rvs.forEach(function (e) {
        var f = +e.dataset.step || 0;
        var u = e.dataset.until !== undefined ? +e.dataset.until : Infinity;
        e.classList.toggle('on', mx >= f && mx < u);
      });
      body.style.transform = '';
      body.style.width = '';
      var avail = body.clientHeight;
      var needed = body.scrollHeight;
      if (avail > 40 && needed > avail + 4) {
        var sc = Math.max(0.68, (avail - 4) / needed);
        body.style.transformOrigin = '0 0';
        body.style.transform = 'scale(' + sc.toFixed(3) + ')';
        body.style.width = (100 / sc).toFixed(2) + '%';
      }
      rvs.forEach(function (e, i) { e.classList.toggle('on', saved[i]); });
      s.classList.remove('measuring');
      if (!was) s.classList.remove('active');
      s.dataset.bfDone = '1';
    });
  }
  if (document.readyState === 'complete') setTimeout(fitBodies, 80);
  else window.addEventListener('load', function () { setTimeout(fitBodies, 80); });
})();
</script>"""

_SHELL_CACHE = None


def _esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def _load_shell():
    global _SHELL_CACHE
    if _SHELL_CACHE is not None:
        return _SHELL_CACHE
    raw = TEMPLATE_DECK.read_text(encoding="utf-8")
    host_marker = '<div class="scaler" id="scaler"><div class="slide-host" id="host">'
    i = raw.index(host_marker) + len(host_marker)
    prefix = raw[:i]
    m_end = re.search(r'</div></div>\s*<div class="overview" id="ov"></div>[\s\S]*$', raw)
    if not m_end:
        raise RuntimeError("Impossible d'extraire le pied du lecteur de diapositives.")
    suffix = m_end.group(0)
    prefix = prefix.replace("</head>", EXTRA_SLIDE_CSS + "\n</head>", 1)
    suffix = suffix.replace("</body>", AUTOFIT_BODY_JS + "\n</body>", 1)
    _SHELL_CACHE = (prefix, suffix)
    return _SHELL_CACHE


def _net_svg(w: int, h: int, seed: int) -> str:
    """Deterministic constellation background SVG for cover and chapter slides."""
    s = seed * 9973 + 17
    pts = []
    for _ in range(26):
        s = (1103515245 * s + 12345) % (2**31)
        x = int((s / 2**31) * w)
        s = (1103515245 * s + 12345) % (2**31)
        y = int((s / 2**31) * (h * 0.56))
        s = (1103515245 * s + 12345) % (2**31)
        r = 4.2 + (s / 2**31) * 8.2
        s = (1103515245 * s + 12345) % (2**31)
        op = 0.18 + (s / 2**31) * 0.25
        pts.append((x, y, r, op))
    lines = []
    for idx, (x1, y1, _, _) in enumerate(pts):
        dists = sorted(
            ((math.hypot(x2 - x1, y2 - y1), x2, y2) for j, (x2, y2, _, _) in enumerate(pts) if j != idx),
            key=lambda t: t[0],
        )
        for d, x2, y2 in dists[:2]:
            if d < 240:
                lines.append(
                    f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="rgba(255,255,255,0.22)" stroke-width="1.5"/>'
                )
    circles = [f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="rgba(255,255,255,{op:.2f})"/>' for x, y, r, op in pts]
    return (
        f'<svg class="net" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
        + "".join(lines)
        + "".join(circles)
        + "</svg>"
    )


def _prog_bar(session_n: int, total_sessions: int, slide_idx: int, total_slides: int) -> str:
    segs = []
    for k in range(1, total_sessions + 1):
        cls = "past" if k < session_n else ("cur" if k == session_n else "")
        segs.append(f'<i class="{cls}"></i>')
    return (
        f'<div class="prog"><span>Séance {session_n}/{total_sessions}</span>'
        f'<span class="seg">{"".join(segs)}</span>'
        f'<span class="pg">{slide_idx} / {total_slides}</span></div>'
    )


def _unmark_initial_rv(fragment: str) -> str:
    """In the slide player, .rv elements start at step 0 and the JS toggles .on dynamically."""
    return re.sub(r'\bclass="rv on\b', 'class="rv', fragment)


def _cover_slide(course_title: str, session_n: int, meta: dict) -> str:
    title = _esc(meta["title"])
    part = _esc(meta.get("part") or "Réalité étendue")
    summary = _esc(meta.get("summary") or "")
    net = _net_svg(760, 720, session_n * 31)
    return f"""<section class="slide cover" data-title="{title}">
      <div class="left">
        {net}
        <div class="chips"><span class="chip w">{part}</span><span class="chip ">Séance {session_n}</span><span class="chip ">Réalité étendue (XR)</span></div>
        <h1>{title}</h1>
        <p class="subt">{summary}</p>
      </div>
      <div class="right">
        <div class="profile">
          <div class="top">
            <div class="av"><span class="mono">IA</span></div>
            <div>
              <div class="nm">Ihababdelbasset ANNAKI <span class="ver"><svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76Z"/><path d="m16 9-5.5 5.5L8 12"/></svg></span></div>
              <div class="rl">Maître de conférences<br>Intelligence artificielle et développement avancé</div>
            </div>
          </div>
          <hr>
          <ul>
            <li><span class="ic"><svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 2v3"/><path d="M16 2v3"/><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18"/></svg></span>Séance {session_n}</li>
            <li><span class="ic"><svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5v16"/><path d="M20.001 19A2 2 0 0022 17V5a2 2 0 00-1.999-2L16 3.002A5 5 0 0012 5a5 5 0 00-4-2H4a2 2 0 00-2 2v12a2 2 0 001.999 2H8a5 5 0 014 2 5 5 0 014-2z"/></svg></span>{_esc(course_title)}</li>
            <li><span class="ic"><svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0z"/><path d="M22 10v6"/><path d="M6 12.5V16a6 3 0 0 0 12 0v-3.5"/></svg></span>Cours en ligne</li>
            <li><span class="ic"><svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/></svg></span>Diapositives interactives, notes incluses</li>
          </ul>
          <div class="rx"><span class="rb">Cours</span><span class="rb">TD</span><span class="rb">Labo XR</span></div>
        </div>
      </div><aside class="notes"><p>Accueil de la séance {session_n} : {title}. Présenter les objectifs et le fil directeur.</p></aside></section>"""


def _chapter_slide(course_title: str, b: dict, chapters: list[str], chap_idx: int, slide_idx: int, total_slides: int, seed: int) -> str:
    title = _esc(b["title"])
    sub = f'<p class="sb">{_esc(b["sub"])}</p>' if b.get("sub") else ""
    pills = "".join(
        f'<span class="{"on" if idx == chap_idx else ""}">{_esc(ch)}</span>'
        for idx, ch in enumerate(chapters)
    )
    net = _net_svg(1280, 720, seed)
    return f"""<section class="slide secs" data-sec="1" data-title="{title}"><div class="bg">{net}
      <div class="wrap">
        <div class="parts">{pills}</div>
        <h2>{title}</h2>{sub}
      </div></div>
      <div class="foot"><span>{_esc(course_title)} — Pr Ihababdelbasset ANNAKI</span><span>{slide_idx} / {total_slides}</span></div></section>"""


def _vote_slide(course_title: str, session_n: int, total_sessions: int, b: dict, slide_idx: int, total_slides: int) -> str:
    title = _esc(b["title"])
    opts_html = "".join(
        f'<div style="display:flex;align-items:center;gap:14px"><span class="chip lg">{_esc(o["id"])}</span>{o["html"]}</div>'
        for o in b["options"]
    )
    notes_html = b.get("notes") or f"<p>Vote interactif. Bonne réponse : {_esc(b['answer'])}.</p>"
    if not notes_html.lstrip().startswith("<"):
        notes_html = f"<p>{_esc(notes_html)}</p>"
    prog = _prog_bar(session_n, total_sessions, slide_idx, total_slides)
    return f"""<section class="slide " data-title="{title}"><div class="panel"><div class="s-head"><div><h2>{title}</h2></div><span class="chip tag v">Vote · → pour la réponse</span></div><div class="s-body "><div class="cols" style="--c:1.15fr 1fr"><div class="stack" style="--g:14px"><div class="co def "><span class="ic"><svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/></svg></span><div class="tt">Question</div><div class="bd">{b["question"]}</div></div><div style="display:flex;flex-direction:column;gap:11px;font-size:19px">{opts_html}</div></div><div class="stack" style="--g:14px"><div class="co plain tight"><span class="ic"><svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 8h.01"/><path d="M11 12h1v4h1"/></svg></span><div class="tt">Réfléchissez puis votez</div><div class="bd"><p>Choisissez une option (<b>A, B, C ou D</b>), puis appuyez sur <b>→</b> pour révéler la correction.</p></div></div><div class="rv" data-step="1"><div class="co key tight"><span class="ic"><svg class="i" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m16 9-5.5 5.5L8 12"/></svg></span><div class="tt">Réponse : {_esc(b["answer"])}</div><div class="bd">{b["explanation"]}</div></div></div></div></div></div><div class="s-foot"><div class="left"><span>{_esc(course_title)}</span><span class="dot"></span><span>Pr Ihababdelbasset ANNAKI</span></div>{prog}</div></div><aside class="notes">{notes_html}</aside></section>"""


def _section_slide(course_title: str, session_n: int, total_sessions: int, b: dict, slide_idx: int, total_slides: int) -> str:
    title = _esc(b["title"])
    tone = b.get("tone") or ""
    tag_text = b.get("tag") or ""
    steps = b.get("steps") or 0
    if steps > 0 and tag_text in ("", "Animé"):
        tag_label = "Animé · → pour avancer"
    elif steps > 0 and tag_text:
        tag_label = f"{tag_text} · →"
    else:
        tag_label = tag_text
    chip = f'<span class="chip tag {_esc(tone)}">{_esc(tag_label)}</span>' if tag_label else ""
    body_html = _unmark_initial_rv(b["html"])
    notes_html = b.get("notes") or ""
    notes_tag = f'<aside class="notes">{notes_html}</aside>' if notes_html else '<aside class="notes"></aside>'
    prog = _prog_bar(session_n, total_sessions, slide_idx, total_slides)
    return (
        f'<section class="slide " data-title="{title}"><div class="panel">'
        f'<div class="s-head"><div><h2>{title}</h2></div>{chip}</div>'
        f'<div class="s-body ">{body_html}</div>'
        f'<div class="s-foot"><div class="left"><span>{_esc(course_title)}</span><span class="dot"></span><span>Pr Ihababdelbasset ANNAKI</span></div>{prog}</div>'
        f'</div>{notes_tag}</section>'
    )


def render_deck(course_title: str, session_n: int, total_sessions: int, doc: dict, out_path: Path) -> int:
    """Write the standalone HTML slide deck and return total slide count."""
    prefix, suffix = _load_shell()
    meta = doc["session"]
    blocks = doc["blocks"]
    chapters = [b["title"] for b in blocks if b["kind"] == "chapter"]
    total_slides = 1 + len(blocks)

    head = re.sub(
        r"<title>[\s\S]*?</title>",
        f"<title>S{session_n:02d} — {_esc(meta['title'])}</title>",
        prefix,
        count=1,
    )
    head = re.sub(
        r'<div class="ttl">[\s\S]*?</div>',
        f'<div class="ttl">Séance {session_n} — {_esc(meta["title"])}</div>',
        head,
        count=1,
    )

    slides_html = [_cover_slide(course_title, session_n, meta)]
    chap_idx = 0
    for idx, b in enumerate(blocks, start=2):
        if b["kind"] == "chapter":
            slides_html.append(
                _chapter_slide(course_title, b, chapters, chap_idx, idx, total_slides, session_n * 100 + idx)
            )
            chap_idx += 1
        elif b["kind"] == "quiz":
            slides_html.append(_vote_slide(course_title, session_n, total_sessions, b, idx, total_slides))
        else:
            slides_html.append(_section_slide(course_title, session_n, total_sessions, b, idx, total_slides))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(head + "\n" + "\n".join(slides_html) + "\n" + suffix, encoding="utf-8")
    return total_slides
