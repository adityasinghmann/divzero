"""What the trie explanations share: a tree of letters that grows as words come in."""
from board import chain
from graph_draw import memory


def forest(words, end=lambda w: "word", height=34, alphabet=None):
    """Lays out the tree of all words that will ever be in it, so that nothing moves later. A node is known by the letters that lead to it."""
    below = {"": []}
    for w in words:
        for k in range(1, len(w) + 1):
            if w[:k] not in below:
                below[w[:k]] = []
                below[w[:k - 1]].append(w[:k])
    if alphabet:
        for kids in below.values():
            kids.sort(key=lambda p: alphabet.index(p[-1]))
    spots, leaf, nodes = {}, [0], []

    def go(p, level):
        nodes.append(p)
        xs = [go(q, level + 1) for q in below[p]]
        if xs:
            x = (xs[0] + xs[-1]) / 2
        else:
            x = leaf[0]
            leaf[0] += 1
        spots[p] = (x, level)
        return x

    go("", 0)
    wide, deep = max(1, leaf[0] - 1), max(1, max(y for _, y in spots.values()))
    if any(below[w] for w in words):  # the mark of a word needs room above the next letter
        height = max(height, 42)
    memory.update(nodes=nodes, index={p: i for i, p in enumerate(nodes)}, below=below, end=end, there={""}, ends=set(),
                  spots=[(spots[p][0] / wide if leaf[0] > 1 else .5, spots[p][1] / deep, p[-1:] or "•") for p in nodes], height=44 + height * deep, slots=max(5, leaf[0]))


def add(word):
    memory["there"].update(word[:k] for k in range(len(word) + 1))
    memory["ends"].add(word)


def tree(tones=None, path=None, subs=None):
    """tones: {node: tone}. path: the way to this node is marked."""
    m = memory
    colours, lines, under = {}, {}, {}
    way = {path[:k] for k in range(len(path) + 1)} if path is not None else set()
    for p, i in m["index"].items():
        here = p in m["there"]
        colours[i] = "hide" if not here else (tones or {}).get(p) or ("a" if p in way else "good" if p in m["ends"] else None)
        if here and p:
            lines[m["index"][p[:-1]], i] = "a" if p in way else None
        if here and p in m["ends"]:
            under[i] = m["end"](p)
    under.update({m["index"][p]: t for p, t in (subs or {}).items()})
    return chain(m["spots"], lines, colours, under, None, None, m["height"], m["slots"], 1, None)
