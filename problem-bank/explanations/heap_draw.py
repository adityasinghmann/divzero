"""What the heap explanations share: the heap as a tree whose items glide to their places."""
from board import chain
from graph_draw import memory


def climb(order, smaller):
    """The last item of a heap climbs while it is smaller(child, parent). Returns the new order."""
    order = list(order)
    p = len(order) - 1
    while p and smaller(order[p], order[(p - 1) // 2]):
        order[p], order[(p - 1) // 2] = order[(p - 1) // 2], order[p]
        p = (p - 1) // 2
    return order


def match(values, ids, value_of):
    """Which item stands where? values: the list of the program, ids: the items it can be, best guess first."""
    out, free = [None] * len(values), list(ids)
    for p, v in enumerate(values):
        if p < len(ids) and value_of(ids[p]) == v:
            out[p] = ids[p]
            free.remove(ids[p])
    for p, v in enumerate(values):
        if out[p] is None:
            out[p] = next(i for i in free if value_of(i) == v)
            free.remove(out[p])
    return out


def begin(labels, levels=3, height=150, slots=None, **more):
    """labels: the text of every item that will ever be in the heap."""
    memory.clear()
    memory.update(labels=[str(x) for x in labels], levels=levels, height=height, slots=slots or 2 ** (levels - 1) + 1, at={}, **more)


def spot(p, low, high):
    level = (p + 1).bit_length() - 1
    return low + (high - low) * (p + 1.5 - 2 ** level) / 2 ** level, level / max(1, memory["levels"] - 1)


def heaps(*parts, tones=None, subs=None, beside=None, labels=None):
    """parts: (order, low, high), a heap between low and high. beside: {item: (x, y)} for items next to the heaps."""
    at, links = dict(memory["at"]), {}
    shown = set()
    for order, low, high in parts:
        for p, i in enumerate(order):
            at[i] = spot(p, low, high)
            shown.add(i)
            if p:
                links[tuple(sorted((order[(p - 1) // 2], i)))] = None
    for i, place in (beside or {}).items():
        at[i] = place
        shown.add(i)
    memory["at"] = at
    texts = memory["labels"]
    n = len(texts)
    colours = {i: "a" for i in shown}
    colours.update(tones or {})
    colours.update({i: "hide" for i in range(n) if i not in shown})
    return chain([(0.5, 0, t) for t in texts], links, colours, subs, {i: at.get(i, (0.5, 0)) for i in range(n)}, labels, memory["height"], memory["slots"], 1, None)


CORNER = (0.95, 0)  # where an item goes that leaves the heap


def heap(order, gone=None, tones=None, subs=None, **more):
    """One heap. gone: the item that has just been taken off the top."""
    return heaps((order, 0, 1), tones={**({gone: "bad"} if gone is not None else {}), **(tones or {})}, subs=subs, beside={gone: CORNER} if gone is not None else None, **more)
