"""What the sliding window explanations share: a row with a window, and its two borders gliding under it."""
from board import grid, marks
from graph_draw import memory


def window(cells, left, right, title, tones=None, name="row", look="cells", enter=None, gone=()):
    """Blue: inside the window, from left to right (both included). enter: the newcomer. gone: what has just left."""
    n = len(cells)
    inside = {k: "a" for k in range(left, right + 1)} if left is not None else {}
    colours = {**inside, **{k: "bad" for k in gone}, **({enter: "now"} if enter is not None else {}), **(tones or {})}
    empty = left is None or right < left
    places = {"left": None if left is None or left >= n else left, "right": None if empty else right}
    under = marks(n, places, memory.get("borders"), {"left": "a", "right": "now"}, rows=("left", "right"))
    memory["borders"] = {k: v for k, v in places.items() if v is not None}
    return [grid(name, list(cells), title, cols=range(n), tones=colours, look=look), under]


def begin(**more):
    memory.clear()
    memory.update(more)


def sketch(cells, tones=None, title="the row", look="cells"):
    return grid("s", list(cells), title, cols=range(len(cells)), tones=tones, look=look)
