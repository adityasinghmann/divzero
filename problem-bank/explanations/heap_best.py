"""Heaps that keep the best few, or that always know who is next."""
from board import ask, board, graph, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening
from heap_draw import begin, climb, heap, match

HEAP = {"now": "comes in", "a": "in the heap", "bad": "leaves the heap", "good": "the answer"}


# ═════════════════════════════════════════════════════════════════════════════
# Kth Largest Element in an Array
# ═════════════════════════════════════════════════════════════════════════════

def value(i):
    return memory["nums"][i]


def kth_view(v, order, seen, gone=None, tones=None, **values):
    nums = memory["nums"]
    colours = {j: "out" for j in range(seen + 1)}
    colours.update({i: "a" for i in order})
    colours.update({i: t for i, t in (tones or {}).items()})
    if gone is not None:
        colours[gone] = "bad"
    k = memory["k"]
    row = [value(i) for i in order]
    return board(grid("nums", nums, "nums", cols=range(len(nums)), tones=colours), grid("list", row + [None] * (k + 1 - len(row)), "the heap as the program stores it: a plain list", cols=range(k + 1), tones={p: (tones or {}).get(i, "a") for p, i in enumerate(order)}),
                 graph=heap(order, gone, tones), **values)


def kth_start(e):
    v = e.a
    levels = (v.k + 1).bit_length()
    begin(v.nums, levels, {1: 40, 2: 90, 3: 140}[levels], nums=v.nums, k=v.k, order=[], i=-1)
    return ("The heap will keep only the largest number seen so far." if v.k == 1 else f"The heap will keep the {v.k} largest numbers seen so far, with the SMALLEST of them on top."), kth_view(v, [], -1)


def kth_add(e):
    v = e.a
    memory["i"] += 1
    i = memory["i"]
    before = memory["order"] + [i]
    after = match(v.heap, climb(before, lambda a, b: value(a) < value(b)), value)
    memory["order"] = after
    x = v.x
    if len(before) == 1:
        return f"{x} is the first one in the heap.", kth_view(v, after, i, None, {i: "now"})
    parent = value(before[(len(before) - 2) // 2])
    if after == before:
        return f"{x} joins at the bottom. The one above it, {parent}, is not larger, so {x} stays there.", kth_view(v, after, i, None, {i: "now"})
    top = after[0] == i
    return [(f"{x} joins at the bottom. But the one above it, {parent}, is larger. That is the wrong way round.", kth_view(v, before, i, None, {i: "now"})),
            ("So they change places" + (f", until {x} is on top." if top else f". Now the one above is not larger than {x}."), kth_view(v, after, i, None, {i: "now"}))]


def kth_drop(e):
    v = e.a
    if len(v.heap) == len(e.b.heap):
        return MERGE
    order = memory["order"]
    top, last = order[0], order[-1]
    after = match(v.heap, [last, *order[1:-1]], value)
    memory["order"] = after
    now = [value(i) for i in order]
    first = kth_view(v, order, memory["i"], None, {top: "bad"})
    said = f"{plural(len(now), 'number')} in the heap, one too many. The top, {value(top)}, is the smallest. {'Another one is' if v.k == 1 else f'{v.k} others are'} at least as large, so it cannot be the answer."
    quiz = ask(f"The heap holds {names(sorted(now))}, but only {v.k} may stay. Which one goes?", f"{value(top)}, the smallest", (f"{max(now)}, the largest", "We want to keep the largest ones."), (f"{v.x}, the newest", "Only the size matters, not the order of arrival.") if v.x not in (value(top), max(now)) else ("the one at the bottom", "The bottom is not sorted. Only the top is known to be the smallest."))
    if last == top:
        return said, first, quiz
    end = f"{value(top)} is out. The last one, {value(last)}, " + ("moves to the top. It is the smallest now, so it stays there." if after[0] == last else f"moves to the top and sinks: the smaller child, {value(after[0])}, goes up.")
    return [(said, first, quiz), (end, kth_view(v, after, memory["i"], top))]


def kth_done(e):
    v = e.b
    order = memory["order"]
    if v.k == 1:
        said = f"The one number left is the largest: {e.result}."
    else:
        said = f"The heap holds the {v.k} largest numbers. The smallest of them is on top: {e.result} is number {v.k}, counted from the largest down."
    return said, kth_view(v, order, len(v.nums) - 1, None, {order[0]: "good"}, answer=e.result)


def shape(order, tones=None, gone=None):
    """One of the opening pictures, with the items 2, 5, 4, 8, 6 and 3."""
    if len(order) == 5 and gone is None:
        begin([2, 5, 4, 8, 6, 3], 3, 130)
        memory["at"][5] = (0.625, 1)
    return board(graph=heap(order, gone, tones))


explain(
    "Kth Largest Element in an Array", "board", "kth_largest",
    plain="Which number is number k if you sort from the largest down?",
    slow="Sorting everything works, but it puts all numbers in order although only one is wanted.",
    idea="Keep only the k largest numbers seen so far. When a new one comes in, there are k + 1, so the smallest has to go. A heap is made for this: its smallest number is always on top. At the end the top is the k-th largest.",
    recipe=dict(keep="A heap with the k largest numbers so far, the smallest on top.", start="An empty heap.", step="Put the number in. If there are more than k: take the top off.",
                why="The number that goes has k larger (or equal) ones in the heap, so it can never be the k-th largest.", answer="The top of the heap."),
    time="O(n log k)", space="O(k)", legend=HEAP | {"out": "thrown out"},
    why=intro("What is a heap?",
              ("A heap is a tree with one rule: nobody is smaller than the one above. So the smallest is always on top. Left and right do not matter.", shape([0, 1, 2, 3, 4], {0: "good"})),
              ("Put in a 3: it joins at the bottom. But the 4 above it is larger. That breaks the rule.", shape([0, 1, 2, 3, 4, 5], {5: "now", 2: "bad"})),
              ("So the two change places. Now 2 is above 3, and the rule holds again. Only one branch was touched, never the whole tree.", shape([0, 1, 5, 3, 4, 2], {5: "now"}),
               ask("The heap has a million items. How many steps up does a new one take at most?", "about 20", ("a million", "Each step goes one level up, and there are only 20 levels."), ("half a million", "Each level holds twice as many as the one above."))),
              ("Take the smallest away: the last one, 4, moves to the top, then sinks. Its smaller child, 3, goes up instead. Again only one branch.", shape([5, 1, 2, 3, 4], {5: "good", 2: "now"}, 0)),
              label="What is a heap?"),
    notes={"cpp": "priority_queue puts the LARGEST on top. greater<> turns that around.", "java": "PriorityQueue puts the smallest on top. That is what we need here.", "python": "heapq works on a plain list. The smallest item is always at place 0."},
    blocks={
        "start": text("An empty heap", "The smallest number will always be on top."),
        "add": text("Put the number in", "It climbs from the bottom until the one above is not larger."),
        "drop": text("Too many? The smallest goes", "Taking off the top removes the smallest number."),
        "done": text("Look at the top", "The smallest of the k largest is the k-th largest."),
        "io": text("Read the input", "Reads the numbers and k."),
    },
    frames={"start": opening("heap")(kth_start), "add": kth_add, "drop": kth_drop, "done": kth_done},
    cases=[
        case("Example", "The second largest of six.", [3, 2, 1, 5, 6, 4], 2),
        case("Equal numbers", "Each 5 counts on its own.", [5, 1, 5, 4, 2], 3),
        case("The largest", "k = 1: a heap with a single number.", [2, 7, 4], 1),
        case("The smallest", "k = n: nobody has to go.", [6, 9, 8], 3),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# K Closest Points to Origin
# ═════════════════════════════════════════════════════════════════════════════

def spell(p):
    return f"({p[0]}, {p[1]})"


def far(p):
    return p[0] * p[0] + p[1] * p[1]


def key(i):
    x, y = memory["points"][i]
    return -far((x, y)), -x, -y


def near_view(order, seen, gone=None, tones=None, out=(), **values):
    points = memory["points"]
    k = memory["k"]
    colours = {}
    for i in range(len(points)):
        tone = (tones or {}).get(i) or ("bad" if i == gone else "a" if i in order else "good" if i in out else "out" if i <= seen else None)
        if tone:
            colours[0, i] = tone
    rows = [[spell(p).replace(" ", "") for p in points], [far(p) if i <= seen else None for i, p in enumerate(points)]]
    found = [spell(points[i]).replace(" ", "") for i in out]
    return board(grid("points", rows, None, heads=["point", "x² + y²"], tones=colours), grid("out", [*found, *[None] * (k - len(found))], "answers", tones={j: "good" for j in range(len(found))}),
                 graph=heap(order, gone, tones, {i: far(points[i]) for i in [*order, *([gone] if gone is not None else [])]}), **values)


def near_start(e):
    v = e.a
    levels = (v.k + 1).bit_length()
    begin([spell(p).replace(" ", "") for p in v.points], levels, {1: 45, 2: 100, 3: 160}[levels], 4, points=v.points, k=v.k, order=[], i=-1, out=[])
    return ("The heap will keep only the nearest point seen so far." if v.k == 1 else f"The heap will keep the {v.k} nearest points seen so far, with the FARTHEST of them on top. That one is the first to go."), near_view([], -1)


def near_add(e):
    v = e.a
    memory["i"] += 1
    i = memory["i"]
    order = match(v.heap, climb(memory["order"] + [i], lambda a, b: key(a) < key(b)), key)
    memory["order"] = order
    p = v.x, v.y
    d = far(p)
    pts = memory["points"]
    size = f" {spell(pts[order[0]])} is just as far. The one with the larger {'x' if pts[order[0]][0] != p[0] else 'y'} counts as farther, so {spell(pts[order[0]])} is on top." if len(order) > 1 and order[0] != i and far(pts[order[0]]) == d else " It is the farthest in the heap, so it climbs to the top." if order[0] == i and len(order) > 1 else " The top is farther away, so it stays below." if len(order) > 1 else ""
    parts = f"{p[0]}² + {p[1]}²" if min(p) >= 0 else " + ".join(f"({c})²" if c < 0 else f"{c}²" for c in p)
    return f"{spell(p)}: {parts} = {d}." + size, near_view(order, i, None, {i: "now"})


def near_drop(e):
    v = e.a
    if len(v.heap) == len(e.b.heap):
        return MERGE
    order = memory["order"]
    top, last = order[0], order[-1]
    after = match(v.heap, [last, *order[1:-1]] if last != top else [], key)
    memory["order"] = after
    pts = memory["points"]
    tie = [i for i in order if i != top and far(pts[i]) == far(pts[top])]
    return (f"{plural(len(order), 'point')}, one too many. The top is the farthest: {spell(pts[top])} with {far(pts[top])}." + (f" {spell(pts[tie[0]])} is just as far, but has the smaller {'x' if pts[tie[0]][0] != pts[top][0] else 'y'}, so it stays." if tie else " Out!"), near_view(after, memory["i"], top),
            ask(f"The heap has {plural(len(order), 'point')}, only {v.k} may stay. Which one goes?", f"{spell(pts[top])}, the farthest", *[(spell(pts[i]), "The top is farther away." if i not in tie else "Just as far, but it comes first in the order.") for i in order[1:]][:2]))


def near_empty(e):
    v = e.a
    if len(v.heap) == len(e.b.heap):
        return MERGE
    order = memory["order"]
    top, last = order[0], order[-1]
    after = match(v.heap, [last, *order[1:-1]] if last != top else [], key)
    memory["order"] = after
    memory["out"].append(top)
    p = memory["points"][top]
    first = len(memory["out"]) == 1
    return ("All points have been seen. Now empty the heap. " if first else "") + f"The top comes out: {spell(p)}, distance² {far(p)}." + (" The farthest comes first." if first and after else ""), near_view(after, len(memory["points"]) - 1, top, None, memory["out"])


def near_turn(e):
    out = memory["out"][::-1]
    return ("The heap gave them from far to near. The nearest should come first, so turn the list around." if len(out) > 1 else "Only one point, so there is nothing to turn around."), near_view([], len(memory["points"]) - 1, None, None, out)


def plane(tones, ring=None, **values):
    """Points around (0, 0), drawn where they are."""
    pts = [(0, 0), (3, 3), (5, -1), (-2, 4)]
    nodes = [((x + 3) / 9, (5 - y) / 7, "0" if i == 0 else spell((x, y)).replace(" ", "")) for i, (x, y) in enumerate(pts)]
    return board(graph=graph(nodes, [(0, i, far(pts[i])) for i in (1, 2, 3)], {0: "base", **tones}, None, None, 190), **values)


explain(
    "K Closest Points to Origin", "board", "closest",
    plain="Which k points are nearest to the centre (0, 0)? If two are equally near, the smaller x comes first, then the smaller y.",
    slow="Sorting all points by distance works, but it puts 100,000 in order although only k are wanted.",
    idea="Keep only the k nearest points seen so far. When a new one comes in, the farthest has to go. So use a heap with the farthest on top. The distance itself is not needed: comparing x² + y² gives the same order, without roots.",
    recipe=dict(keep="A heap with the k nearest points so far, the farthest on top.", start="An empty heap.", step="Put the point in. If there are more than k: take the top off.",
                why="The point that goes has k nearer ones in the heap. So it can never be among the k nearest.", answer="What is left, from near to far."),
    time="O(n log k)", space="O(k)", legend={"now": "comes in", "a": "in the heap", "bad": "leaves the heap", "good": "the answer", "out": "thrown out", "base": "the centre"},
    why=intro("Compare without roots.",
              ("Three points around the centre, and the two nearest are wanted. How far away is (3, 3)? By Pythagoras: the root of 3² + 3² = 18.", plane({1: "now"})),
              ("The roots of 18, 26 and 20 are 4.24…, 5.09… and 4.47… But the order is the same as that of 18, 26 and 20. So leave out the root: no rounding errors, and faster.", plane({1: "good", 2: "bad", 3: "good"}),
               ask("Which point is nearer: (4, 4) or (5, 3)?", "(4, 4)", ("(5, 3)", "25 + 9 = 34, but 16 + 16 = 32."), ("both are equally near", "16 + 16 = 32, but 25 + 9 = 34."))),
              label="The key insight"),
    notes={"cpp": "A priority_queue has the largest on top. That is the farthest point, just what we need.", "java": "The comparison is turned around, so that the farthest point is on top.", "python": "heapq has the smallest on top. With -distance, the farthest point becomes the smallest."},
    blocks={
        "start": text("An empty heap", "The farthest point will always be on top."),
        "add": text("Put the point in", "Compared by x² + y², then by x, then by y."),
        "drop": text("Too many? The farthest goes", "Taking off the top removes the farthest point."),
        "empty": text("Empty the heap", "The points come out from far to near."),
        "turn": text("Turn it around", "Now the nearest comes first."),
        "io": text("Read the input", "Reads the points and k, prints one point per line."),
    },
    frames={"start": opening("heap")(near_start), "add": near_add, "drop": near_drop, "empty": near_empty, "turn": near_turn},
    cases=[
        case("Example", "(5, -1) is thrown out.", [(3, 3), (5, -1), (-2, 4)], 2),
        case("Equally near", "Both have the distance 5, and only one may stay.", [(3, 4), (-3, 4), (6, 0)], 1),
        case("Three of five", "Watch the farthest one leave each time.", [(1, 1), (4, 0), (0, 2), (3, 1), (-1, 0)], 3),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Merge K Sorted Lists
# ═════════════════════════════════════════════════════════════════════════════

def item(i, place):
    return sum(len(x) for x in memory["lists"][:i]) + place


def merge_view(order, now=None, out=(), gone=None, fresh=None, **values):
    lists = memory["lists"]
    wide = max(1, *map(len, lists))
    tones, home = {}, {}
    for i, x in enumerate(lists):
        for p in range(len(x)):
            n = item(i, p)
            home[n] = i
            tone = "now" if n == fresh else "good" if n == gone else "a" if n in order else "out" if n in memory["taken"] else None
            if tone:
                tones[i, p] = tone
    total = max(1, len(memory["labels"]))
    colours = {gone: "good"} if gone is not None else {}
    if fresh is not None:
        colours[fresh] = "now"
    subs = {n: f"list {home[n]}" for n in [*order, *([gone] if gone is not None else [])] if n in home}
    return board(grid("lists", [[*x, *[None] * (wide - len(x))] for x in lists], None, heads=[f"list {i}" for i in range(len(lists))], tones=tones),
                 grid("out", [*out, *[None] * (total - len(out))], "merged", tones={len(out) - 1: "good"} if gone is not None else {}), graph=heap(order, gone, colours, subs), **values)


def merge_start(e):
    v = e.a
    labels = [x for line in v.lists for x in line]
    begin(labels or [0], 2 if len(v.lists) < 4 else 3, 95 if len(v.lists) < 4 else 140, 4, lists=v.lists, taken=set())
    order = [item(i, p) for _, i, p in v.heap]
    memory["order"] = order
    if not order:
        return "All lists are empty, so nothing gets into the heap.", merge_view([])
    empty = [i for i, x in enumerate(v.lists) if not x]
    return "Every list is sorted, so the smallest number of all must be the first of some list. Put the first number of each list into the heap." + (f" List {names(empty)} is empty and has none." if len(empty) == 1 else ""), merge_view(order)


def merge_take(e):
    v = e.a
    if len(v.out) == len(e.b.out):
        return MERGE
    n = item(v.i, v.place)
    heads = [int(memory["labels"][j]) for j in memory["order"]]
    order = [item(i, p) for _, i, p in v.heap]
    memory["order"] = order
    memory["taken"].add(n)
    return (f"The top is the smallest of all first numbers: {v.value} from list {v.i}. Take it out and write it down.", merge_view(order, None, v.out, n),
            ask(f"The first numbers are {names(sorted(heads))}. Which number comes next in the merged list?", v.value, (max(heads), "It is larger than another one."), ("we must look at all numbers", "All others stand behind one of these, so they are not smaller.")) if len(set(heads)) > 1 else None)


def merge_next(e):
    v = e.a
    if len(v.heap) == len(e.b.heap):
        return f"List {v.i} has no more numbers. " + ("The heap gets smaller by one." if v.heap else "And the heap is empty: everything is merged."), merge_view(memory["order"], None, v.out)
    n = item(v.i, v.place + 1)
    order = [item(i, p) for _, i, p in v.heap]
    memory["order"] = order
    return f"The next number of list {v.i} moves up into the heap: {v.lists[v.i][v.place + 1]}. The heap knows the first number of each list again.", merge_view(order, None, v.out, None, n)


def merge_done(e):
    return ("All numbers are merged, and each one was compared with only a few others." if e.result else "There is nothing to merge: EMPTY."), merge_view([], None, e.result, answer=" ".join(map(str, e.result)) if e.result else "EMPTY")


def heads(tones, out, **values):
    rows = [[1, 4, 5], [1, 3, 4], [2, 6, None]]
    return board(grid("lists", rows, None, heads=["list 0", "list 1", "list 2"], tones=tones), grid("out", [*out, *[None] * (8 - len(out))], "merged"), **values)


explain(
    "Merge K Sorted Lists", "board", "merge",
    plain="Several sorted lists become one sorted list.",
    slow="Comparing the first numbers of all k lists for each number: a billion comparisons for 10,000 lists with 100,000 numbers.",
    idea="The next number is always the first one of some list, because behind it only larger ones stand. So keep just the first number of each list in a heap. Take the smallest from the top, and let its successor from the same list move up.",
    recipe=dict(keep="A heap with one number from each list, and where it came from.", start="The first number of each list.", step="Take the top off and write it down. Put the next number of the same list in.",
                why="Everything that is not in the heap stands behind a number that is. So the smallest in the heap is the smallest of all.", answer="The numbers in the order in which they left the heap."),
    time="O(n log k)", space="O(k)", legend={"a": "in the heap", "good": "the smallest, taken now", "now": "moves up", "out": "merged already"},
    why=intro("Only the first ones matter.",
              ("Three sorted lists. Which number is the smallest of all? You need to look at only three of them: the first ones.", heads({(0, 0): "a", (1, 0): "a", (2, 0): "a"}, [])),
              ("Take a 1. Behind it, the 4 moves up. Again three candidates: 4, 1 and 2. All others stand behind one of them and cannot be smaller.", heads({(0, 0): "out", (0, 1): "now", (1, 0): "a", (2, 0): "a"}, [1]),
               ask("The candidates are 4, 1 and 2. Why need we not look at the 3 in list 1?", "the 1 stands before it", ("3 is an odd number", "That has nothing to do with it."), ("it was merged already", "It is still waiting behind the 1."))),
              ("With 3 lists you see the smallest at a glance. With 10,000 lists you need help: a heap needs about 14 steps, not 10,000 comparisons.", heads({(0, 0): "out", (0, 1): "a", (1, 0): "good", (2, 0): "a"}, [1])),
              label="The key insight"),
    notes={"cpp": "greater<> puts the smallest on top. The tuple is compared by its value first.", "java": "The comparison looks at the values. Integer.compare avoids an overflow that a minus could cause.", "python": "The tuples are compared by their value first, then by the number of the list."},
    blocks={
        "start": text("The first number of each list", "Together with the number of the list and the place, so that we find its successor later."),
        "take": text("Take the smallest", "The top of the heap is the next number of the merged list."),
        "next": text("Its successor moves up", "If the list has one more number, it goes into the heap."),
        "done": text("Everything merged", "The heap is empty."),
        "io": text("Read the input", "Reads the lists. An empty result is printed as EMPTY."),
    },
    frames={"start": opening("out")(merge_start), "take": merge_take, "next": merge_next, "done": merge_done},
    cases=[
        case("Example", "Three lists with eight numbers.", [[3, 1, 4, 5], [3, 1, 3, 4], [2, 2, 6]]),
        case("Different lengths", "One list is empty, one has a single number.", [[0], [1, 7], [3, 2, 5, 9]]),
        case("Nothing at all", "There is one list, and it is empty.", [[0]]),
    ])
