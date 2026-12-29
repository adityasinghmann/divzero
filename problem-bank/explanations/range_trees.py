"""Trees over an array: every node knows something about a whole range of places."""
from board import INF, NO, ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names

NODE = {"now": "changed now", "a": "read now", "good": "the answer", "out": "not needed", "b": "the range asked for", "base": "these places are in the range"}


def low_bit(i):
    return i & -i


def reach(a, b):
    """The places a to b in words."""
    return f"place {a}" if a == b else f"places {a} and {b}" if b == a + 1 else f"places {a} to {b}"


def the(a, b, big=False):
    """The same with its article. big: at the beginning of a sentence."""
    said = reach(a, b) if a == b else "the " + reach(a, b)
    return said[0].upper() + said[1:] if big else said


def fenwick(tree, n, tones=None, title="the tree: each box is the sum of the places under it", name="tree", cols=None):
    """The numbers of a Fenwick tree (counted from 1), each as wide as the range it sums up."""
    levels = n.bit_length()
    rows = [[NO] * n for _ in range(levels)]
    wide, colours = {}, {}
    for i in range(1, n + 1):
        size = low_bit(i)
        r, c = levels - size.bit_length(), i - size
        rows[r][c] = tree[i]
        wide[r, c] = size
        if tones and i in tones:
            colours[r, c] = tones[i]
    return grid(name, rows, title, cols=cols, tones=colours, wide=wide)


# ═════════════════════════════════════════════════════════════════════════════
# Range Sum Query Mutable
# ═════════════════════════════════════════════════════════════════════════════

def sums(nums, tree, tones=None, on=None, answers=(), **values):
    n = len(nums)
    slots = memory["slots"]
    return board(grid("nums", nums, "nums", cols=range(n), tones=on), fenwick(tree, n, tones),
                 grid("out", [*answers, *[None] * (slots - len(answers))], "the answers"), **values)


def sum_start(e):
    if not hasattr(e.a, "out") or hasattr(e.b, "out"):
        return MERGE
    v = e.a
    memory.clear()
    memory.update(slots=max(1, sum(op == "sum" for op, *_ in v.ops)), phase="build", nums=list(v.nums), item=0, inside=False, out=[], tree=None)
    return "Between the single numbers and the sum of all there are sums of 2, of 4, of 8 neighbours. At first all of them are 0. The boxes show which places each one covers.", sums(v.nums, v.tree)


def sum_add(e):
    v = e.a
    first = not memory["inside"]
    memory["inside"] = not e.returned
    k = e.b.i + 1 if first else e.b.i
    if e.returned:
        path = memory.pop("path")
        if memory["phase"] != "build":
            return MERGE
        i = memory["item"]
        memory["item"] += 1
        x = memory["nums"][i]
        boxes = "only one box covers it" if len(path) == 1 else f"{len(path)} boxes cover it"
        return f"nums[{i}] = {x} goes into every box that covers place {i}: {boxes}.", sums(memory["nums"], v.tree, {p: "now" for p in path}, {i: "now"})
    if first:
        memory["path"] = []
    memory["path"].append(k)
    if memory["phase"] == "build":
        return MERGE
    a, b = k - low_bit(k), k - 1
    old, new = e.b.tree[k], v.tree[k]
    i = memory["place"]
    said = (f"First the smallest box that covers place {i}. " if first else "Next, the box above it. ") + f"It sums up {the(a, b)}: {old} {'+' if v.change >= 0 else '-'} {abs(v.change)} = {new}."
    return said, sums(memory["nums"], v.tree, {**{p: "a" for p in memory["path"]}, k: "now"}, {i: "now"}, memory["out"])


def sum_prefix(e):
    v, b = e.a, e.b
    if e.returned or v.i == b.i if hasattr(b, "i") else False:
        return MERGE
    k = b.i if hasattr(b, "i") else v.count
    if k <= 0:
        return MERGE
    begin = not hasattr(b, "i")
    if begin:
        memory["read"] = []
    memory["read"].append(k)
    lo, hi = k - low_bit(k), k - 1
    head = f"The sum of the first {v.count if v.count > 1 else 'number'}: " if begin else "Before that, "
    said = head + f"take the box that ends at place {hi}. It covers {the(lo, hi)}: {v.tree[k]}. " + (f"So far {v.total}." if v.i > 0 else f"That was everything: {v.total}.")
    shown = {p: "a" for p in memory["read"]}
    return said, sums(memory["nums"], v.tree, shown, {j: "base" for j in range(v.count)}, memory["out"], total=v.total)


def sum_set_open(e):
    v = e.a
    if v.op != "set":
        return MERGE
    memory.update(phase="set", place=v.x)
    old = v.nums[v.x]
    memory["nums"][v.x] = v.y
    d = v.y - old
    return f"set {v.x} {v.y}: nums[{v.x}] changes from {old} to {v.y}, that is {'+' if d >= 0 else ''}{d}. So every box that covers place {v.x} changes by {d}. All others stay.", sums(memory["nums"], v.tree, None, {v.x: "now"}, memory["out"])


def sum_sum_open(e):
    v = e.a
    if v.op != "sum":
        return MERGE
    if v.x == 0:
        said = f"sum 0 {v.y}: that is the sum of the first {plural(v.y + 1, 'number')}." if v.y else "sum 0 0: that is only the first number."
    else:
        said = f"sum {v.x} {v.y}: take the sum of the first {v.y + 1}, and subtract the sum of the first {v.x}. What is left begins at place {v.x}."
    return said, sums(memory["nums"], v.tree, None, {j: "b" for j in range(v.x, v.y + 1)}, memory["out"])


def sum_sum(e):
    v = e.a
    memory["out"] = list(v.out)
    whole = sum(v.nums[:v.y + 1])
    before = whole - v.out[-1]
    return (f"{whole} - {before} = {v.out[-1]}." if v.x else f"Nothing has to be subtracted. The answer is {v.out[-1]}."), sums(memory["nums"], v.tree, None, {j: "good" for j in range(v.x, v.y + 1)}, v.out), \
        ask(f"The first {v.y + 1} numbers sum up to {whole}, the first {v.x} to {before}. What is the sum of {the(v.x, v.y)}?", v.out[-1], (whole + before, "The first ones are not wanted, so subtract them."), (whole, f"The places before {v.x} are still in it.")) if v.x and before else None


def sum_done(e):
    v = e.b
    return "All operations are done. Nobody ever had to go through the whole array.", sums(memory["nums"], v.tree, None, None, e.result)


EIGHT = [2, 1, 4, 3, 5, 1, 2, 6]


def built(nums):
    tree = [0] * (len(nums) + 1)
    for i in range(1, len(nums) + 1):
        tree[i] = sum(nums[i - low_bit(i):i])
    return tree


def forest(tones=None, on=None, **values):
    return board(grid("nums", EIGHT, "nums", cols=range(8), tones=on), fenwick(built(EIGHT), 8, tones), **values)


explain(
    "Range Sum Query Mutable", "board", ("run", "add", "prefix"),
    plain="An array changes all the time, and in between somebody asks for the sum of a range.",
    slow="Adding up the range each time: up to 100,000 additions for each of 100,000 questions, so 10 billion.",
    idea="Prepare sums of 1, 2, 4, 8 … neighbours. The first k numbers can always be put together from a few of these boxes, at most 17. And each number is in only a few boxes, so a change is quick as well. This is called a Fenwick tree.",
    recipe=dict(keep="tree[i] is the sum of the last (lowest bit of i) numbers up to place i, counted from 1.", start="All 0. Then add every number.", step="Change: i += lowest bit, from box to box. Sum: i -= lowest bit, from box to box.",
                why="Every step removes or carries a bit of i. A number up to 100,000 has only 17 bits.", answer="Sum of the first r + 1, minus the sum of the first l."),
    time="O(log n) for each operation", space="O(n)", legend=NODE,
    why=intro("Sums of different sizes.",
              ("With all prefix sums prepared, a question would take one step. But then a change at place 0 would alter all of them. We need something in between.", forest()),
              ("The boxes: the lowest row sums up single places, the next one two, then four, then all eight. Only every second box of each size is kept, the others are never needed.", forest({8: "a", 4: "a", 2: "a", 1: "a"})),
              ("The sum of the first 7? 4 + 2 + 1 places: 10 + 6 + 2 = 18. In binary, 7 is 111. Each 1 stands for one box.", forest({4: "a", 6: "a", 7: "a"}, {k: "base" for k in range(7)}, sum="10 + 6 + 2 = 18"),
               ask("Which boxes make up the first 6?", "one of 4 and one of 2", ("six single ones", "Only every second place has a box of its own."), ("one of 8 minus one of 2", "There is no such box at the end, and it is not needed."))),
              ("And if place 4 changes? Only the boxes above it change: the one for place 4, the one for 4 and 5, and the one for all. Three instead of eight.", forest({5: "now", 6: "now", 8: "now"}, {4: "now"})),
              label="The key insight"),
    notes={"cpp": "i & -i is the lowest 1 of i in binary: 6 is 110, so it gives 2. That is the size of box number 6.", "java": "i & -i is the lowest 1 of i in binary: 6 is 110, so it gives 2. That is the size of box number 6.", "python": "i & -i is the lowest 1 of i in binary: 6 is 110, so it gives 2. That is the size of box number 6."},
    blocks={
        "start": text("Empty boxes", "The boxes are counted from 1, because 0 has no lowest bit."),
        "add": text("Add to all boxes above", "From the smallest box that covers the place to the largest. i += i & -i leads to the next one."),
        "prefix": text("The sum of the first few", "Puts the boxes together from right to left. i -= i & -i leads to the box before it."),
        "build": text("Fill in the numbers", "Every number is added like a change."),
        "set": text("A change", "Only the difference between new and old is added."),
        "sum": text("A question", "The first r + 1 numbers, minus those before l."),
        "done": text("All answers", "In the order of the questions."),
        "io": text("Read the input", "Reads the array and the operations."),
    },
    frames={"start": sum_start, "add": sum_add, "prefix": sum_prefix, "build": lambda e: MERGE, "set>": sum_set_open, "set": lambda e: MERGE, "sum>": sum_sum_open, "sum": sum_sum, "done": sum_done},
    cases=[
        case("Example", "Ask, change, ask again.", [1, 3, 5], ["sum 0 2", "set 1 2", "sum 0 2"]),
        case("Eight numbers", "Watch how few boxes are touched each time.", EIGHT, ["sum 2 6", "set 4 1", "sum 2 6"]),
        case("One number", "The smallest tree of all.", [7], ["sum 0 0", "set 0 -2", "sum 0 0"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Count of Smaller Numbers After Self
# ═════════════════════════════════════════════════════════════════════════════

def tally(v, i, tones=None, marks=None, on=None, **values):
    order = memory["order"]
    n = len(v.nums)
    seen = {k: "out" for k in range(i + 1, n)} if i is not None else {}
    counts = [0] * len(order)
    for x in memory["seen"]:
        counts[order.index(x)] += 1
    return board(grid("nums", [v.nums, [v.out[k] if k in memory["done"] else None for k in range(n)]], None, cols=range(n), heads=["nums", "smaller"], tones={**{(0, k): t for k, t in seen.items()}, **({(0, i): "now"} if i is not None else {}), **{k: t for k, t in (on or {}).items()}}),
                 grid("order", [order, counts], None, heads=["value", "seen"], tones=marks), fenwick(v.tree, len(order), tones, "the tree over the row “seen”"), **values)


def after_ranks(e):
    v = e.a
    order = sorted(set(v.nums))
    memory.clear()
    memory.update(order=order, seen=[], done=set(), nums=v.nums)
    blank = type("V", (), dict(nums=v.nums, out=[0] * len(v.nums), tree=[0] * (len(order) + 1)))
    return "Write down all different values in order, and below each how often we have seen it. Then “how many smaller ones?” becomes “what is the sum to the left of this value?”", tally(blank, None)


def after_count(e):
    v = e.a
    if v.i in memory["done"] or v.k > 0:
        return MERGE
    memory["done"].add(v.i)
    path, k = [], v.rank
    while k > 0:
        path.append(k)
        k -= low_bit(k)
    x = v.nums[v.i]
    marks = {(r, c): "base" for c in range(v.rank) for r in (0, 1)}
    marks[0, v.rank] = "now"
    first = len(memory["seen"]) == 0
    if first:
        said = f"Begin at the right end: nothing stands to the right of {x}. So the count is 0."
    elif not v.rank:
        said = f"{x} is the smallest value of all. Nothing can be smaller: 0."
    else:
        said = f"{x}: how many smaller ones have we seen? The sum over all values left of {x}: {' + '.join(str(v.tree[p]) for p in path) + ' = ' if len(path) > 1 else ''}{v.out[v.i]}."
    return (said, tally(v, v.i, {p: "a" for p in path}, marks, {(1, v.i): "good"}),
            ask(f"To the right of {x} stand {names(memory['seen'][::-1])}. How many are smaller?", v.out[v.i], (sum(q <= x for q in memory["seen"]), "Equal ones do not count."), (len(memory["seen"]), "Not all of them are smaller."), (v.out[v.i] + 1, "Count again.")) if len(memory["seen"]) > 1 else None)


def after_add(e):
    v = e.a
    size = len(memory["order"])
    if v.k <= size or len(memory["seen"]) == len(v.nums) - v.i:
        return MERGE
    x = v.nums[v.i]
    memory["seen"].append(x)
    path, k = [], v.rank + 1
    while k <= size:
        path.append(k)
        k += low_bit(k)
    return f"Now we have seen {x}. Add 1 to its place: {'1 box' if len(path) == 1 else f'{len(path)} boxes'} of the tree {'changes' if len(path) == 1 else 'change'}.", tally(v, v.i, {p: "now" for p in path}, {(0, v.rank): "now", (1, v.rank): "now"})


def after_done(e):
    v = e.b
    return f"All numbers have been seen from right to left. The counts: {names(e.result)}.", tally(v, None, None, None, {(1, k): "good" for k in range(len(v.nums))}, answer=" ".join(map(str, e.result)))


def shelf(seen, i, marks=None, **values):
    order = [1, 2, 5, 6]
    nums = [5, 2, 6, 1]
    return board(grid("n", nums, "nums", cols=range(4), tones={**{k: "out" for k in range(i + 1, 4)}, i: "now"}), grid("o", [order, [seen.count(x) for x in order]], "the values in order", heads=["value", "seen"], tones=marks), **values)


explain(
    "Count of Smaller Numbers After Self", "board", "smaller_after",
    plain="For each number: how many of those to its right are smaller?",
    slow="Looking at everything to the right of each number: 5 billion comparisons for 100,000 numbers.",
    idea="Walk from right to left, so that everything seen so far stands to the right. Keep a list of all values in order and note how often each has been seen. The answer is then the sum over all smaller values, and a Fenwick tree gives such sums quickly.",
    recipe=dict(keep="For each value, how often it has been seen, in a Fenwick tree.", start="Nothing seen. The values are numbered by size.", step="Sum up everything left of this value: that is the count. Then add 1 at this value.",
                why="Whatever has been seen stands further right. Whatever is left of the value in the list is smaller. Both together is exactly the question.", answer="The count of each number."),
    time="O(n log n)", space="O(n)", legend={"now": "this number", "a": "read", "base": "smaller values", "good": "the count", "out": "seen already"},
    why=intro("From right to left, sorted by size.",
              ("5, 2, 6, 1. For the 5, two smaller ones stand further right: 2 and 1. We want that for every number, without looking at each pair.", shelf([], 0)),
              ("Walk from the right. When it is the turn of the 5, we have seen 1, 6 and 2. Tick them off in a list of all values.", shelf([1, 6, 2], 0, {(1, 0): "a", (1, 1): "a", (1, 3): "a"})),
              ("Now the answer can be read off: everything left of the 5 is smaller. 1 + 1 = 2.", shelf([1, 6, 2], 0, {(0, 0): "base", (1, 0): "base", (0, 1): "base", (1, 1): "base", (0, 2): "now"}, sum="1 + 1 = 2"),
               ask("Why walk from right to left?", "then all that was seen stands to the right", ("because the largest stands on the left", "The numbers are in any order."), ("it makes no difference", "From the left, we would have seen those before, not those after."))),
              ("Adding 1 and summing up a beginning, again and again: that is what a Fenwick tree is made for. Each takes at most 17 steps.", shelf([1, 6, 2, 5], 0, {(0, 2): "now", (1, 2): "now"})),
              label="The key insight"),
    notes={"cpp": "lower_bound finds the rank of a number by binary search in the sorted list.", "java": "binarySearch finds the rank of a number in the sorted list.", "python": "The dict gives the rank of a number at once."},
    blocks={
        "ranks": text("Number the values by size", "Only the order matters, not how large the numbers are. So 100,000 places are enough."),
        "start": text("Nothing seen yet", "The walk begins at the right end."),
        "count": text("How many smaller ones?", "The sum of all boxes in front of this rank."),
        "add": text("Now it has been seen", "Adds 1 to every box that covers this rank."),
        "done": text("All counts", "One for each number."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"ranks": after_ranks, "start": lambda e: MERGE, "count": after_count, "add": after_add, "done": after_done},
    cases=[
        case("Example", "Two, one, one, zero.", [5, 2, 6, 1]),
        case("Equal numbers", "Equal is not smaller.", [3, 1, 3, 2, 1, 2]),
        case("Falling", "Everything to the right is smaller.", [4, 3, 2, 1]),
        case("One number", "Nothing stands to its right.", [8]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Range Minimum with Updates
# ═════════════════════════════════════════════════════════════════════════════

def cover(i, size):
    """The places that node i stands for."""
    level = i.bit_length() - 1
    wide = size >> level
    first = (i - (1 << level)) * wide
    return first, first + wide - 1


def crown(tree, size, tones=None, name="tree", title="the tree: each box is the smallest of the two below it"):
    levels = size.bit_length()
    rows = [[NO] * size for _ in range(levels)]
    wide, colours = {}, {}
    for i in range(1, 2 * size):
        r = i.bit_length() - 1
        c, end = cover(i, size)
        rows[r][c] = tree[i]
        wide[r, c] = end - c + 1
        if tones and i in tones:
            colours[r, c] = tones[i]
    return grid(name, rows, title, cols=range(size), tones=colours, wide=wide)


def least(v, tones=None, **values):
    slots = memory["slots"]
    out = v.out
    return board(crown(v.tree, v.size, tones), grid("out", [*out, *[None] * (slots - len(out))], "the answers"), **values)


def least_start(e):
    if not hasattr(e.a, "out"):
        return MERGE
    v = e.a
    memory.clear()
    memory.update(slots=max(1, sum(op == "min" for op, *_ in v.ops)), op=-1)
    empty = v.size - len(v.nums)
    shown = type("V", (), dict(tree=[None] * v.size + v.tree[v.size:], size=v.size, out=[]))
    return "The numbers stand in the lowest row. Above them, a tree grows: each box will know the smallest number below it." + (f" The number of places is filled up to {v.size}, and ∞ never is the smallest." if empty else ""), least(shown)


def least_build(e):
    v = e.a
    if not hasattr(v, "i") or memory.get("built") == v.i:
        return MERGE
    memory["built"] = v.i
    i = v.i
    a, b = v.tree[2 * i], v.tree[2 * i + 1]
    lo, hi = cover(i, v.size)
    shown = type("V", (), dict(tree=[x if k >= i else None for k, x in enumerate(v.tree)], size=v.size, out=[]))
    return f"The box over {the(lo, hi)}: the smaller one of {'∞' if a == INF else a} and {'∞' if b == INF else b} is {'∞' if v.tree[i] == INF else v.tree[i]}." + (" The top box knows the smallest of all." if i == 1 else ""), least(shown, {i: "now", 2 * i: "a", 2 * i + 1: "a"})


def least_set(e):
    v = e.a
    if not hasattr(v, "i") or v.op != "set" or memory.get("set") == (v.x, v.y, len(v.out)):
        return MERGE
    memory["set"] = v.x, v.y, len(v.out)
    return f"set {v.x} {v.y}: change the number at place {v.x}. Only the boxes above it can be affected. All others do not contain this place.", least(v, {v.x + v.size: "now"})


def least_climb(e):
    v = e.a
    i = v.i
    if i == e.b.i:
        return MERGE
    a, b = v.tree[2 * i], v.tree[2 * i + 1]
    old = e.b.tree[i]
    return (f"One up: the smaller one of {'∞' if a == INF else a} and {'∞' if b == INF else b} is {v.tree[i]}. " + (f"Before, it was {old}." if old != v.tree[i] else "Nothing changes here."), least(v, {i: "now", 2 * i: "a", 2 * i + 1: "a"}),
            ask(f"Below this box stand {'∞' if a == INF else a} and {'∞' if b == INF else b}. What does it hold?", v.tree[i], (max(a, b) if max(a, b) != INF else "∞", "The smaller one counts."), (old if old not in (v.tree[i], max(a, b)) else f"{a} + {b}", "It has to be worked out anew from the two below.")) if a != b and i > 1 else None)


def asked(v):
    return {v.size + k: "b" for k in range(v.x, v.y + 1)}


def least_query(e):
    v = e.a
    key = "query", v.x, v.y, len(v.out)
    if memory.get("query") == key:
        return MERGE
    memory["query"] = key
    memory["taken"] = []
    return f"min {v.x} {v.y}: which boxes cover exactly {the(v.x, v.y)}? As few and as large as possible. Begin at the bottom with both borders and go up.", least(v, asked(v), best="none yet")


def least_side(side):
    def frame(e):
        v, b = e.a, e.b
        node = b.left if side == "left" else v.right
        if (v.left == b.left) if side == "left" else (v.right == b.right):
            return MERGE
        memory["taken"].append(node)
        lo, hi = cover(node, v.size)
        x = v.tree[node]
        outside = lo - 1 if side == "left" else hi + 1
        why = f"One level up, its box would also contain place {outside}, which is not asked for. So take this one: " if node > 1 else "It covers all places, so one look is enough: "
        return (f"{'Left' if side == 'left' else 'Right'} border, the box over {the(lo, hi)}. {why}{x}." + (f" The smallest so far is {v.best}." if len(memory["taken"]) > 1 else ""), least(v, {**asked(v), **{k: "a" for k in memory["taken"]}, node: "now"}, best=v.best))
    return frame


def least_answer(e):
    v = e.a
    parts = [v.tree[k] for k in memory["taken"]]
    return f"The range is covered by {'1 box' if len(parts) == 1 else f'{len(parts)} boxes'}: {names(parts)}. The smallest is {v.out[-1]}.", least(v, {**asked(v), **{k: "good" for k in memory["taken"]}})


def least_done(e):
    return "All operations are done.", least(e.b)


FIVE = [4, 2, 7, 1, 5, 3, 8, 6]


def peak(tones=None, **values):
    tree = [0] * 8 + FIVE
    for i in range(7, 0, -1):
        tree[i] = min(tree[2 * i], tree[2 * i + 1])
    return board(crown(tree, 8, tones, "t"), **values)


explain(
    "Range Minimum with Updates", "board", "run",
    plain="An array changes all the time, and in between somebody asks for the smallest number of a range.",
    slow="Looking through the range each time: up to 100,000 numbers for each of 100,000 questions, so 10 billion.",
    idea="Like a knockout tournament: neighbours play against each other, the smaller one goes up, until one is left on top. A range can be put together from a few boxes of this tree. And if one number changes, only its own way to the top has to be played again.",
    recipe=dict(keep="A tree in which each box holds the smallest number of its range.", start="The numbers in the lowest row, then upwards.", step="Change: play the way to the top again. Question: collect the boxes at both borders, level by level.",
                why="On each level at most two boxes are needed, one on the left and one on the right. There are only 18 levels.", answer="The smallest number among the collected boxes."),
    time="O(log n) for each operation", space="O(n)", legend=NODE,
    why=intro("A tournament of numbers.",
              ("Eight numbers in the lowest row. The smaller one of two neighbours goes up. On top stands the smallest of all: 1.", peak({1: "good", 2: "a", 5: "a", 11: "a"})),
              ("The smallest of places 1 to 6? No need to look at six numbers. These four boxes cover exactly this range: 2, 1, 3 and 8.", peak({9: "a", 5: "a", 6: "a", 14: "a"}),
               ask("Which boxes cover exactly the places 0 to 5?", "one of 4 and one of 2", ("the top box", "It contains places 6 and 7, too."), ("six single ones", "That works, but two boxes are enough."))),
              ("And if the 1 at place 3 becomes a 9? Then only the boxes above place 3 have to be worked out again: three of them, not seven.", peak({11: "now", 5: "now", 2: "now", 1: "now"})),
              label="The key insight"),
    notes={"cpp": "The two children of box i are 2 * i and 2 * i + 1. So no pointers are needed.", "java": "The two children of box i are 2 * i and 2 * i + 1. So no pointers are needed.", "python": "The two children of box i are 2 * i and 2 * i + 1. So no pointers are needed."},
    blocks={
        "start": text("The lowest row", "The number of places is rounded up to a power of two, so that the tree is even. Empty places hold ∞."),
        "build": text("Grow upwards", "Each box takes the smaller one of its two children."),
        "set": text("A change", "Writes the new number into the lowest row."),
        "climb": text("Up to the top", "Every box above is worked out again."),
        "query": text("A question", "Both borders begin in the lowest row. right stands one place behind the range."),
        "left": text("The left border", "An odd box is a right child: its parent reaches out of the range on the left. So take the box itself, and go one to the right."),
        "right": text("The right border", "The same on the other side."),
        "up": text("One level up", "Half the number is the parent."),
        "answer": text("The answer", "The smallest number of all boxes that were taken."),
        "done": text("All answers", "In the order of the questions."),
        "io": text("Read the input", "Reads the array and the operations."),
    },
    frames={"start": least_start, "build": least_build, "set": least_set, "climb": least_climb, "query": least_query, "left": least_side("left"), "right": least_side("right"), "up": lambda e: MERGE, "answer": least_answer, "done": least_done},
    cases=[
        case("Example", "Ask, change, ask again.", [4, 2, 7, 1], ["min 0 2", "set 1 9", "min 0 2", "min 0 3"]),
        case("Eight numbers", "Four boxes instead of six numbers.", FIVE, ["min 1 6", "set 3 9", "min 1 6"]),
        case("Six numbers", "The tree is filled up with ∞.", [5, 3, 8, 6, 2, 7], ["min 2 5", "min 5 5"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Range Add and Range Maximum
# ═════════════════════════════════════════════════════════════════════════════

def lay(n):
    """{node: (level, low, high)} of the recursive tree over n places."""
    out = {}

    def go(node, level, low, high):
        out[node] = level, low, high
        if low < high:
            mid = (low + high) // 2
            go(2 * node, level + 1, low, mid)
            go(2 * node + 1, level + 1, mid + 1, high)

    go(1, 0, 0, n - 1)
    return out


def canopy(best, extra, n, tones=None, hidden=(), name="tree", title="the tree: the largest number below, and in brackets what still has to be added below"):
    nodes = lay(n)
    deep = max(level for level, _, _ in nodes.values()) + 1
    rows = [[NO] * n for _ in range(deep)]
    wide, colours = {}, {}
    for node, (r, lo, hi) in nodes.items():
        x = extra[node]
        rows[r][lo] = None if node in hidden else f"{best[node]} ({'+' if x > 0 else ''}{x})" if x and lo < hi else best[node]
        wide[r, lo] = hi - lo + 1
        if tones and node in tones:
            colours[r, lo] = tones[node]
    return grid(name, rows, title, cols=range(n), tones=colours, wide=wide)


def high(e, tones=None, hidden=(), path=True, **values):
    v = e.a
    calls = {c.node: "a" for c in e.calls if hasattr(c, "node")} if path else {}
    if "op" in memory and memory["op"]:
        values = {"operation": memory["op"], **values}
    real = memory["real"]
    wanted = memory.get("range")
    n = memory["n"]
    return board(canopy(v.best, v.extra, n, {**calls, **(tones or {})}, hidden),
                 grid("real", real, "nums as it really is now (only to look at, the program does not keep it)", cols=range(n), tones={k: "b" for k in range(wanted[0], wanted[1] + 1)} if wanted else {}), **values)


def high_plant(e):
    v = e.a
    if v.node == 1 and memory.get("n") is None or v.node == 1 and v.low == 0 and memory.get("list") != v.nums:
        memory.clear()
        memory.update(n=len(v.nums), real=list(v.nums), list=list(v.nums), op=None, made=set())
    return MERGE


def high_leaf(e):
    if e.returned:
        memory["made"].add(e.a.node)
        if memory["n"] == 1:
            return "There is only one number, so the tree is a single box.", high(e, {1: "now"}, (), False)
    return MERGE


def high_build(e):
    v = e.a
    node = v.node
    memory["made"].add(node)
    a, b = v.best[2 * node], v.best[2 * node + 1]
    hidden = set(lay(memory["n"])) - memory["made"]
    return f"The box over {the(v.low, v.high)}: the larger one of {a} and {b} is {v.best[node]}." + (" The tree is finished." if node == 1 else ""), high(e, {node: "now", 2 * node: "a", 2 * node + 1: "a"}, hidden, False)


def high_begin(e, what):
    """Sets up an operation when its first call begins."""
    v = e.a
    if v.node == 1:
        memory["range"] = v.l, v.r
        memory["op"] = f"{what} {v.l} {v.r}" + (f" {v.v}" if what == "add" else "")
        memory["seen"] = []
        memory["say"] = True
        if what == "add":
            for k in range(v.l, v.r + 1):
                memory["real"][k] += v.v
    return MERGE


def lead():
    return memory["op"] + ": begin at the top. " if memory.pop("say", False) else ""


def add_cover(e):
    if not e.returned:
        return MERGE
    v = e.a
    if v.low == v.high:
        said = f"Place {v.low} is in the range. {e.b.best[v.node]} + {v.v} = {v.best[v.node]}." if v.v >= 0 else f"Place {v.low} is in the range. {e.b.best[v.node]} - {-v.v} = {v.best[v.node]}."
        return lead() + said, high(e, {v.node: "now"})
    return (lead() + f"{the(v.low, v.high, True)} are completely in the range. Every number below grows by {v.v}, so the largest one, too: {v.best[v.node]}. Do not go down! Only note in brackets: {'+' if v.v > 0 else ''}{v.extra[v.node]} for all below.", high(e, {v.node: "now"}),
            ask(f"All of {the(v.low, v.high)} get {'+' if v.v > 0 else ''}{v.v}. What happens to their largest number, {e.b.best[v.node]}?", f"it becomes {v.best[v.node]}", ("we must look at all of them again", "Everybody grows by the same amount, so the largest one stays the largest."), ("nothing", "It grows as well.")))


def add_parts(e):
    v = e.a
    return lead() + f"{the(v.low, v.high, True)} are only partly in the range {v.l} to {v.r}. So go down to those children that have a share in it.", high(e, {v.node: "now"})


def add_again(e):
    v = e.a
    node = v.node
    a, b, x = v.best[2 * node], v.best[2 * node + 1], v.extra[node]
    return f"Back at {the(v.low, v.high)}: something below has changed. The larger one of {a} and {b}" + (f", plus the {x} noted here," if x else "") + f" is {v.best[node]}.", high(e, {node: "now", 2 * node: "a", 2 * node + 1: "a"})


def max_whole(e):
    if not e.returned:
        return MERGE
    v = e.a
    return lead() + f"{the(v.low, v.high, True)} {'is' if v.low == v.high else 'are completely'} in the range. The box knows the answer for {'it' if v.low == v.high else 'them'}: {e.result}.", high(e, {v.node: "now"})


def max_ask(e):
    v = e.a
    both = v.l <= (v.low + v.high) // 2 < v.r
    return lead() + f"{the(v.low, v.high, True)} are only partly in the range {v.l} to {v.r}. " + ("Ask both children." if both else "Only one child has a share in it, so ask that one."), high(e, {v.node: "now"})


def max_plus(e):
    v = e.a
    x = v.extra[v.node]
    said = f"The largest from below is {v.out}. " + (f"But here stands a note: {'+' if x > 0 else ''}{x} for everybody below, and those below do not know about it. So {e.result}." if x else "No note stands here, so nothing is added.")
    top = v.node == 1
    return (said + (f" That is the answer: {e.result}." if top else ""), high(e, {v.node: "good" if top else "now"}),
            ask(f"From below comes {v.out}. Here stands the note {'+' if x > 0 else ''}{x}. What is the largest number?", e.result, (v.out, "The note was never passed on to those below.")) if x else None)


TREES = [1, 2, 3, 4]


def grown(best, extra, real, tones=None, on=None, **values):
    return board(canopy(best, extra, 4, tones, (), "t", "the largest number below, and in brackets what still has to be added below"), grid("r", real, "nums as it really is", cols=range(4), tones=on), **values)


explain(
    "Range Add and Range Maximum", "board", ("build", "add", "largest"), watch=("nums", "best", "extra"),
    plain="A whole range grows by v at once, and in between somebody asks for the largest number of a range.",
    slow="Changing every number of the range: up to 100,000 for each of 100,000 operations, so 10 billion.",
    idea="Be lazy. If a whole box of the tree grows by v, then its largest number simply grows by v, too. Do not tell anybody below, only leave a note at the box: + v for everybody below. Whoever comes up from below later reads the note and adds it.",
    recipe=dict(keep="For each box: its largest number, and a note for all below it.", start="The tree of the largest numbers, and no notes.", step="Is the box completely in the range? Then change the box and its note. Otherwise go down, and on the way back work it out again.",
                why="The largest number of a box already contains its own note. Only the notes above it are missing, and those are added on the way back up.", answer="What arrives at the top."),
    time="O(log n) for each operation", space="O(n)", legend=NODE | {"a": "on the way, or read now", "now": "looked at now"},
    why=intro("Leave a note instead of doing the work.",
              ("1, 2, 3 and 4, with the largest numbers above them. Now add 5 to places 0 and 1.", grown([0, 4, 2, 4, 1, 2, 3, 4], [0] * 8, TREES, None, {0: "b", 1: "b"})),
              ("Both places lie under one box. Its largest number was 2, now it is 7. The boxes below are not touched. They still say 1 and 2, but the note (+5) tells the truth.", grown([0, 7, 7, 4, 1, 2, 3, 4], [0, 0, 5, 0, 0, 0, 0, 0], [6, 7, 3, 4], {2: "now", 1: "now"}, {0: "b", 1: "b"})),
              ("Now somebody asks for place 0 alone. Its box says 1. On the way back up, we pass the note: 1 + 5 = 6. Right!", grown([0, 7, 7, 4, 1, 2, 3, 4], [0, 0, 5, 0, 0, 0, 0, 0], [6, 7, 3, 4], {4: "a", 2: "now"}, {0: "b"}),
               ask("With 100,000 numbers, + 1 for all of them. How many boxes change?", "only the top one", ("all of them", "The note at the top says it for everybody."), ("the 100,000 in the lowest row", "Nobody tells them. The note is enough."))),
              label="The key insight"),
    notes={"cpp": "4 · n boxes are always enough for a tree over n places.", "java": "4 · n boxes are always enough for a tree over n places.", "python": "4 · n boxes are always enough for a tree over n places. A comparison by hand is faster than max here."},
    blocks={
        "leaf": text("A single place", "Its largest number is the number itself."),
        "build": text("Grow upwards", "First both children, then the larger one of the two."),
        "cover": text("Completely in the range?", "Then change the box and leave a note for all below it. No need to go down.", None, "Going down to every single number would take up to 100,000 steps."),
        "parts": text("Only partly?", "Go down to the children that have a share in the range."),
        "again": text("On the way back", "Something below has changed, so work it out again. The own note still counts."),
        "whole": text("Completely in the range?", "The box knows the answer. Its own note is already in it."),
        "ask": text("Only partly?", "Ask the children that have a share, and take the larger answer."),
        "plus": text("Add the note", "Those below do not know about it."),
        "io": text("Read the input", "Builds the tree and carries out the operations."),
    },
    frames={"leaf>": high_plant, "leaf": high_leaf, "build": high_build, "cover>": lambda e: high_begin(e, "add"), "cover": add_cover, "parts>": add_parts, "parts": lambda e: MERGE, "again": add_again,
            "whole>": lambda e: high_begin(e, "max"), "whole": max_whole, "ask>": max_ask, "ask": lambda e: MERGE, "plus": max_plus},
    cases=[
        case("Example", "Places 0 and 1 get a note.", TREES, ["max 0 3", "add 0 1 5", "max 0 3", "max 2 3"]),
        case("Reading a note", "The number below the note is out of date, and still the answer is right.", [3, 1, 4, 2], ["add 0 3 10", "max 1 1"]),
        case("Over the middle", "The range lies in both halves.", [2, 6, 1, 5, 3], ["add 1 3 -4", "max 0 4"]),
        case("One number", "The tree is a single box.", [5], ["add 0 0 7", "max 0 0"]),
    ])
