"""What the tree explanations share: where the nodes stand, which calls are open, what each node has answered."""
from board import board, graph, line_up
from engine import MERGE
from graph_draw import memory

LEGEND = {"now": "this node", "a": "waiting for its children", "c": "answers being read", "good": "finished"}


def walk(root):
    """All nodes, level by level."""
    row = [root] if root else []
    for node in row:
        row += [c for c in (node.left, node.right) if c]
    return row


def places(root, deep=None, span=(0, 1)):
    """{id: (x, y)}. Up to four levels every place has its fixed spot; deeper trees go by the order from left to right."""
    spots, order = {}, []

    def go(node, level, low, high):
        if node:
            go(node.left, level + 1, low, (low + high) / 2)
            order.append((node.id, level))
            spots[node.id] = ((low + high) / 2, level)
            go(node.right, level + 1, (low + high) / 2, high)

    go(root, 0, 0, 1)
    levels = max((y for _, y in spots.values()), default=0)
    if levels > 3:
        spots = {i: (k / (len(order) - 1), level) for k, (i, level) in enumerate(order)}
    deep = max(1, levels if deep is None else deep)
    return {i: (span[0] + x * (span[1] - span[0]), y / deep) for i, (x, y) in spots.items()}


def lines(*roots):
    return [(n.id, c.id) for r in roots for n in walk(r) for c in (n.left, n.right) if c]


def plant(*roots, spans=((0, 1),), **more):
    """Remembers the trees of this case. Their ids have to be 0, 1, 2 ... taken together."""
    memory.clear()
    deep = max(max(level_of(r).values()) for r in roots)
    spots = {}
    for r, span in zip(roots, spans):
        spots.update(places(r, deep, span))
    memory.update(vals={n.id: n.val for r in roots for n in walk(r)}, spots=spots, edges=lines(*roots), deep=deep, told={}, root=roots[0], **more)


def level_of(root):
    out = {root.id: 0}
    for node in walk(root):
        for c in (node.left, node.right):
            if c:
                out[c.id] = out[node.id] + 1
    return out


def draw(tones=None, subs=None, edge_tones=None, height=None, **more):
    """edge_tones: {(parent id, child id): tone}."""
    m = memory
    n = len(m["vals"])
    return graph([(*m["spots"][i], m["vals"][i]) for i in range(n)], [(a, b, None) for a, b in m["edges"]], tones,
                 {k: (edge_tones or {}).get(e) for k, e in enumerate(m["edges"])}, subs, height=height or 62 + 56 * m["deep"], **more)


def open_calls(e, name="node"):
    """The nodes of all open calls, the root first."""
    return [getattr(c, name) for c in e.calls if getattr(c, name, None) is not None]


def climb(e, node, *grids, tones=None, read=(), edges=None, stack=True, now="now", **values):
    """The tree in the middle of a recursion: finished nodes with their answers, open calls, and this node."""
    path = open_calls(e)
    m = memory
    colours = {i: "bad" if t == "-1" else "good" for i, t in m["told"].items()}
    colours.update({n.id: "a" for n in path})
    colours.update({c.id: "c" for c in read if c})
    if node:
        colours[node.id] = now
    colours.update(tones or {})
    trail = {(a.id, b.id): "a" for a, b in zip(path, path[1:])}
    trail.update(edges or {})
    rows = list(grids)
    if stack:
        rows.append(line_up("calls", "open calls: each waits for the one to its right", [n.val for n in path], m["deep"] + 1,
                            {k: "now" if k == len(path) - 1 else "a" for k in range(len(path))}))
    return board(*rows, graph=draw(colours, m["told"], trail), **values)


def leaf(node):
    return not node.left and not node.right


def children(node):
    return [c for c in (node.left, node.right) if c]


def first_call(e):
    """True for the outermost call on a node."""
    return len([c for c in e.calls if hasattr(c, "node")]) == 1


def arrive(e):
    """The frame of the block that checks for a missing node."""
    if first_call(e) and not memory.pop("fresh", False):
        plant(getattr(e.calls[0], "root", None) or e.a.node)
    return MERGE


def enter(say):
    """The frame for the moment when a node starts to ask its children. say(e, node) gives the caption."""
    def frame(e):
        node = e.a.node
        return MERGE if leaf(node) and not first_call(e) else (say(e, node), climb(e, node))
    return frame


def climbing(say, **frames):
    """The frames that all problems of this kind have in common."""
    return {"empty": arrive, "below>": enter(say), "below": lambda e: MERGE, **frames}


def start(caption, **more):
    """The frame of an outer function's first block."""
    def frame(e):
        plant(e.a.root, fresh=True)
        return caption, board(line_up("calls", "open calls: each waits for the one to its right", [], memory["deep"] + 1), graph=draw(subs={}), **more)
    return frame
