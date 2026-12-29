"""What the binary search explanations share: a sorted row with the borders lo, mid and hi under it."""
from board import NO, board, grid, marks
from dp_lines import plural
from graph_draw import memory

LEGEND = {"now": "the middle", "out": "ruled out", "good": "the answer"}
NAMES = ("lo", "mid", "hi")
TONES = {"lo": "a", "mid": "now", "hi": "b"}


def row(cells, lo, hi, mid=None, tones=None, title="nums", name="nums", extra=0, cols=None, look="cells", names=NAMES, lines=None):
    """The row and the names under it. Everything outside lo to hi is ruled out. extra: empty places at the right end, for
    a border that may stand behind the last box. The names glide over from where they stood in the step before."""
    n = len(cells)
    places = dict(zip(names, (lo, mid, hi)))
    base = {**{k: "out" for k in range(n) if not lo <= k <= hi}, **({mid: "now"} if mid is not None else {}), **(tones or {})}
    under = marks(n + extra, places, memory.get("marks"), dict(zip(names, ("a", "now", "b"))), rows=lines or names)
    memory["marks"] = {k: v for k, v in places.items() if v is not None}
    return [grid(name, list(cells) + [NO] * extra, title, cols=list(cols or range(n)) + [""] * extra, tones=base, look=look), under]


def left_over(lo, hi):
    return plural(max(0, hi - lo + 1), "place")
