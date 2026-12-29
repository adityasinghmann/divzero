"""What the graph explanations share: placing points, remembering a queue, naming things in captions."""
from math import cos, pi, sin

from engine import MERGE

memory = {}  # what a frame has to remember until a later one; cleared when a run starts


def forget(frame):
    """For the first block of a run."""
    def cleared(e):
        memory.clear()
        return frame(e)
    return cleared


def opening(var):
    """For a first block that ends with the head of a loop, which is visited again and again. Only the visit that
    creates the variable var counts."""
    def wrap(frame):
        def once(e):
            if hasattr(e.b, var) or not hasattr(e.a, var):
                return MERGE
            memory.clear()
            return frame(e)
        return once
    return wrap


def remember(name, var):
    """For the block that takes something from the queue: notes the queue, so that the next block knows what is new."""
    def frame(e):
        if hasattr(e.a, var):
            memory["before"] = list(getattr(e.a, name))
        return MERGE
    return frame


def names(things):
    """"2", "2 and 3", "2, 3 and 5"."""
    things = [str(t) for t in things]
    if not things:
        return "nothing"
    return things[0] if len(things) == 1 else ", ".join(things[:-1]) + " and " + things[-1]


def ring(n, turn=-.5):
    """n points on a circle, the first one at the top."""
    return [(.5 + .32 * cos(pi * (turn + 2 * i / n)), .5 + .5 * sin(pi * (turn + 2 * i / n))) for i in range(n)]


def both_ways(edges):
    """{point: its neighbours} for links without a direction."""
    linked = {}
    for a, b, *_ in edges:
        linked.setdefault(a, []).append(b)
        linked.setdefault(b, []).append(a)
    return linked
