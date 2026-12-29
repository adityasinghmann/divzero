"""What the linked list explanations share. Nodes keep their identity, so arrows can be shown as the program left them, and
nodes glide when they get a new place in the picture."""
from board import board, chain
from graph_draw import memory


def nodes_in(variables):
    """{id: (value, id of the next node or None)} for every node that the variables reach."""
    found = {}
    for o in vars(variables).values():
        while o is not None and hasattr(o, "next") and hasattr(o, "id") and o.id not in found:
            found[o.id] = (o.val, None if o.next is None else o.next.id)
            o = o.next
    return found


def ids(node):
    """The ids from this node to the end of the list, or once around if it is a circle."""
    out = []
    while node is not None and node.id not in out:
        out.append(node.id)
        node = node.next
    return out


def after(i):
    """The ids from node i on, as the arrows stand now."""
    out = []
    while i is not None and i not in out:
        out.append(i)
        i = memory["next"].get(i)
    return out


def plant(variables, slots, rows=1, total=None, names=(), lines=1, bows=False, labels=None, limit=None):
    """Sets up the picture of a case. slots: places side by side. total: number of nodes, with those still to come.
    names: the variables written under their nodes. bows: leaves room for arrows over the top row.
    limit: nodes with this id or a higher one are never drawn."""
    found = nodes_in(variables)
    keep = {i: v for i, v in found.items() if limit is None or i < limit}
    memory.update(next={i: n for i, (_, n) in keep.items()}, vals={i: v for i, (v, _) in keep.items()}, spots={}, slots=slots, rows=rows,
                  total=total or len(keep), names=dict(names) if isinstance(names, dict) else {n: n for n in names}, lines=lines, air=36 if bows else 2,
                  labels=dict(labels or {}), limit=limit)
    memory["base"] = [(0, 0, memory["vals"].get(i, "")) if i not in memory["labels"] else (0, 0, "") for i in range(memory["total"])]


def place(order, row=0, first=0):
    """Puts nodes side by side into a row."""
    for k, i in enumerate(order):
        memory["spots"][i] = (first + k, row)


def show(e, tones=None, links=None, *grids, names=None, gone=(), subs=None, **values):
    """The list as it is after this step. links: {(from, to): tone} for arrows with a colour. gone: nodes not shown."""
    m = memory
    for i, (v, n) in nodes_in(e.a).items():
        if m["limit"] is None or i < m["limit"]:
            m["next"][i], m["vals"][i] = n, v
    line = 26 + 12 * m["lines"] + 20
    height = m["air"] + m["rows"] * line
    span = height - 32 - 12 * m["lines"]
    at = {i: (x / max(1, m["slots"] - 1), (m["air"] + y * line) / span) for i, (x, y) in m["spots"].items()}
    shown = [i for i in m["next"] if i in at and i not in gone]
    under = {}
    for var, label in (m["names"] if names is None else {n: n for n in names} if not isinstance(names, dict) else names).items():
        if not hasattr(e.a, var):
            continue
        node = getattr(e.a, var)
        if node is None:
            values[label] = "nothing"
        elif node.id in shown:
            under.setdefault(node.id, []).append(label)
    under = {i: ("\n" if m["lines"] > 1 else ", ").join(t) for i, t in under.items()}
    under.update(subs or {})
    every = {i: at.get(i, (0, 0)) for i in range(m["total"])}
    colours = {**{i: "hide" for i in range(m["total"]) if i not in shown}, **{i: t for i, t in (tones or {}).items() if i in shown}}
    arrows = {(i, n): (links or {}).get((i, n)) for i, n in m["next"].items() if i in shown and n in shown and n != i}
    return board(*grids, graph=chain(m["base"], arrows, colours, under, every, {**{i: str(m["vals"][i]) for i in shown if i not in m["labels"]}, **m["labels"]}, height, m["slots"], m["lines"]), **values)


def word(items, joint=" → "):
    return joint.join(str(memory["vals"][i]) for i in items)


def sketch(values, arrows, tones=None, subs=None, spots=None, slots=None, rows=1, lines=1, bows=False, grids=(), **more):
    """A hand-made list for an opening. arrows: {(from, to): tone}. spots: [(place, row)], or None for one row."""
    spots = spots or [(k, 0) for k in range(len(values))]
    slots = slots or len(values)
    air, line = 36 if bows else 2, 26 + 12 * lines + 20
    height = air + rows * line
    span = height - 32 - 12 * lines
    at = {i: (x / max(1, slots - 1), (air + y * line) / span) for i, (x, y) in enumerate(spots)}
    return board(*grids, graph=chain([(0, 0, v) for v in values], arrows, tones, subs, at, None, height, slots, lines), **more)


def row_of(n, tone=None):
    return {(k, k + 1): tone for k in range(n - 1)}
