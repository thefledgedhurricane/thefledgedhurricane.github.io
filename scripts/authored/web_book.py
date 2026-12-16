"""
Sessions 1 to 6 of « Développement web : les bases », written from chapters 1 to 5 of the
course book (HTML sources in 4_Livre/_src/chapitres of the SUP231 folder).

Each chapter becomes a reading session in the kit's vocabulary: course sections, the chapter's
summary, its exercises with folded corrections, the mini-project step by step, and its
multiple-choice questions as in-page votes. Chapter 3 (CSS) is split over two sessions.
References to later chapters are rewritten to the course's sessions, or dropped.

    python scripts/authored/web_book.py "E:/Projects/Teaching/Courses 2026-2027"
"""

import html
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path

from kit import ROOT, Session, code, co, cols, esc, lead, ul

COURSE = "developpement-web-101"
BOOK = "SUP231 - Framework Web/4_Livre/_src"
FIG_URL = f"/cours/{COURSE}/figures"

SESSIONS = [
    {"slug": "s01-comment-fonctionne-le-web", "ch": "ch01", "part": "Les fondations",
     "title": "Comment fonctionne le web",
     "summary": "URL, DNS et HTTP, client et serveur, JSON, outils du navigateur, Git",
     # No server in a first web course: the Node section, its exercises, project and question go.
     "h2_skip": {5}, "exo_skip": {"1.4", "1.6"}, "qcm_skip": {7}, "tp": False},
    {"slug": "s02-html-structurer-le-contenu", "ch": "ch02", "part": "Les fondations",
     "title": "HTML : structurer le contenu",
     "summary": "Balises et attributs, texte et liens, HTML sémantique, tableaux, formulaires, accessibilité",
     "step_skip": {"1", "2"}},
    {"slug": "s03-css-regles-cascade-boites", "ch": "ch03", "part": "La mise en forme",
     "title": "CSS (1) : règles, cascade et boîtes",
     "summary": "Règles et sélecteurs, cascade et spécificité, héritage, modèle de boîte, unités, couleurs, variables",
     "h2": range(0, 5), "exo": {"3.1", "3.2", "3.5"}, "memo": {0, 1}, "qcm": {1, 2, 3, 4, 8}, "tp": False,
     "pitch": "Le CSS décide de l’apparence : couleurs, typographie, espacements. Cette séance pose ses règles "
              "de fond : comment on vise un élément, qui l’emporte quand deux règles se contredisent, et comment "
              "le navigateur calcule la taille de chaque boîte."},
    {"slug": "s04-css-mise-en-page-responsive", "ch": "ch03", "part": "La mise en forme",
     "title": "CSS (2) : mise en page et responsive",
     "summary": "Flexbox, Grid, responsive design et mobile first, positionnement, transitions",
     "h2": range(5, 9), "exo": {"3.3", "3.4", "3.6"}, "memo": {2, 3}, "qcm": {5, 6, 7}, "tp": True, "step_skip": {"3"},
     "pitch": "Disposer les boîtes : en ligne avec Flexbox, en grille avec Grid, puis adapter la page à toutes "
              "les tailles d’écran. La séance se termine par la vitrine responsive de Souqly."},
    {"slug": "s05-javascript-le-langage", "ch": "ch04", "part": "JavaScript",
     "title": "JavaScript : le langage",
     "summary": "Variables et types, comparaisons, fonctions, tableaux, objets, classes, modules, erreurs"},
    {"slug": "s06-javascript-dans-le-navigateur", "ch": "ch05", "part": "JavaScript",
     "title": "JavaScript dans le navigateur",
     "summary": "DOM, événements, formulaires, asynchrone et fetch, stockage local, XSS, organiser le code",
     "step_skip": {"4"}},
]

# Book chapter → session of this course (chapter 12 is React: the course's last session).
CH_TO_SESSION = {1: 1, 2: 2, 3: 3, 4: 5, 5: 6, 12: 8}

BOX = {"def": ("def", "Définition"), "intu": ("tip", "Intuition"), "retenir": ("key", "À retenir"),
       "piege": ("warn", "Piège"), "ex": ("ex", "Exemple"), "fil": ("plain", "Fil rouge · Souqly")}
VOID = {"img", "br", "input", "meta", "link", "hr", "source", "col", "wbr", "cb", "ot"}


# --- a small tree ---------------------------------------------------------------------------
class Node:
    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.children = tag, dict(attrs), []

    def text(self):
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.root = Node("root", {})
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs)
        self.stack[-1].children.append(n)
        if tag not in VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, d):
        self.stack[-1].children.append(d)

    def handle_entityref(self, name):
        self.stack[-1].children.append(f"&{name};")

    def handle_charref(self, name):
        self.stack[-1].children.append(f"&#{name};")


def parse(s):
    t = Tree()
    t.feed(s)
    return t.root


# --- rendering ------------------------------------------------------------------------------
class Book:
    def __init__(self, src):
        self.codes, self.outs = [], []
        self.meta = {}
        m = re.search(r"<!--meta\s*(\{[\s\S]*?\})\s*-->", src)
        if m:
            import json
            self.meta = json.loads(m.group(1))
        src = re.sub(r"<!--[\s\S]*?-->", "", src)
        src = re.sub(r"<code-block([^>]*)>\n?([\s\S]*?)</code-block>", self._keep_code, src)
        src = re.sub(r"<out>\n?([\s\S]*?)</out>", self._keep_out, src)
        self.root = parse(src)

    def _keep_code(self, m):
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        self.codes.append((attrs.get("lang", "text"), attrs.get("file", ""), m.group(2).rstrip()))
        return f'<cb i="{len(self.codes) - 1}">'

    def _keep_out(self, m):
        self.outs.append(m.group(1).rstrip())
        return f'<ot i="{len(self.outs) - 1}">'


def attrs_html(a):
    return "".join(f' {k}' if v is None else f' {k}="{html.escape(v, quote=True)}"' for k, v in a.items())


def flow(book, children):
    """Render a list of nodes; a code block followed by an output block becomes one block."""
    out, i = [], 0
    kids = [c for c in children if not (isinstance(c, str) and not c.strip())]
    while i < len(kids):
        c = kids[i]
        if isinstance(c, Node) and c.tag == "cb":
            lang, name, src = book.codes[int(c.attrs["i"])]
            res = None
            if i + 1 < len(kids) and isinstance(kids[i + 1], Node) and kids[i + 1].tag == "ot":
                res = book.outs[int(kids[i + 1].attrs["i"])]
                i += 1
            out.append(code(rewrite_refs(src), name, res, lang=lang))
        else:
            out.append(node(book, c))
        i += 1
    return "".join(out)


def node(book, n):
    if isinstance(n, str):
        return n
    t, a = n.tag, n.attrs
    if t == "ot":
        return f'<div class="code sm"><div class="out">{esc(book.outs[int(a["i"])])}</div></div>'
    if t == "cb":
        return flow(book, [n])
    if t == "box":
        kind, title = BOX.get(a.get("type"), ("plain", ""))
        return co(kind, a.get("title") or title, flow(book, n.children))
    if t == "table":
        return f'<div class="tw"><table class="tbl">{flow(book, n.children)}</table></div>'
    if t == "div" and a.get("class") in ("grid2", "grid3"):
        k = [c for c in n.children if isinstance(c, Node)]
        return cols(*[node(book, c) for c in k], c=" ".join(["1fr"] * (2 if a["class"] == "grid2" else 3)))
    if t == "div" and a.get("class") == "card":
        k = [c for c in n.children if not (isinstance(c, str) and not c.strip())]
        head = k[0].text() if k and isinstance(k[0], Node) and k[0].tag == "h4" else ""
        body = flow(book, k[1:] if head else k)
        return f'<div class="co plain"><span class="ic"></span><div class="tt">{head}</div><div class="bd">{body}</div></div>'
    if t == "img":
        src = a.get("src", "")
        if src.startswith("figures/"):
            a = {**a, "src": f"{FIG_URL}/{src.split('/', 1)[1]}", "loading": "lazy"}
        return f"<img{attrs_html(a)}>"
    if t == "svg":
        s = f"<svg{attrs_html(a)}>{flow(book, n.children)}</svg>"
        for green, navy in (("#0A9F55", "#1F4E8C"), ("#E3F6EC", "#E9EEF5"), ("#077A41", "#0B1E3B")):
            s = re.sub(green, navy, s, flags=re.I)
        return s.replace(' width="520"', ' width="100%" style="max-width:520px"')
    if t in VOID:
        return f"<{t}{attrs_html(a)}>"
    return f"<{t}{attrs_html(a)}>{flow(book, n.children)}</{t}>"


# --- references to other chapters -----------------------------------------------------------
def rewrite_refs(s):
    def paren(m):
        n = CH_TO_SESSION.get(int(m.group(1)))
        return f" (séance {n})" if n else ""

    s = re.sub(r"\s*\((?:voir |au )?chapitres? (\d+)(?: et \d+)?\)", paren, s)

    def prep(m):
        word, n = m.group(1), CH_TO_SESSION.get(int(m.group(2)))
        low = word.lower()
        cap = word[0].isupper()
        if n:
            r = {"au": "à la", "du": "de la", "le": "la", "jusqu'au": "jusqu'à la", "ce": "cette"}[low] + f" séance {n}"
        else:
            r = {"au": "plus tard", "du": "d’un cours plus avancé", "le": "un cours plus avancé",
                 "jusqu'au": "jusqu’à un cours plus avancé", "ce": "ce cours"}[low]
        return r[0].upper() + r[1:] if cap else r

    s = re.sub(r"\b(jusqu'au|[Aa]u|[Dd]u|[Ll]e|[Cc]e) chapitre (\d+)", prep, s)
    # The book itself: online, the course goes as far as React; Node, SQL and the API come later.
    s = s.replace("c'est le langage de tout ce livre", "c'est le langage de tout le web")
    s = s.replace("Dans ce livre : ", "Par exemple : ").replace("À la fin du livre, ", "À terme, ")
    s = s.replace("ce livre", "ce cours")
    s = s.replace("ce chapitre", "cette séance").replace("Ce chapitre", "Cette séance")
    s = s.replace("chapitre suivant", "séance suivante").replace("chapitre précédent", "séance précédente")
    s = re.sub(r"\bchapitre (\d+)", lambda m: f"séance {CH_TO_SESSION[int(m.group(1))]}"
               if int(m.group(1)) in CH_TO_SESSION else "un cours plus avancé", s)
    return no_server(s)


def no_server(s):
    """No Node server in this course: pages open with VS Code's Live Server extension."""
    s = re.sub(r"et les servir avec le serveur de la séance 1, étendu pour envoyer les fichiers du dossier "
               r"<code>public/</code>\.",
               "et les ouvrir dans le navigateur avec l’extension <b>Live Server</b> de VS Code (clic droit sur "
               "le fichier, « Open with Live Server »).", s)
    s = re.sub(r"avec <code>node serveur\.js</code>(?: \(qui importe maintenant <code>statique\.js</code>\))?, "
               r"la (\w+) (?:à (?:l'adresse )?)?(?:<code>public/[^<]*</code> à l'adresse )?<code>http://localhost:3000/([^<]*)</code>",
               lambda m: f"avec Live Server, la {m.group(1)} <code>public/{m.group(2) or 'index.html'}</code> "
                         f"dans le navigateur", s)
    s = re.sub(r"avec <code>node serveur\.js</code> \(qui importe maintenant <code>statique\.js</code>\), la page "
               r"<code>public/index\.html</code> à l'adresse <code>http://localhost:3000/</code>",
               "avec Live Server, la page <code>public/index.html</code> dans le navigateur", s)
    s = s.replace("Le navigateur ne peut charger que ce que sert le serveur, c'est-à-dire le dossier <code>public/</code>.",
                  "La page ne charge que les fichiers du dossier <code>public/</code>, celui qu’ouvre Live Server.")
    # Recap card of chapter 1: the server line goes with the server section.
    s = re.sub(r"<li>serveur : <code>http\.createServer\(app\)\.listen\(3000\)</code></li>", "", s)
    return s


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


# --- one session ----------------------------------------------------------------------------
def build(spec, chapters):
    book = chapters[spec["ch"]]
    s = Session(COURSE, spec["slug"], spec["title"], spec["summary"], spec["part"])
    meta = book.meta
    top = [c for c in book.root.children if not (isinstance(c, str) and not c.strip())]

    # Split the chapter at its bands: course, summary, exercises, corrections, project, QCM.
    zones, cur = {"cours": []}, "cours"
    for c in top:
        if isinstance(c, Node) and c.tag == "band":
            cur = c.attrs.get("type")
            zones[cur] = []
            continue
        zones.setdefault(cur, []).append(c)

    # Opening: what the session is about.
    pitch = spec.get("pitch") or meta.get("pitch", "")
    goals = meta.get("objectifs", [])
    if "h2" in spec:
        keep = [g for g in goals if not re.search(r"(?i)flex|grid|responsive|position", g)] if spec["h2"].start == 0 \
            else [g for g in goals if re.search(r"(?i)flex|grid|responsive|position", g)]
        goals = keep or goals
    s.section("Ce que vous allez apprendre", lead(rewrite_refs(pitch)) + co("key", "Objectifs", ul(goals)),
              tag="Objectifs")

    # Course: one section per book section (h2); its sub-headings (h3) stay inside it.
    h2_index, sec_title, buf = -1, None, []

    def in_range(i):
        return ("h2" not in spec or i in spec["h2"]) and i not in spec.get("h2_skip", ())

    def flush():
        if sec_title is not None and buf and in_range(h2_index):
            s.section(sec_title, rewrite_refs(flow(book, buf)), tag="Cours")

    n_sections = sum(1 for k, c in enumerate([c for c in zones["cours"] if isinstance(c, Node) and c.tag == "h2"])
                     if in_range(k))
    s.chapter("Le cours", f"{n_sections} parties, avec exemples de code et résultats")
    for c in zones["cours"]:
        if isinstance(c, Node) and c.tag == "h2":
            flush()
            h2_index += 1
            sec_title, buf = plain(c.text()), []
            continue
        buf.append(c)
    flush()

    # Summary cards.
    cards = [n for n in walk(zones.get("memo", [])) if n.tag == "div" and n.attrs.get("class") == "mc"]
    if "memo" in spec:
        cards = [c for i, c in enumerate(cards) if i in spec["memo"]]
    if cards:
        s.chapter("Synthèse", "L’essentiel de la séance")
        boxes = []
        for c in cards:
            kids = [k for k in c.children if isinstance(k, Node)]
            head = plain(kids[0].text()) if kids and kids[0].tag == "h4" else ""
            boxes.append(co("key", head, flow(book, kids[1:] if head else kids)))
        s.section("L’essentiel", rewrite_refs(cols(*boxes)), tag="Synthèse")

    # Exercises and their corrections.
    exos = [n for n in zones.get("td", []) if isinstance(n, Node) and n.tag == "exo"]
    corrs = {n.attrs["n"]: n for n in zones.get("cor", []) if isinstance(n, Node) and n.tag == "corr"}
    if "exo" in spec:
        exos = [e for e in exos if e.attrs["n"] in spec["exo"]]
    exos = [e for e in exos if e.attrs["n"] not in spec.get("exo_skip", ())]
    if exos:
        s.chapter("Entraînement", "Exercices corrigés")
        for k, e in enumerate(exos, 1):
            sol = corrs.get(e.attrs["n"])
            s.exercise(k, e.attrs.get("title", ""), rewrite_refs(flow(book, e.children)),
                       rewrite_refs(flow(book, sol.children)) if sol else "<p>—</p>")

    # Mini-project.
    if spec.get("tp", True) and zones.get("tp"):
        band = next(c for c in top if isinstance(c, Node) and c.tag == "band" and c.attrs.get("type") == "tp")
        s.chapter("Mini-projet", band.attrs.get("t", ""))
        intro = [c for c in zones["tp"] if not (isinstance(c, Node) and c.tag == "step")]
        steps = [c for c in zones["tp"] if isinstance(c, Node) and c.tag == "step"
                 and c.attrs.get("n") not in spec.get("step_skip", ())]
        if intro:
            s.section(band.attrs.get("t", "Le projet"), rewrite_refs(flow(book, [c for c in intro if
                      not (isinstance(c, Node) and c.tag == "div" and "figure" in [k.tag for k in c.children if isinstance(k, Node)])])),
                      tag="Projet")
        for k_step, st in enumerate(steps, 1):
            body = []
            for k in st.children:
                if isinstance(k, Node) and k.tag == "see":
                    body.append(co("ex", "Vous devez voir", flow(book, k.children)))
                else:
                    body.append(flow(book, [k]))
            s.section(f"Étape {k_step} · {st.attrs.get('t', '')}", rewrite_refs("".join(body)), tag="Projet")
        figs = [n for n in walk(intro) if n.tag == "figure"]
        if figs:
            s.section("Le résultat attendu", cols(*[node(book, f) for f in figs], c="1fr 1fr"), tag="Projet")

    # The chapter's QCM, as votes.
    qcm = next((n for n in walk(zones.get("qcm", [])) if n.tag == "div" and n.attrs.get("class") == "qcm"), None)
    sol = next((n for n in walk(zones.get("qcm", [])) if n.tag == "div" and n.attrs.get("class") == "sol"), None)
    if qcm is not None:
        answers = parse_answers(flow(book, sol.children) if sol else "")
        items = [n for n in walk([qcm]) if n.tag == "li"]
        votes = []
        for k, li in enumerate(items, 1):
            if ("qcm" in spec and k not in spec["qcm"]) or k in spec.get("qcm_skip", ()):
                continue
            ch = next(n for n in li.children if isinstance(n, Node) and n.attrs.get("class") == "ch")
            q = flow(book, [c for c in li.children if c is not ch]).strip()
            opts = [re.sub(r"^[A-F]\.\s*", "", flow(book, o.children).strip()) for o in ch.children if isinstance(o, Node)]
            letter, why = answers.get(k, ("A", ""))
            good = opts["ABCDEF".index(letter)]
            votes.append((q, opts, letter, why or f"La bonne réponse est {letter} : {good}."))
        if votes:
            s.chapter("Testez-vous", "Questions de la séance")
            for k, (q, opts, letter, why) in enumerate(votes, 1):
                s.vote(f"Question {k}", rewrite_refs(q), [rewrite_refs(o) for o in opts], letter, rewrite_refs(why))
    return s


def walk(nodes):
    for n in nodes:
        if isinstance(n, Node):
            yield n
            yield from walk(n.children)


def parse_answers(sol_html):
    """« Réponses. 1-B : explication. · 2-C. · … » → {1: ("B", "explication.")}."""
    text = re.sub(r"^\s*<b>Réponses\.</b>\s*", "", sol_html)
    out = {}
    for part in re.split(r"\s*·\s*(?=\d+-[A-F])", text):
        m = re.match(r"\s*(\d+)-([A-F])\s*[.:]?\s*([\s\S]*)", part)
        if m:
            why = m.group(3).strip()
            out[int(m.group(1))] = (m.group(2), (why[0].upper() + why[1:]) if why else "")
    return out


def main(src_root):
    src = Path(src_root) / BOOK
    chapters = {}
    for f in sorted((src / "chapitres").glob("ch0[1-5]_*.html")):
        chapters[f.name[:4]] = Book(f.read_text(encoding="utf-8"))
    out_dir = ROOT / "content" / "authored" / COURSE
    if out_dir.exists():
        for old in out_dir.glob("*.json"):
            old.unlink()
    for spec in SESSIONS:
        build(spec, chapters).write()
    figs = ROOT / "public" / "cours" / COURSE / "figures"
    figs.mkdir(parents=True, exist_ok=True)
    for name in ("vitrine-375.png", "vitrine-820.png", "vitrine-1280.png"):
        shutil.copyfile(src / "figures" / name, figs / name)
    # Nothing may point to a chapter of the book any more.
    for f in sorted(out_dir.glob("*.json")):
        left = re.findall(r".{40}chapitre.{40}", f.read_text(encoding="utf-8"))
        if left:
            print(f"  ! {f.name}: {left[:3]}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "E:/Projects/Teaching/Courses 2026-2027")
