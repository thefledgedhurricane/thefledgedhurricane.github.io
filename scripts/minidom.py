"""
A small HTML tree built on the standard library, enough to read the generated slide decks.

The decks are machine-written and well formed, so the tree builder only has to handle void
elements, self-closing SVG tags and the odd unmatched end tag.
"""

import html
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
RAW = {"script", "style"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent", "text")

    def __init__(self, tag=None, attrs=None, text=None):
        self.tag = tag
        self.attrs = dict(attrs or {})
        self.children = []
        self.parent = None
        self.text = text  # set for text nodes only

    # --- reading -----------------------------------------------------------
    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def has(self, cls):
        return cls in self.classes

    def elements(self):
        return [c for c in self.children if c.tag]

    def iter(self):
        for c in self.children:
            if c.tag:
                yield c
                yield from c.iter()

    def find_all(self, pred):
        return [n for n in self.iter() if pred(n)]

    def find(self, pred):
        return next((n for n in self.iter() if pred(n)), None)

    def get_text(self):
        if self.text is not None:
            return self.text
        return "".join(c.get_text() for c in self.children)

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent

    # --- changing ----------------------------------------------------------
    def remove(self):
        if self.parent is not None:
            self.parent.children.remove(self)
            self.parent = None

    def replace_with(self, *nodes):
        p = self.parent
        i = p.children.index(self)
        p.children[i:i + 1] = list(nodes)
        for n in nodes:
            n.parent = p
        self.parent = None

    def append(self, node):
        node.parent = self
        self.children.append(node)
        return node

    def unwrap(self):
        """Replace this element by its children."""
        self.replace_with(*self.children)

    # --- writing -----------------------------------------------------------
    def inner_html(self):
        return "".join(serialize(c) for c in self.children)

    def outer_html(self):
        return serialize(self)


def serialize(n, raw=False):
    if n.text is not None:
        return n.text if raw else html.escape(n.text, quote=False)
    attrs = "".join(
        f' {k}' if v is None else f' {k}="{html.escape(v, quote=True)}"' for k, v in n.attrs.items()
    )
    if n.tag in VOID:
        return f"<{n.tag}{attrs}>"
    inner_raw = n.tag in RAW
    inner = "".join(serialize(c, inner_raw) for c in n.children)
    if not inner and n.tag not in ("div", "span", "td", "th", "p", "i", "b", "textarea", "a", "li"):
        # SVG shapes and other empty foreign elements.
        return f"<{n.tag}{attrs}/>"
    return f"<{n.tag}{attrs}>{inner}</{n.tag}>"


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = self.stack[-1].append(Node(tag, attrs))
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].append(Node(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].append(Node(text=data))


def parse(source: str) -> Node:
    b = _Builder()
    b.feed(source)
    b.close()
    return b.root


def element(tag, attrs=None, children=()):
    n = Node(tag, attrs)
    for c in children:
        n.append(c)
    return n


def text_node(s):
    return Node(text=s)
