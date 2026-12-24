"""
Slides of the machine-learning chapters of the AI course (7 to 14), in the house presentation format.

- Chapters written for the site (content/authored) get a whole deck, built from their blocks.
- Chapters imported from a deck keep it; the sections added by ia_essentiel.py are inserted as slides.

Called by ia_essentiel.py and import_decks.py. Running it twice changes nothing.
"""

import html
import re

import xr_slides
from xr_slides import ROOT, _chapter_slide, _esc, _load_shell, _section_slide, _vote_slide

COURSE = "intelligence-artificielle"
DECKS = ROOT / "public" / "cours" / COURSE
SLIDE = re.compile(r'<section class="slide[\s\S]*?</section>\n?')
ADDED = re.compile(r'<section class="slide " data-added[\s\S]*?</section>\n?')

# Short labels of the parts, shown on the part-opening slides.
PILLS = {
    "regression-approfondie": ["Régression multiple", "Optimiser", "Sur-apprentissage", "Régulariser", "Diagnostiquer"],
    "classification-regression-logistique": ["Classification", "Apprendre", "Seuil", "Plusieurs classes"],
    "classification-bayes-ensembles": ["Bayes naïf", "Forêts", "Boosting", "Déséquilibre"],
    "non-supervise-representations": ["Hiérarchique", "DBSCAN", "Gaussiennes", "Représentations", "Séries temporelles"],
}

# The source decks number their chapters before the new ones were inserted.
_OLD_N = {"s08-aa-regression": 8, "s09-aa-svm-knn-arbres": 9, "s11-evaluation-modeles": 11, "s10-aa-non-supervise": 10}
_REFS = {
    "s08-aa-regression": [
        ("Chapitres 8 à 9 : <b>supervisé</b>. Chapitre 10 : <b>non supervisé</b>.",
         "Chapitres 7 à 12 : <b>supervisé</b>. Chapitres 13 et 14 : <b>non supervisé</b>."),
        ("détection d’anomalies ; chapitre 10.", "détection d’anomalies ; chapitres 13 et 14."),
        ("vus en classification au chapitre 9", "vus en classification au chapitre 10"),
        ("chapitre 11", "chapitre 12"),
        ("Annoncer le chapitre 9 : on passe", "Annoncer la suite, puis le chapitre 9 : on passe"),
    ],
    "s09-aa-svm-knn-arbres": [("chapitre 11", "chapitre 12"), ("Annoncer le chapitre 10", "Annoncer le chapitre 13")],
    "s11-evaluation-modeles": [("chapitre 8", "chapitre 7"), ("Chapitre 8</th>", "Chapitre 7</th>")],
    "s10-aa-non-supervise": [("Chapitres 8 et 9 : apprentissage", "Chapitres 7 à 12 : apprentissage"),
                             ("(chapitre 9)", "(chapitre 10)"),
                             ("Annoncer le chapitre 11 : on revient à l’apprentissage supervisé et à une question cruciale : comment savoir "
                              "si un modèle est bon ? Métriques, validation croisée et surapprentissage.",
                              "Annoncer le chapitre 14 : clustering avancé et représentations.")],
}

# Sections too dense for one slide: (text where the second slide starts, its title).
SPLIT = {
    "AdaBoost, tour par tour": ('<div class="cols"', "AdaBoost : les formules"),
    "La table de DTW": ('<div class="code', "La table de DTW en Python"),
}

def renumber(slug: str, s: str) -> str:
    """Chapter numbers of the site, in a deck or in the text of a reading page."""
    for a, b in _REFS.get(slug, []):
        s = s.replace(a, b)
    return s


CSS = """<style id="added-slides">
[data-fit] .s-body { overflow: hidden; }
[data-fit] .s-body svg.fig { max-width: 100%; max-height: var(--fig, 330px); overflow: visible; width: 100%; height: auto; margin: 0 auto; }
[data-fit] .s-body .cols svg.fig { max-height: calc(var(--fig, 330px) + 40px); }
[data-fit] .s-body .cols > *, [data-fit] .s-body .stack > * { min-width: 0; }
[data-hand] .co { padding: 12px 20px; }
[data-hand] .tbl :is(td, th) { padding-top: 8px; padding-bottom: 8px; }
@media print { [data-fit] .rv[data-until] { display: none !important; } }
</style>"""

# Slides written for the reading page can be taller than a slide: shrink what overflows, before any printing.
FIT = """<script id="added-slides-fit">
(function () {
  function fit() {
    document.querySelectorAll('.slide[data-fit]').forEach(function (s) {
      var body = s.querySelector('.s-body');
      if (!body || body.dataset.scale) return;
      var was = s.classList.contains('active');
      s.classList.add('active');
      var hidden = Array.prototype.filter.call(s.querySelectorAll('.rv'), function (e) { return e.dataset.until !== undefined; });
      var shown = Array.prototype.filter.call(s.querySelectorAll('.rv'), function (e) { return e.dataset.until === undefined && !e.classList.contains('on'); });
      hidden.forEach(function (e) { e.style.display = 'none'; });
      shown.forEach(function (e) { e.classList.add('on'); });
      var k = 1, avail = body.clientHeight;
      var inner = document.createElement('div');
      while (body.firstChild) inner.appendChild(body.firstChild);
      inner.style.cssText = 'display:flex;flex-direction:column;gap:20px;flex:none;transform-origin:0 0';
      body.appendChild(inner);
      avail -= 30;
      // Code, formulas and tables wider than their box: smaller text rather than a cut line.
      body.querySelectorAll('.code pre, .eq, .tw').forEach(function (e) {
        for (var z = 1; z > 0.6 && e.scrollWidth > e.clientWidth + 1;) { z -= 0.04; (e.matches('.tw') ? e.firstElementChild : e).style.zoom = z; }
      });
      for (var h = 330; h > 250 && inner.offsetHeight > avail; h -= 20) body.style.setProperty('--fig', h - 20 + 'px');
      for (var i = 0; i < 30 && inner.offsetHeight * k > avail; i++) { k -= 0.02; inner.style.width = (100 / k) + '%'; }
      if (k < 1) inner.style.transform = 'scale(' + k + ')';
      body.dataset.scale = k.toFixed(2);
      hidden.forEach(function (e) { e.style.display = ''; });
      shown.forEach(function (e) { e.classList.remove('on'); });
      if (!was) s.classList.remove('active');
    });
  }
  window.addEventListener('load', fit);
})();
</script>"""


def _open_reveals(body: str) -> str:
    """« Voir la réponse » toggles of the page become the last step of the slide."""
    last = max((int(n) for n in re.findall(r'data-step="(\d+)"', body)), default=0)

    def one(m):
        nonlocal last
        last += 1
        return f'<div class="rv" data-step="{last}">{m.group(1)}</div>'
    return re.sub(r'<details class="lx-reveal"><summary>[^<]*</summary><div class="lx-reveal-bd">([\s\S]*?)</div></details>', one, body)


def _side_by_side(body: str) -> str:
    """Hand calculations: the answer and the sentence to keep sit beside the steps, so the text stays large."""
    m = re.search(r'<div class="corr">([\s\S]*)<div[^>]*>(<div class="ans">[\s\S]*?</div>)</div></div>(<div class="co key[\s\S]*)$', body)
    if not m:
        return body
    steps, answer, keep = m.groups()
    return (body[:m.start()] + '<div class="cols" style="--c:1.5fr 1fr;--g:24px;--a:start">'
            f'<div class="corr">{steps}</div><div class="stack" style="--g:14px"><div class="corr">{answer}</div>{keep}</div></div>')


def _parts(b: dict) -> list:
    """The section, cut in two when it is listed in SPLIT."""
    if b["title"] not in SPLIT:
        return [b]
    mark, second = SPLIT[b["title"]]
    i = b["html"].index(mark)
    first, rest = b["html"][:i], b["html"][i:]
    # Close in the first slide the boxes it leaves open, and drop their closing tags from the second.
    depth = len(re.findall(r"<div\b", first)) - first.count("</div>")
    assert rest.endswith("</div>" * depth)
    rest = rest[:len(rest) - len("</div>") * depth]
    steps = sorted({int(k) for k in re.findall(r'data-step="(\d+)"', rest)})
    for new, old in enumerate(steps, 1):
        rest = rest.replace(f'data-step="{old}"', f'data-step="{new}"')
    return [{**b, "html": first + "</div>" * depth}, {**b, "title": second, "html": rest, "notes": ""}]


def _typography(s: str) -> str:
    """No line starts with « : », « ; », « ? » or « % »: unbreakable spaces, outside tags and code."""
    out, code = [], 0
    for part in re.split(r"(<[^>]+>)", s):
        if part.startswith("<"):
            code += part.startswith("<pre") - part.startswith("</pre")
        elif not code:
            part = re.sub(r" (?=[:;?!%»](?:\s|$|[.,)]))", "\u00a0", part).replace("« ", "«\u00a0")
        out.append(part)
    return "".join(out)


def _slide(title, n, total, b, added=False):
    hand = b["id"].startswith("e-")
    if b["kind"] == "quiz":
        out = _vote_slide(title, n, total, b, 0, 0)
    else:
        body = _open_reveals(b["html"])
        if hand:
            body = _side_by_side(body)
        steps = max((int(k) for k in re.findall(r'data-step="(\d+)"', body)), default=0)
        out = _section_slide(title, n, total, {**b, "html": body, "steps": steps}, 0, 0)
    out = out.replace("Séance ", "Chapitre ")
    if len(b["title"]) > 52:
        out = out.replace("<h2>", '<h2 class="long">', 1)
    return _typography(out).replace('<section class="slide "', f'<section class="slide "{" data-added" if added else ""} data-fit{" data-hand" if hand else ""}', 1)


def _number(deck: str) -> str:
    """Write « 12 / 57 » on every slide, and count them."""
    total = len(SLIDE.findall(deck))
    i = 0

    def one(m):
        nonlocal i
        i += 1
        s = re.sub(r'(<span class="pg">)\d+ / \d+', rf"\g<1>{i} / {total}", m.group(0))
        return re.sub(r'(<div class="foot">[\s\S]*?<span>)\d+ / \d+(</span>)', rf"\g<1>{i} / {total}\2", s)
    return SLIDE.sub(one, deck)


def _with_fit(deck: str) -> str:
    deck = re.sub(r'<style id="added-slides">[\s\S]*?</style>\n?', "", deck)
    deck = re.sub(r'<script id="added-slides-fit">[\s\S]*?</script>\n?', "", deck)
    deck = deck.replace("</head>", CSS + "\n</head>", 1)
    i = deck.rindex("</body>")
    return deck[:i] + FIT + "\n" + deck[i:]


def _write(slug: str, deck: str) -> int:
    f = DECKS / f"{slug}.html"
    if not f.exists() or f.read_text(encoding="utf-8") != deck:
        f.write_text(deck, encoding="utf-8", newline="\n")
    return len(SLIDE.findall(deck))


def build(course: dict, s: dict, blocks: list) -> int:
    """A whole deck for a chapter that has none. Returns its number of slides."""
    n, total, slug = s["n"], len(course["sessions"]), s["slug"]
    shell = xr_slides.TEMPLATE_DECK.read_text(encoding="utf-8")
    start = shell.index('<section class="slide cover"')
    cover = shell[start:shell.index("</section>", start) + len("</section>")]
    end = re.search(r'</div></div>\s*<div class="overview" id="ov"></div>[\s\S]*$', shell)
    head, tail = shell[:start], shell[end.start():]

    name = f"Chapitre {n} — {_esc(s['title'])}"
    head = re.sub(r"<title>[\s\S]*?</title>", f"<title>{name}</title>", head, count=1)
    head = re.sub(r'(property="og:title" content=")[^"]*', rf"\g<1>{name}", head, count=1)
    head = re.sub(r'<div class="ttl">[\s\S]*?</div>', f'<div class="ttl">{name}</div>', head, count=1)

    cover = re.sub(r'data-title="[^"]*"', f'data-title="{_esc(s["title"])}"', cover, count=1)
    cover = re.sub(r'<div class="chips">[\s\S]*?</div>',
                   f'<div class="chips"><span class="chip w">{_esc(s["part"])}</span><span class="chip ">Chapitre {n}</span>'
                   '<span class="chip ">Apprentissage automatique</span></div>', cover, count=1)
    size = ' style="font-size:54px"' if len(s["title"]) > 45 else ""
    cover = re.sub(r"<h1>[\s\S]*?</h1>", f'<h1{size}>{_esc(s["title"])}</h1>', cover, count=1)
    cover = re.sub(r'<p class="subt">[\s\S]*?</p>', f'<p class="subt">{_esc(s["summary"])}</p>', cover, count=1)
    cover = cover.replace("</span>Chapitre 3</li>", f"</span>Chapitre {n}</li>").replace("Diapositives interactives, notes incluses", "Diapositives interactives")
    cover = re.sub(r'<aside class="notes">[\s\S]*?</aside>', '<aside class="notes"></aside>', cover)

    cover = _typography(cover)

    pills = PILLS[slug]
    out, k = [cover], 0
    for i, b in enumerate(blocks, start=2):
        if b["kind"] == "chapter":
            out.append(_typography(_chapter_slide(course["title"], b, pills, k, 0, 0, n * 100 + i)))
            k += 1
        else:
            out += [_slide(course["title"], n, total, x) for x in _parts(b)]
    if k != len(pills):
        raise SystemExit(f"{slug}: {k} parties, {len(pills)} libellés courts")
    return _write(slug, _with_fit(_number(head + "\n".join(out) + "\n" + tail)))


def insert(course: dict, s: dict, blocks: list) -> int:
    """Put the sections added to the reading page into the chapter's own deck, at the same places."""
    n, total, slug = s["n"], len(course["sessions"]), s["slug"]
    deck = ADDED.sub("", (DECKS / f"{slug}.html").read_text(encoding="utf-8"))
    deck = renumber(slug, deck)
    old = _OLD_N[slug]
    if f"Chapitre {old}/14" in deck:
        deck = deck.replace(f"Chapitre {old}/14", f"Chapitre {n}/14").replace(f">Chapitre {old}<", f">Chapitre {n}<")
        deck = deck.replace(f"</span>Chapitre {old}</li>", f"</span>Chapitre {n}</li>")
        deck = deck.replace(f'<div class="ttl">Chapitre {old} ', f'<div class="ttl">Chapitre {n} ')
        deck = re.sub(r"S\d\d — ", f"Chapitre {n} — ", deck)
        bar = "".join(f'<i class="{"past" if k < n else "cur" if k == n else ""}"></i>' for k in range(1, total + 1))
        deck = re.sub(r'(<div class="prog"><span>[^<]*</span><span class="seg">)[\s\S]*?(</span><span class="pg">)', rf"\g<1>{bar}\2", deck)

    def titles(d):
        return [(m.start(), html.unescape(re.search(r'data-title="([^"]*)"', m.group(0)).group(1))) for m in SLIDE.finditer(d)]
    for i, b in enumerate(blocks):
        if not b["id"].startswith("e-"):
            continue
        new = _slide(course["title"], n, total, b, added=True) + "\n"
        after = next((x for x in blocks[i + 1:] if not x["id"].startswith("e-")), None)
        if after is None:
            at = re.search(r'</div></div>\s*<div class="overview" id="ov">', deck).start()
        else:
            at = next((p for p, t in titles(deck) if t == after["title"]), None)
            if at is None:
                raise SystemExit(f"{slug}: diapositive introuvable : {after['title']}")
        deck = deck[:at] + new + deck[at:]
    return _write(slug, _with_fit(_number(deck)))


def slides(course: dict, s: dict, blocks: list) -> int:
    return (build if s["slug"] in PILLS else insert)(course, s, blocks)
