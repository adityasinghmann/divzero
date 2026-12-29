"""Trees level by level, with a queue."""
from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names
from tree_draw import children, draw, leaf, level_of, plant, walk

LEGEND = {"now": "taken just now", "a": "waiting in the queue", "good": "done"}


def rows_of(e, node=None, out=None, extra=None, tones=None, round_=(), queue_tones=None, **values):
    """The tree, the queue, and the lines written so far."""
    waiting = [n for n in e.a.waiting]
    ids = {n.id: "a" for n in waiting}
    colours = {**{i: "good" for i in memory["told"]}, **ids, **({node.id: "now"} if node else {}), **(tones or {})}
    size = memory["wide"]
    return board(line_up("queue", "queue: the next one is on the left", [n.val for n in waiting], size, {k: (queue_tones or {}).get(k, "a") for k in range(min(size, len(waiting)))}),
                 *([line_up("line", "this level so far", extra, size, {k: "good" for k in range(len(extra))})] if extra is not None else []),
                 graph=draw(colours), **({"out": out} if out is not None else {}), **values)


def widest(root):
    """The longest the queue ever gets."""
    waiting, most = [root], 1
    while waiting:
        node = waiting.pop(0)
        waiting += children(node)
        most = max(most, len(waiting))
    return most


def begin(e):
    plant(e.a.root, wide=max(2, widest(e.a.root)), round=0)
    return f"Put the root, {e.a.root.val}, into the queue. A queue is a line of people: the first one in is the first one out.", rows_of(e, extra=memory.get("line0"), out=memory.get("out0"))


def lines_out(e):
    return [" ".join(map(str, line)) for line in e.a.lines]


def level_frames(name, write, done, line=True):
    """name: how the variable with the finished lines is called. write(e, k): caption and question for a finished level."""
    def picture(e, node=None, **kw):
        out = lines_out(e) if name == "lines" else None
        extra = (list(getattr(e.a, "line", [])) if line else None)
        return rows_of(e, node, out, extra, **({} if name == "lines" else {"seen": " ".join(map(str, e.a.seen)) or "nothing yet"}), **kw)

    def start(e):
        plant(e.a.root, wide=max(2, widest(e.a.root)), round=0)
        return f"Put the root, {e.a.root.val}, into the queue. A queue works like a line of people: first in, first out.", picture(e)

    def level(e):
        v = e.a
        if e.alone or not v.waiting:
            return MERGE
        memory["round"] += 1
        k = memory["round"]
        n = len(v.waiting)
        held = names([x.val for x in v.waiting])
        return (f"Level {k} begins. The queue holds exactly this level: {held}. So take out {plural(n, 'node')} and no more. Whatever joins meanwhile belongs to level {k + 1}.", picture(e),
                ask(f"The queue holds {held} as level {k} begins. How many nodes does this round take out?", n, (n + 1, "Nodes that join during the round belong to the next level."), (n - 1, "Every node in the queue now is on this level.")) if n > 1 else None)

    def take(e):
        v = e.a
        node = v.node
        ks = children(node)
        said = f"Take {node.val} from the front" + (" and write it down. " if name == "lines" else ". ")
        said += f"Its {'children' if len(ks) > 1 else 'child'} {names([c.val for c in ks])} {'join' if len(ks) > 1 else 'joins'} the queue at the back." if ks else "It has no children, so nobody joins."
        shown = picture(e, node)
        memory["told"][node.id] = ""
        q = None
        if ks and len(v.waiting) > len(ks):
            q = ask(f"{node.val} leaves the queue and its {'children' if len(ks) > 1 else 'child'} {names([c.val for c in ks])} {'join' if len(ks) > 1 else 'joins'}. Who is next?", v.waiting[0].val,
                    (ks[0].val, "New ones join at the back. Those who came earlier go first."))
        return said, shown, q

    def written(e):
        said, q = write(e, memory["round"])
        return said, picture(e), q

    def finish(e):
        return done(e), picture(e)

    return {"start": start, "level": level, "take": take, "write": written, "done": finish}


def tiers(tones, queue, title="queue", **values):
    points = [(.5, 0, "A"), (.22, .5, "B"), (.78, .5, "C"), (.06, 1, "D"), (.38, 1, "E"), (.92, 1, "F")]
    return board(line_up("q", title, queue, 4, {k: "a" for k in range(len(queue))}),
                 graph=graph(points, [(0, 1, None), (0, 2, None), (1, 3, None), (1, 4, None), (2, 5, None)], tones, height=150), **values)


def queue_intro(last, note="Why a queue gives the levels in order."):
    return intro(note,
                 ("The next node on this level is a cousin on another branch. There is no link to it! From B you cannot get to C without going back up.", tiers({1: "now", 2: "bad"}, [])),
                 ("So plan ahead. When you visit a node, put its children into a queue. After A, the queue holds B and C: exactly level 2.", tiers({0: "good", 1: "a", 2: "a"}, ["B", "C"])),
                 ("Take B: its children D and E join at the BACK, behind C. Everybody who came earlier goes first, so C is next.",
                  tiers({0: "good", 1: "now", 2: "a", 3: "a", 4: "a"}, ["C", "D", "E"]), ask("The queue holds C, D, E. C has the child F. What does the queue hold after C?", "D, E, F", ("F, D, E", "New ones join at the back."), ("C, D, E, F", "C has been taken out."))),
                 last, label="The key insight")


COUNT = ("When level 2 is finished, the queue holds D, E, F: exactly level 3. So count the queue at the start of each round. That many nodes belong to this level, no matter who joins meanwhile.",
         tiers({0: "good", 1: "good", 2: "good", 3: "a", 4: "a", 5: "a"}, ["D", "E", "F"], count=3))
PICK = {"cpp": "waiting.size() is read once, before the loop starts. It would change while children join.",
        "java": "waiting.size() is read once, before the loop starts. It would change while children join.",
        "python": "range(len(waiting)) is computed once, so children that join do not make the round longer."}
TAKE = text("Take the next one", "The node that has waited longest. Its children join at the back, left before right.",
            "Everyone on this level joined before anyone on the next one.", "Without the test for missing children, the queue would fill up with nothing.")
LEVEL = text("Begin a level", "The queue now holds one complete level. Its length says how many nodes to take out.",
             "All nodes of the level above are done, so all children are in the queue, and nobody else.",
             "Without counting first, the levels would run into each other.")


def level_write(e, k):
    line = e.a.lines[-1]
    return f"All of level {k} is out. Its line is finished: {' '.join(map(str, line))}.", None


explain(
    "Binary Tree Level Order Traversal", "board", "levels",
    plain="Read the tree like a page: line by line from the top, each line from left to right.",
    slow="For each level, walk down from the root again and collect the nodes at that depth: up to 50 million steps for a tree with 10,000 levels.",
    idea="Keep the nodes that were found but not visited yet in a queue. Take one from the front, add its children at the back. That way everybody on one level comes out before anybody on the next. "
         "The length of the queue at the start of a round says how many belong to this level.",
    recipe=dict(keep="A queue with the nodes that were found but not visited.", start="Only the root is in the queue.",
                step="Count the queue. Take out that many nodes, write them on one line, and let their children join at the back.",
                why="Children join in the order of their parents, so the next level stands in the queue from left to right.", answer="One line for each round."),
    time="O(nodes)", space="O(widest level)", legend={**LEGEND, "bad": "no link to it"}, why=queue_intro(COUNT), notes=PICK,
    blocks={"start": text("The root waits", "The queue holds the first level: just the root."), "level": LEVEL, "take": TAKE,
            "write": text("The line is complete", "All nodes of this level have been written down, from left to right."),
            "done": text("The queue is empty", "Nobody is left, so all levels are done."), "io": text("Read the tree", "Builds the nodes and prints one line for each level.")},
    frames=level_frames("lines", level_write, lambda e: f"The queue is empty. The tree has {plural(len(e.result), 'level')}, one line for each."),
    cases=[
        case("Example", "Three levels.", [3, 9, 20, None, None, 15, 7]),
        case("Cousins", "On the last level, the nodes have different parents.", [1, 2, 3, 4, None, None, 5]),
        case("A line", "Only one node on each level.", [1, 2, None, 3]),
    ])


def zigzag_write(e, k):
    line = e.a.lines[-1]
    if len(line) == 1:
        return f"Level {k} has only one node, {line[0]}. Its direction makes no difference.", None
    if k % 2:
        return f"Level {k} goes from left to right, so the line stays as it is: {' '.join(map(str, line))}.", ask(f"Level {k} was collected as {' '.join(map(str, line))}. How is it printed?", " ".join(map(str, line)),
                                                                                                                       (" ".join(map(str, line[::-1])), "Levels 1, 3, 5 go from left to right."))
    return (f"Level {k} goes from right to left. It was collected as {' '.join(map(str, line[::-1]))}, so turn it around: {' '.join(map(str, line))}.",
            ask(f"Level {k} was collected as {' '.join(map(str, line[::-1]))}. How is it printed?", " ".join(map(str, line)), (" ".join(map(str, line[::-1])), "Levels 2, 4, 6 go from right to left.")))


explain(
    "Binary Tree Zigzag Level Order Traversal", "board", "levels",
    plain="Read the tree line by line, but change direction each time: the first line from left to right, the next from right to left, and so on.",
    slow="Walking down from the root again for each level takes up to 50 million steps for a tree with 10,000 levels.",
    idea="Collect the levels with a queue, always from left to right, exactly as in Level Order. Only when a line is finished, turn every second one around. The walk itself never changes direction.",
    recipe=dict(keep="A queue with the nodes that were found but not visited.", start="Only the root is in the queue.",
                step="Take out one whole level from left to right. If its line is the 2nd, 4th, 6th ..., turn it around.",
                why="Turning a finished line does not touch the queue, so the next level is still collected correctly.", answer="One line for each round."),
    time="O(nodes)", space="O(widest level)", legend={**LEGEND, "bad": "no link to it"},
    why=queue_intro(("And the zigzag? It is tempting to change the order in the QUEUE. But then the children join in the wrong order, and the next level is mixed up. Leave the queue alone, and turn around the finished line.",
                     tiers({0: "good", 1: "good", 2: "good"}, ["D", "E", "F"], line_2="C B")), "Why the queue should not zigzag."),
    notes=PICK,
    blocks={"start": text("The root waits", "The queue holds the first level: just the root."), "level": LEVEL, "take": TAKE,
            "write": text("Turn every second line around", "The number of finished lines tells the direction: with 1, 3, 5 lines done, this one goes from right to left.",
                          None, "Changing the order in the queue instead would mix up the level after this one."),
            "done": text("The queue is empty", "All levels are done."), "io": text("Read the tree", "Builds the nodes and prints one line for each level.")},
    frames=level_frames("lines", zigzag_write, lambda e: f"The queue is empty. {plural(len(e.result), 'line')}, each in the other direction than the one before." if len(e.result) > 1 else "The queue is empty."),
    cases=[
        case("Example", "Level 2 is turned around.", [3, 9, 20, None, None, 15, 7]),
        case("Four levels", "Two of the lines are turned around.", [1, 2, 3, 4, 5, None, 6, None, 7, None, None, None, 8]),
        case("A line", "With one node per level, the direction does not matter.", [1, 2, None, 3]),
    ])


def side_write(e, k):
    v = e.a
    return (f"Level {k} is over. The last node taken out was {v.node.val}: it stands furthest to the right, so that is the one you see.",
            ask(f"Level {k} is over, and {v.node.val} was taken out last. Which node of this level is visible from the right?", v.node.val,
                *[(memory["vals"][i], f"{v.node.val} stands to the right of it.") for i in list(memory["told"])[-2:-1] if memory["at_level"][i] == k - 1]) if k > 1 else None)


def side_frames():
    frames = level_frames("seen", side_write, lambda e: f"From the right you see: {' '.join(map(str, e.result))}.", line=False)
    plain_start = frames["start"]

    def start(e):
        out = plain_start(e)
        memory["at_level"] = level_of(e.a.root)
        return out
    return {**frames, "start": start}


explain(
    "Binary Tree Right Side View", "board", "right_side",
    plain="Stand to the right of the tree and look at it. On each level, one node hides all the others. Which ones do you see, from top to bottom?",
    slow="Always going to the right child is quick, but wrong: a branch on the left may be longer and stick out below.",
    idea="Go through the tree level by level with a queue, from left to right. The last node taken out on each level is the one furthest to the right.",
    recipe=dict(keep="A queue with the nodes that were found but not visited.", start="Only the root is in the queue.",
                step="Take out one whole level. Write down the last node of it.",
                why="The queue holds each level from left to right, so its last node is the rightmost one.", answer="One value for each level."),
    time="O(nodes)", space="O(widest level)", legend=LEGEND,
    why=intro("Why following the right child is not enough.",
              ("From the right you see A, then C. It looks as if you only had to follow the right children.", tiers({0: "good", 2: "good", 5: "hide"}, [], "seen")),
              ("But C has no children here. On level 3 you look past it and see E, which belongs to the LEFT side.", tiers({0: "good", 2: "good", 4: "good", 5: "hide"}, ["A", "C", "E"], "seen"),
               ask("C has no children. What do you see on level 3?", "E", ("nothing", "Nothing is in the way, so you see the left side of the tree."), ("D", "E stands in front of it."))),
              ("So each level has to be looked at as a whole. Level Order gives exactly that. From every level, keep only the last node.", tiers({0: "good", 2: "good", 3: "a", 4: "good", 5: "hide"}, ["A", "C", "E"], "seen")),
              label="The key insight"),
    notes=PICK,
    blocks={"start": text("The root waits", "The queue holds the first level: just the root."), "level": LEVEL, "take": TAKE,
            "write": text("Write down the last one", "After the round, node is the last one that was taken out: the rightmost of its level.",
                          None, "Always following the right child misses levels where only the left side goes deeper."),
            "done": text("The queue is empty", "One value was written down for each level."), "io": text("Read the tree", "Builds the nodes and prints the visible values.")},
    frames=side_frames(),
    cases=[
        case("Example", "5 is hidden behind 4.", [1, 2, 3, None, 5, None, 4]),
        case("The left side sticks out", "On the last level, only the left side has a node.", [1, 2, 3, 4]),
        case("Only left children", "Nothing is in the way, so you see all of them.", [1, 2, None, 3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Binary Tree Vertical Order Traversal
# ═════════════════════════════════════════════════════════════════════════════

def shafts(e, node=None, order=None, tones=None, **values):
    low, high, tall = memory["low"], memory["high"], memory["tall"]
    rows = [[None] * (high - low + 1) for _ in range(tall)]
    marks = {}
    for c, line in e.a.lines.items():
        for r, x in enumerate(line):
            rows[r][c - low] = x
            if node and c == e.a.column and r == len(line) - 1:
                marks[r, c - low] = "now"
    waiting = [n for n, _ in getattr(e.a, "waiting", [])]
    colours = {**{i: "good" for i in memory["told"]}, **{n.id: "a" for n in waiting}, **({node.id: "now"} if node else {})}
    cols = memory["cols"]
    subs = {i: f"col {c}" for i, c in cols.items() if i in memory["told"] or i in {n.id for n in waiting} or node and i == node.id}
    return board(line_up("queue", "queue: the next one is on the left", [n.val for n in waiting], memory["wide"], {k: "a" for k in range(len(waiting))}),
                 grid("columns", rows, "the columns, each filled from top to bottom", cols=range(low, high + 1), tones=tones or marks), graph=draw(colours, subs), **values)


def shaft_start(e):
    root = e.a.root
    cols = {root.id: 0}
    for n in walk(root):
        if n.left:
            cols[n.left.id] = cols[n.id] - 1
        if n.right:
            cols[n.right.id] = cols[n.id] + 1
    amount = list(cols.values())
    plant(root, wide=max(2, widest(root)), cols=cols, low=min(amount), high=max(amount), tall=max(amount.count(c) for c in amount))
    return f"The root {root.val} is in column 0. Put it into the queue, together with its column.", shafts(e)


def shaft_take(e):
    if e.alone:
        return MERGE
    v, node = e.a, e.a.node
    shown = shafts(e, node)
    memory["told"][node.id] = ""
    parts = ([f"{node.left.val} goes one to the left: column {v.column - 1}"] if node.left else []) + ([f"{node.right.val} {'one' if node.left else 'goes one'} to the right: column {v.column + 1}"] if node.right else [])
    said = f"Take {node.val}, column {v.column}. Write it at the bottom of that column. " + ("; ".join(parts) + "." if parts else "It has no children.")
    q = ask(f"{node.val} is in column {v.column}. In which column is its {'left' if node.left else 'right'} child {(node.left or node.right).val}?", v.column + (-1 if node.left else 1),
            (v.column + (1 if node.left else -1), "Left means minus one, right means plus one."), (v.column, "A child is never straight below its parent.")) if parts else None
    return said, shown, q


explain(
    "Binary Tree Vertical Order Traversal", "board", "columns",
    plain="Draw the tree on squared paper. Left child: one square to the left. Right child: one to the right. Now read the paper column by column.",
    slow="For each column, searching the whole tree for its nodes takes up to 100 million steps for 10,000 nodes in a line.",
    idea="Give every node a column number: the root has 0, a left child one less than its parent, a right child one more. Walk through the tree level by level and drop each value into the list of its column. "
         "Because the walk goes from top to bottom and from left to right, every list comes out in the right order.",
    recipe=dict(keep="A queue of (node, column), and one list for each column.", start="The root, in column 0.",
                step="Take a node, add its value to the list of its column, and let its children join with column - 1 and column + 1.",
                why="The queue goes through the levels from top to bottom, and within a level from left to right. That is exactly the order asked for.",
                answer="The lists, from the smallest column to the largest."),
    time="O(nodes · log columns)", space="O(nodes)", legend={"now": "taken just now", "a": "waiting in the queue", "good": "done"},
    why=intro("Why the walk must go level by level.",
              ("Columns: A is 0, B is -1, C is 1. Then E, the right child of B, is -1 + 1 = 0 again. It stands exactly below A.",
               tiers({0: "now", 4: "now"}, [], "column 0"), ask("B is in column -1. In which column is its right child E?", 0, (-2, "Right means plus one."), (1, "Count from the parent's column, -1, not from the root's."))),
              ("Column 0 must list A before E, since A is higher. Going down one branch to its end first can meet a deep node before a higher one on another branch.",
               tiers({0: "good", 4: "good"}, ["A", "E"], "column 0")),
              ("A queue goes level by level. So whatever is higher comes first, and on the same level whatever is further left. The lists need no sorting.",
               tiers({0: "good", 1: "a", 2: "a", 4: "good"}, ["A", "E"], "column 0")),
              label="The key insight"),
    notes={"cpp": "map keeps its keys sorted, so the columns come out from left to right.",
           "java": "TreeMap keeps its keys sorted, so the columns come out from left to right.",
           "python": "A dictionary does not sort its keys, so the columns are sorted at the end."},
    blocks={
        "start": text("The root in column 0", "The queue holds pairs: a node and its column."),
        "take": text("Drop it into its column", "Takes the next node, writes it into the list of its column, and sends the children off with their own column.",
                     "The queue brings higher nodes first, and on one level the left ones first.",
                     "Going deep first, with recursion, can put a low node above a higher one in the same column."),
        "done": text("Read the columns", "From the smallest number to the largest."),
        "io": text("Read the tree", "Builds the nodes and prints one line for each column."),
    },
    frames={"start": shaft_start, "take": shaft_take, "done": lambda e: ("The queue is empty. Read the columns from left to right, each from top to bottom.",
                                                                       shafts(e, tones={(r, c): "good" for r in range(memory["tall"]) for c in range(memory["high"] - memory["low"] + 1) if r < len(e.b.lines.get(c + memory["low"], []))},
                                                                              out=[" ".join(map(str, line)) for line in e.result]))},
    cases=[
        case("Example", "0 and 1 share column 0 and level 3: the left one comes first.", [3, 9, 8, 4, 0, 1, 7]),
        case("Crossing over", "Nodes from the left side end up under the right side.", [1, 2, 3, None, 4, None, None, None, 5]),
        case("A line", "Every node has a column of its own.", [1, 2, None, 3]),
    ])
