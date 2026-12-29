"""Tables of doubled steps: prepared once, then every question takes a few looks."""
from board import NO, ask, board, graph, grid, intro
from engine import MERGE, case, explain, text
from graph_draw import memory, names
from range_trees import the

# ═════════════════════════════════════════════════════════════════════════════
# Static Range Minimum Query
# ═════════════════════════════════════════════════════════════════════════════

def levels(n):
    out, half = 1, 1
    while 2 * half <= n:
        out, half = out + 1, half * 2
    return out


def chart(nums, table, out=(), tones=None, on=None, **values):
    n = len(nums)
    rows = [[*(table[k] if k < len(table) else [None] * (n - 2 ** k + 1)), *[NO] * (2 ** k - 1)] for k in range(levels(n))]
    slots = memory["slots"]
    return board(grid("nums", nums, "nums", cols=range(n), tones=on), grid("t", rows, "the table: the smallest of 1, 2, 4 … numbers from this place on", cols=range(n), heads=[str(2 ** k) for k in range(len(rows))], tones=tones),
                 grid("out", [*out, *[None] * (slots - len(out))], "the answers"), **values)


def rmq_start(e):
    v = e.a
    memory.clear()
    memory["slots"] = len(v.queries)
    return "The first row holds the numbers themselves: the smallest of one number. Every further row doubles the length.", chart(v.nums, v.table)


def rmq_double(e):
    v, b = e.a, e.b
    if len(v.table) == len(b.table):
        return MERGE
    k = len(v.table) - 1
    row, half = v.table[k], 2 ** (k - 1)
    up = v.table[k - 1]
    return (f"The smallest of {2 * half} numbers: the smaller one of two halves with {half} each. For place 0: the smaller one of {up[0]} (from 0 on) and {up[half]} (from {half} on) is {row[0]}. The same for every place.", chart(v.nums, v.table, tones={**{(k, c): "now" for c in range(len(row))}, (k - 1, 0): "a", (k - 1, half): "c"}),
            ask(f"The smallest of the {2 * half} numbers from place 0 on: which two boxes of the row above give it?", f"those at 0 and {half}", ("those at 0 and 1" if half > 1 else "those at 0 and 2", "Two halves side by side are needed, without a gap."), ("all of them", "Two are enough.")))


def rmq_level(e):
    v = e.a
    size = v.r - v.l + 1
    p = 2 ** v.k
    return f"The smallest of {the(v.l, v.r)}? That is {'1 number' if size == 1 else f'{size} numbers'}. The largest power of two that fits is {p}, so look into row {p}.", chart(v.nums, v.table, v.out, {(v.k, c): "base" for c in range(len(v.table[v.k]))}, {c: "b" for c in range(v.l, v.r + 1)})


def rmq_answer(e):
    v = e.a
    p = 2 ** v.k
    right = v.r - p + 1
    a, b = v.table[v.k][v.l], v.table[v.k][right]
    lo, hi = range(v.l, v.l + p), range(right, v.r + 1)
    on = {**{c: "a" for c in lo}, **{c: "c" for c in hi}, **{c: "now" for c in lo if c in hi}}
    if right == v.l:
        return f"One box covers exactly this range: {a}.", chart(v.nums, v.table, v.out, {(v.k, v.l): "good"}, on)
    over = v.l + p > right
    return (f"One box from {v.l} on (blue): {a}. One box that ends at {v.r} (orange): {b}. " + ("They overlap (yellow), but that does no harm: the smallest stays the smallest. " if over else "Together they cover the range exactly. ") + f"The smaller one is {v.out[-1]}.", chart(v.nums, v.table, v.out, {(v.k, v.l): "a", (v.k, right): "c"}, on),
            ask("The two boxes overlap. Why is the answer right all the same?", "counting a number twice does not change the smallest", ("because the overlap is subtracted", "Nothing is subtracted. For a sum, that would be necessary."), ("it is only roughly right", "It is exactly right.")) if over else None)


def rmq_done(e):
    v = e.b
    return "Every question was answered with two looks into the table, no matter how long the range was.", chart(v.nums, v.table, e.result)


ROW = [5, 2, 4, 7, 1, 6]


def two(a, b, **values):
    memory["slots"] = 1
    on = {**{c: "a" for c in a}, **{c: "c" for c in b}, **{c: "now" for c in a if c in b}}
    return board(grid("n", ROW, "nums", cols=range(6), tones=on), **values)


explain(
    "Static Range Minimum Query", "board", "smallest",
    plain="An array that never changes, and very many questions: what is the smallest number between place l and place r?",
    slow="Looking through each range: up to 100,000 numbers for each of 100,000 questions, so 10 billion.",
    idea="For the smallest number it does no harm to look at a number twice. So any range can be covered by TWO overlapping ranges whose length is a power of two. Prepare the answers for all of these: 1, 2, 4, 8 … numbers from every place on.",
    recipe=dict(keep="table[k][i]: the smallest of the 2^k numbers from place i on.", start="Row 0 is the array itself.", step="Row k: the smaller one of two boxes of the row above, half the length apart.",
                why="The largest power of two that fits is more than half of the range. So two of them always cover it.", answer="The smaller one of the two boxes."),
    time="O(n log n) to prepare, O(1) for each question", space="O(n log n)", legend={"now": "worked out now, or in both", "a": "the first half", "c": "the second half", "b": "the range asked for", "base": "the row we need", "good": "the answer"},
    why=intro("Overlapping is allowed.",
              ("What is the smallest of places 0 to 4? Five numbers. Preparing the answer for every possible range would take 5 billion boxes for 100,000 numbers.", two(range(5), ())),
              ("But two ranges of 4 are enough: 0 to 3, and 1 to 4. Their smallest numbers are 2 and 1, so the answer is 1. The places in the middle are looked at twice, and nobody cares.", two(range(4), range(1, 5)),
               ask("Would that work for the SUM of a range, too?", "no, the overlap would count twice", ("yes, in the same way", "2 + 2 is not 2, but the smaller one of 2 and 2 is 2."))),
              ("So we only need ranges whose length is a power of two: 1, 2, 4, 8 … There are at most 17 lengths, and for each one 100,000 places to begin at.", two(range(4), ())),
              label="The key insight"),
    notes={"cpp": "31 - __builtin_clz(x) is the place of the highest 1 in x: the largest power of two that fits.", "java": "31 - numberOfLeadingZeros(x) is the place of the highest 1 in x: the largest power of two that fits.", "python": "bit_length() - 1 is the place of the highest 1: the largest power of two that fits."},
    blocks={
        "start": text("Row 0", "The smallest of one number is the number itself."),
        "double": text("Twice the length", "Each new box is the smaller one of two boxes above, which stand half the length apart."),
        "level": text("Which row?", "The largest power of two that is not longer than the range."),
        "answer": text("Two looks", "One box at the left end of the range, one at the right end."),
        "done": text("All answers", "One for each question."),
        "io": text("Read the input", "Reads the array and the questions."),
    },
    frames={"start": rmq_start, "double": rmq_double, "level": rmq_level, "answer": rmq_answer, "done": rmq_done},
    cases=[
        case("Example", "Three questions of different length.", [5, 2, 4, 7, 1], [(0, 2), (2, 3), (0, 4)]),
        case("Eight numbers", "The whole array is one box.", [6, 3, 8, 5, 9, 4, 7, 2], [(0, 7), (1, 6), (2, 4)]),
        case("One number", "The table has a single row.", [4], [(0, 0)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# LCA Queries on a Rooted Tree
# ═════════════════════════════════════════════════════════════════════════════

def plant(parent):
    """Lays out the tree: children side by side below their parent."""
    n = len(parent)
    kids = {x: [y for y in range(1, n) if parent[y] == x] for x in range(n)}
    spots, leaf = {}, [0]

    def go(x, level):
        xs = [go(y, level + 1) for y in kids[x]]
        if xs:
            place = (xs[0] + xs[-1]) / 2
        else:
            place = leaf[0]
            leaf[0] += 1
        spots[x] = place, level
        return place

    go(0, 0)
    wide, deep = max(1, leaf[0] - 1), max(1, max(y for _, y in spots.values()))
    return dict(nodes=[(.06 + .88 * spots[x][0] / wide if leaf[0] > 1 else .5, spots[x][1] / deep, x) for x in range(n)], edges=[(parent[x], x, None) for x in range(1, n)], height=48 + 40 * deep, parent=parent)


def climb(up, tones=None, path=(), subs=None, out=(), marks=None, **values):
    m = memory
    n = len(m["parent"])
    way = {}
    for a, b in path:  # from a up to b
        while a != b:
            assert a, f"{b} is no ancestor"
            way[a - 1] = "a"
            a = m["parent"][a]
    lines = {k: way.get(k) for k in range(n - 1)}
    rows = [[*up[k]] if k < len(up) else [None] * n for k in range(m["rows"])]
    return board(grid("up", rows, "up: where 1, 2, 4 … steps upwards lead", cols=range(n), heads=[f"{2 ** k} up" for k in range(m["rows"])], tones=marks),
                 grid("out", [*out, *[None] * (m["slots"] - len(out))], "the answers"), graph=graph(m["nodes"], m["edges"], tones, lines, subs, m["height"]), **values)


def lca_depth(e):
    v = e.a
    if not hasattr(e.b, "depth"):
        memory.clear()
    if not hasattr(v, "x") or v.x < len(v.parent) - 1 or memory.get("planted"):
        return MERGE
    rows = 1
    while 1 << rows < len(v.parent):
        rows += 1
    memory.clear()
    memory.update(plant(v.parent), rows=rows, slots=len(v.queries), planted=True)
    return "First note for each node how deep it lies: one more than its parent. A parent always has a smaller number, so one walk is enough.", climb([], None, (), {x: f"depth {d}" for x, d in enumerate(v.depth)})


def lca_double(e):
    v = e.a
    size = len(v.up)
    if size == memory.get("size"):
        return MERGE
    memory["size"] = size
    if size == 1:
        return "The first row of the table: one step up leads to the parent. The root stays where it is.", climb(v.up, None, (), None, (), {(0, c): "now" for c in range(len(v.parent))})
    k = size - 1
    x = max(range(len(v.parent)), key=lambda y: v.depth[y])
    half = v.up[k - 1][x]
    shots = []
    if k == 1:
        shots.append(("The first row of the table: one step up leads to the parent. The root stays where it is.", climb(v.up[:1], None, (), None, (), {(0, c): "now" for c in range(len(v.parent))})))
    shots.append((f"{2 ** k} steps are {'1 step' if k == 1 else f'{2 ** (k - 1)} steps'}, and then {2 ** (k - 1)} more. From node {x}: first to {half}, from there to {v.up[k][x]}. So the row above is all we need.", climb(v.up, {x: "now", half: "a", v.up[k][x]: "good"} if v.up[k][x] != half else {x: "now", half: "a"}, [(x, v.up[k][x])], None, (), {**{(k, c): "now" for c in range(len(v.parent))}, (k - 1, x): "a", (k - 1, half): "a"})))
    return shots


def lca_deeper(e):
    v = e.a
    memory["ask"] = e.b.a, e.b.b
    da, db = v.depth[v.a], v.depth[v.b]
    said = f"Where do the ways up from {e.b.a} and {e.b.b} meet? "
    if e.b.a == e.b.b:
        said += "They are the same node."
    elif da == db:
        said += f"Both lie at depth {da}."
    else:
        said += f"{v.a} lies deeper ({da}) than {v.b} ({db})."
    return said, climb(v.up, {v.a: "now", v.b: "c"}, (), {v.a: f"depth {da}", v.b: f"depth {db}"}, v.out)


def lca_level(e):
    v, b = e.a, e.b
    if not hasattr(v, "k") or v.a == b.a:
        return MERGE
    k = next((q for q in range(len(v.up)) if v.up[q][b.a] == v.a and v.gap >> q & 1 and (memory.get("lifted", 0) >> q & 1) == 0), 0)
    memory["lifted"] = memory.get("lifted", 0) | 1 << k
    same = v.a == v.b
    if memory["lifted"] == v.gap:
        memory["lifted"] = 0
    steps = 2 ** k
    parts = [2 ** q for q in range(len(v.up)) if v.gap >> q & 1]
    head = f"Lift the deeper one by {v.gap}" + (f" = {' + '.join(map(str, parts))}. " if len(parts) > 1 else ". ")
    return head + f"A jump of {steps}: from {b.a} to {v.a}." + (f" That is {v.b} itself!" if same else ""), climb(v.up, {v.a: "good" if same else "now", **({v.b: "c"} if not same else {})}, [(b.a, v.a)], None, v.out, {(k, b.a): "now"})


def lca_jump(e):
    v, b = e.a, e.b
    if v.a == v.b or not hasattr(v, "row"):
        return MERGE
    k = next((q for q, row in enumerate(v.up) if row == v.row), 0)
    row = v.row
    if (v.a, v.b) != (b.a, b.b):
        return (f"{2 ** k} up: {b.a} leads to {v.a}, {b.b} leads to {v.b}. Different, so they do not meet yet. Jump!", climb(v.up, {v.a: "now", v.b: "c"}, [(b.a, v.a), (b.b, v.b)], None, v.out, {(k, b.a): "now", (k, b.b): "c"}))
    if row[v.a] == row[v.b] and memory.get("tried") != (memory["ask"], len(v.out), k):
        memory["tried"] = memory["ask"], len(v.out), k
        return (f"{2 ** k} up: both would get to {row[v.a]}. That is a common ancestor, but perhaps not the lowest one. So do not jump, try half of it." if k else f"1 up: both get to {row[v.a]}. So do not jump: we stand right below the meeting point.", climb(v.up, {v.a: "now", v.b: "c", row[v.a]: "bad" if k else "a"}, (), None, v.out, {(k, v.a): "bad", (k, v.b): "bad"}),
                ask(f"{2 ** k} up, both nodes get to {row[v.a]}. Why not jump?", "there may be a lower meeting point", ("the jump leads out of the tree", "It leads to a node of the tree."), (f"because {row[v.a]} is no ancestor of both", "It is, but maybe not the lowest one.")) if k else None)
    return MERGE


def lca_answer(e):
    v = e.a
    x = v.out[-1]
    p, q = memory["ask"]
    memory["lifted"] = 0
    said = "A node is an ancestor of itself. " if p == q else f"Both are {x} now, so {x} is an ancestor of the other one. " if v.a == v.b else f"{v.a} and {v.b} are different, but their parent is the same: {x}. "
    return said + f"The lowest common ancestor of {p} and {q} is {x}.", climb(v.up, {**{y: "a" for y in (p, q)}, x: "good"}, [(p, x), (q, x)], None, v.out)


def lca_done(e):
    return f"All questions are answered: {names(e.result)}.", climb(e.b.up, None, (), None, e.result)


LINE = [0, 0, 1, 2, 3, 4, 5, 6]


def pole(tones, steps, links, **values):
    """Eight nodes in a line, to show the jumps."""
    return board(grid("p", list(range(8)), "a chain: 0 is the root, and each node has the one to its left as its parent", tones=tones), links=[(("p", a), ("p", b), t) for a, b, t in links], **({"steps": steps} if steps else {}), **values)


explain(
    "LCA Queries on a Rooted Tree", "board", "meet",
    plain="A family tree and many questions: who is the closest common ancestor of a and b?",
    slow="Going up step by step: up to 100,000 steps for each of 100,000 questions, so 10 billion.",
    idea="Prepare jumps: for each node, where do 1, 2, 4, 8 … steps upwards lead? Then any number of steps takes at most 17 jumps. First bring both nodes to the same depth. Then let both jump at the same time, always as far as possible without meeting.",
    recipe=dict(keep="up[k][x]: the node 2^k steps above x. And the depth of every node.", start="Row 0 holds the parents.", step="Lift the deeper node. Then try the jumps from large to small: jump only if the two would NOT land on the same node.",
                why="Afterwards both stand directly below the meeting point: one more step, and they would meet.", answer="Their parent, or the node itself if they are equal already."),
    time="O(n log n) to prepare, O(log n) for each question", space="O(n log n)", legend={"now": "the first node", "c": "the second node", "a": "the way", "good": "the meeting point", "bad": "too far"},
    why=intro("Jump instead of walking.",
              ("From 7 to 2 there are 5 steps. In a long chain that could be 100,000.", pole({7: "now", 2: "good"}, "5", [(7, 6, "a"), (6, 5, "a"), (5, 4, "a"), (4, 3, "a"), (3, 2, "a")])),
              ("With prepared jumps of 1, 2 and 4: 5 = 4 + 1. Two jumps instead of five steps. Any number can be put together from powers of two.", pole({7: "now", 3: "a", 2: "good"}, "4 + 1", [(7, 3, "a"), (3, 2, "a")]),
               ask("Which jumps make up 13 steps?", "8 + 4 + 1", ("8 + 5", "There is no jump of 5."), ("6 + 7", "Only powers of two have been prepared."))),
              ("And preparing them is easy: a jump of 4 is a jump of 2, and then another one of 2.", pole({7: "now", 5: "a", 3: "good"}, "2 + 2", [(7, 5, "a"), (5, 3, "a")])),
              label="The key insight"),
    notes={"cpp": "The root is its own parent. So a jump that is too long simply ends at the root.", "java": "The root is its own parent. So a jump that is too long simply ends at the root.", "python": "The root is its own parent. So a jump that is too long simply ends at the root."},
    blocks={
        "depth": text("How deep does each node lie?", "One more than its parent. Parents have smaller numbers, so they come first."),
        "double": text("Prepare the jumps", "Twice as far: jump, and from there jump once more."),
        "deeper": text("Who lies deeper?", "a should be the deeper one, so swap them if necessary."),
        "level": text("To the same depth", "The difference in binary tells which jumps are needed."),
        "jump": text("Up together", "From the largest jump to the smallest. Never onto the same node, because it might be too high."),
        "answer": text("The meeting point", "Equal already, or one step further up."),
        "done": text("All answers", "One for each question."),
        "io": text("Read the input", "Reads the parents and the questions."),
    },
    frames={"depth": lca_depth, "double": lca_double, "deeper": lca_deeper, "level": lca_level, "jump": lca_jump, "answer": lca_answer, "done": lca_done},
    cases=[
        case("Example", "Three questions about six nodes.", [0, 0, 1, 1, 2], [(3, 4), (3, 5), (1, 3)]),
        case("Deep branches", "Now the large jumps pay off.", [0, 1, 2, 3, 1, 5, 6], [(4, 7), (4, 3), (6, 6)]),
        case("Two nodes", "The root is an ancestor of everybody, also of itself.", [0], [(0, 1)]),
    ])
