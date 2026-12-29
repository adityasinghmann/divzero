"""What the stack explanations share: a stack lying on its side, with its top on the right."""
from board import grid, marks
from graph_draw import memory


def pile(items, size, title="stack (its top is on the right)", tones=None, name="stack", heads=None, look="cells"):
    """The stack as a row (or as several rows, if every item is a tuple), and under it the word top."""
    items = list(items)
    height = len(items) - 1
    if heads:
        rows = [[item[r] for item in items] + [None] * (size - len(items)) for r in range(len(heads))]
    else:
        rows = [items + [None] * (size - len(items))]
    before = memory.get("top")
    memory["top"] = height
    colours = {(r, c): t for c, t in (tones or {}).items() for r in range(len(rows)) if 0 <= c < size}
    under = marks(size, {"top": height if height >= 0 else None}, {"top": before} if before is not None and before >= 0 else None, {"top": "a"}, name="top")
    return [grid(name, rows, title, heads=heads, tones=colours, look=look), under]
