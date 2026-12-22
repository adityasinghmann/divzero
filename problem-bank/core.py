"""Building blocks for the problem bank: how a problem is declared, rendered and checked.

A problem's input is declared once as a spec such as "nums:A target:i". The spec both formats the
test input and writes the INPUT section of the statement, so the two cannot disagree.

Kinds: i integer | s string (no spaces) | l line of text | A integer array | W list of words
       G integer grid | C character grid | E rows of integers (edges, queries, ...)
       O operations, one per line | T binary tree in level order | L linked list, head to tail
"""
import random
import re
from collections import deque

PROBLEMS = []
_topic = _pattern = None


def topic(name):
    global _topic
    _topic = name


def pattern(name):
    global _pattern
    _pattern = name


class Rep(list):
    """A long array made of a repeated block; stored in SQL as repeat(), not as megabytes of text."""

    def __init__(self, prefix, block, times, suffix=()):
        super().__init__(list(prefix) + list(block) * times + list(suffix))
        self.parts = (list(prefix), list(block), times, list(suffix))


class RepS(str):
    """The same for a string."""

    def __new__(cls, prefix, block, times, suffix=""):
        self = super().__new__(cls, prefix + block * times + suffix)
        self.parts = (prefix, block, times, suffix)
        return self


KIND_TEXT = {
    "i": "- {n}: an integer, on its own line",
    "s": "- {n}: a string without spaces, on its own line",
    "l": "- {n}: one full line of text (it may contain spaces)",
    "A": "- {n}: its length on one line, then its values on the next line, separated by spaces",
    "L": "- {n}: the number of nodes on one line, then the node values from head to tail on the next line",
    "W": "- {n}: the number of strings on one line, then one string per line",
    "G": "- {n}: the number of rows and columns on one line, then one row of integers per line",
    "C": "- {n}: the number of rows and columns on one line, then one row of characters per line (no spaces)",
    "E": "- {n}: the number of rows on one line, then one row per line: {h}",
    "O": "- {n}: the number of operations on one line, then one operation per line",
    "T": "- {n}: a binary tree in level order: the number of tokens on one line, then the tokens on "
         "the next line. A token is a node value or null for a missing child; children of a missing "
         "node are not listed. Example: 1 2 3 null 4 is root 1 with children 2 and 3, where 4 is the "
         "right child of 2",
}


def join(xs):
    return " ".join(map(str, xs))


def segments(spec, args):
    """The test input as [(text, repeat count)], so long periodic inputs stay compact."""
    out = []

    def put(text, times=1):
        if out and times == 1 and out[-1][1] == 1:
            out[-1] = (out[-1][0] + text, 1)
        else:
            out.append((text, times))

    kinds = [f.split(":")[1] for f in spec.split()]
    assert len(kinds) == len(args), (spec, args)
    for kind, a in zip(kinds, args):
        if kind in "sil":
            if isinstance(a, RepS):
                pre, block, times, suf = a.parts
                put(pre)
                put(block, times)
                put(suf + "\n")
            else:
                put(f"{a}\n")
        elif kind in "ALT":
            put(f"{len(a)}\n")
            if isinstance(a, Rep):
                pre, block, times, suf = a.parts
                put("".join(f"{x} " for x in pre))
                put("".join(f"{x} " for x in block), times)
                put(join(suf) + "\n")
            else:
                put(join("null" if x is None else x for x in a) + "\n")
        elif kind in "WO":
            put(f"{len(a)}\n" + "".join(f"{x}\n" for x in a))
        elif kind == "G":
            put(f"{len(a)} {len(a[0])}\n" + "".join(join(row) + "\n" for row in a))
        elif kind == "C":
            put(f"{len(a)} {len(a[0])}\n" + "".join("".join(row) + "\n" for row in a))
        elif kind == "E":
            put(f"{len(a)}\n" + "".join(join(row) + "\n" for row in a))
        else:
            raise ValueError(kind)
    return [(t, k) for t, k in out if t]


def render(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    if isinstance(value, (list, tuple)):
        if not value:
            return "EMPTY"
        if isinstance(value[0], (list, tuple)):
            return "\n".join(render(row) for row in value)
        return " ".join(render(v) for v in value)
    return str(value)


def lines(values):
    """One value per line."""
    return "\n".join(render(v) for v in values) if values else "EMPTY"


SIZES = (1, 3, 5, 8, 15, 60, 700)


def P(title, diff, text, spec, out, limits, sol, samples, gen=None, sizes=SIZES, edge=(), big=(),
      brute=None, hint=None, ms=2000):
    """samples: [(args, expected output written by hand)]; edge/big: argument tuples."""
    hints = dict(h.split("=", 1) for h in (hint or "").split(";") if h)
    inputs = "\n".join(
        KIND_TEXT[k].format(n=n, h=hints.get(n, ""))
        for n, k in (f.split(":") for f in spec.split())
    )
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    PROBLEMS.append(dict(
        id=f"dsa-{slug}", slug=slug, title=title, difficulty=diff, topic=_topic, pattern=_pattern,
        text=text, input=inputs, output=out, limits=limits, spec=spec, sol=sol, samples=samples,
        gen=gen, sizes=sizes, edge=list(edge), big=list(big), brute=brute, ms=ms,
    ))


# ── Random data ──────────────────────────────────────────────────────────────

def arr(r, n, lo=-50, hi=50):
    return [r.randint(lo, hi) for _ in range(n)]


def dis(r, n, lo=-1000, hi=1000):
    return r.sample(range(lo, max(hi, lo + 2 * n) + 1), n)


def word(r, n, alpha="abc"):
    return "".join(r.choice(alpha) for _ in range(n))


def grid(r, rows, cols, values):
    return [[r.choice(values) for _ in range(cols)] for _ in range(rows)]


def side(n, cap=25):
    """A grid side for size n, so that a grid holds roughly n cells."""
    return max(1, min(cap, int(n ** 0.5) + 1))


def edges(r, n, m, weights=None, directed=False, connected=False):
    """Distinct edges on vertices 1..n without self-loops."""
    seen, out = set(), []

    def add(a, b):
        key = (a, b) if directed else (min(a, b), max(a, b))
        if a != b and key not in seen:
            seen.add(key)
            out.append((a, b) + ((r.randint(*weights),) if weights else ()))

    if connected:
        order = list(range(1, n + 1))
        r.shuffle(order)
        for i in range(1, n):
            add(order[r.randrange(i)], order[i])
    for _ in range(m):
        add(r.randint(1, n), r.randint(1, n))
    r.shuffle(out)
    return out


# ── Binary trees ─────────────────────────────────────────────────────────────

class Node:
    __slots__ = ("v", "l", "r")

    def __init__(self, v, l=None, r=None):
        self.v, self.l, self.r = v, l, r


def build(tokens):
    if not tokens:
        return None
    root = Node(tokens[0])
    q, i = deque([root]), 1
    while i < len(tokens):
        node = q.popleft()
        for attr in ("l", "r"):
            if i < len(tokens):
                if tokens[i] is not None:
                    child = Node(tokens[i])
                    setattr(node, attr, child)
                    q.append(child)
                i += 1
    return root


def level(root):
    out, q = [], deque([root])
    while q:
        node = q.popleft()
        if node is None:
            out.append(None)
        else:
            out.append(node.v)
            q.extend((node.l, node.r))
    while out and out[-1] is None:
        out.pop()
    return out


def shape(r, values):
    """A random tree holding the values in the order they are attached."""
    root = Node(values[0])
    slots = [(root, "l"), (root, "r")]
    for v in values[1:]:
        k = r.randrange(max(0, len(slots) - 8), len(slots)) if r.random() < .7 else r.randrange(len(slots))
        parent, attr = slots.pop(k)
        node = Node(v)
        setattr(parent, attr, node)
        slots += [(node, "l"), (node, "r")]
    return root


def tree(r, n, lo=-20, hi=20):
    return level(shape(r, arr(r, max(n, 1), lo, hi)))


def tree_distinct(r, n):
    return level(shape(r, dis(r, max(n, 1), 0, 1000)))


def bst(r, n, lo=0, hi=1000):
    values = dis(r, max(n, 1), lo, hi)
    root = Node(values[0])
    for v in values[1:]:
        node = root
        while True:
            attr = "l" if v < node.v else "r"
            nxt = getattr(node, attr)
            if nxt is None:
                setattr(node, attr, Node(v))
                break
            node = nxt
    return level(root)


def nodes(root):
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        yield node
        stack += [c for c in (node.l, node.r) if c]


def rng(*key):
    return random.Random("|".join(map(str, key)))
