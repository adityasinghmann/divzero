"""Recursion on trees with a dictionary: equal shapes, sums along a path."""
from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names
from tree_draw import LEGEND, children, climb, climbing, draw, first_call, leaf, open_calls, plant, walk

# ═════════════════════════════════════════════════════════════════════════════
# Subtree of Another Tree
# ═════════════════════════════════════════════════════════════════════════════

def kinds_of(*roots):
    """How many different (value, left, right) there are."""
    known = {}

    def number(n):
        return known.setdefault((n.val, number(n.left), number(n.right)), len(known) + 1) if n else 0

    for r in roots:
        number(r)
    return len(known)


def kinds(numbers, now=None, tone="now"):
    size = memory["kinds"]
    rows = [[None] * size for _ in range(3)]
    for (val, left, right), k in numbers.items():
        rows[0][k - 1], rows[1][k - 1], rows[2][k - 1] = val, left or "–", right or "–"
    return grid("kinds", rows, "the kinds of subtrees: value, number on the left, number on the right", cols=[f"#{k}" for k in range(1, size + 1)],
                heads=["value", "left", "right"], tones={(r, now - 1): tone for r in range(3)} if now else None)


def forest(e, node=None, numbers=None, now=None, tones=None, read=(), tone="now", **values):
    numbers = e.a.numbers if numbers is None else numbers
    board_ = climb(e, node, kinds(numbers, now, tone), read=read, tones=tones, stack=False, **values)
    return board_


def sub_root(e):
    v = e.a
    plant(v.root, v.sub, spans=((0, .62), (.74, 1)), kinds=kinds_of(v.root, v.sub), fresh=True, small={n.id for n in walk(v.sub)}, new=False)
    return ("On the left the big tree, on the right the small one. Every node will get a number for its KIND: the same number means exactly the same subtree. The big tree goes first.",
            forest(e, numbers={}))


def sub_give(e):
    v, node = e.a, e.a.node
    k = e.result
    new = v.kind not in e.b.numbers
    small = node.id in memory["small"]
    memory["new"] |= small and new
    shown = forest(e, node, now=k, read=children(node), tone="bad" if small and new else "now")
    memory["told"][node.id] = f"#{k}"
    what = f"Node {node.val}, " + ("a leaf" if leaf(node) else f"left {'#' + str(v.left) if v.left else 'nothing'}, right {'#' + str(v.right) if v.right else 'nothing'}")
    if not new:
        said = f"{what}. This kind is in the table already: #{k}. So it looks exactly like the other #{k}, all the way down."
    elif small:
        said = f"{what}. This kind is NOT in the table. Nothing in the big tree looks like this."
    else:
        said = f"{what}. A new kind: it gets the number {k}."
    q = None
    if not new and not leaf(node) or new and small:
        q = ask(f"{what}. Is this kind in the table?", f"yes, #{k}" if not new else "no", ("no" if not new else "yes", "Look for a column with exactly these three entries."))
    return said, shown, q


def sub_small(e):
    return (f"The big tree is done, with {plural(len(e.a.numbers), 'kind')}. Now the small tree, with the same table. If nothing new turns up, the small tree occurs in the big one.", forest(e))


def sub_done(e):
    root = e.a.sub.id
    k = memory["told"][root]
    big = [i for i, t in memory["told"].items() if t == k and i not in memory["small"]]
    if e.result:
        return (f"Nothing new turned up. The small tree has the number {k}, and so has the green node in the big tree. The answer is true.",
                forest(e, tones={**{i: "out" for i in memory["told"]}, **{i: "good" for i in [root, *big]}}, answer="true"))
    return f"The small tree needed a kind that the big tree does not have. So it occurs nowhere in it: false.", forest(e, tones={**{i: "out" for i in memory["told"]}, root: "bad"}, answer="false")


def twins(tones, subs=None):
    points = [(.12, .1, 7), (.02, .9, 4), (.22, .9, 6), (.5, .1, 7), (.4, .9, 4), (.6, .9, 6), (.88, .1, 7), (.78, .9, 6), (.98, .9, 4)]
    return board(graph=graph(points, [(k, k + d, None) for k in (0, 3, 6) for d in (1, 2)], tones, None, subs, height=110))


explain(
    "Subtree of Another Tree", "board", ("is_subtree", "number"),
    plain="Does the small tree occur somewhere inside the big one? It has to be a node together with EVERYTHING below it, with the same shape and values.",
    slow="Comparing the small tree with every node of the big one takes up to 2000 · 2000 = 4 million steps, because each comparison may run almost to its end before it fails.",
    idea="Give every subtree a number, so that equal subtrees get equal numbers. A subtree is described by three things: its value, the number of its left side, the number of its right side. "
         "Look these three up in a table. Known: take its number. Unknown: take the next free one.",
    recipe=dict(ask="Which number has the subtree that starts here?", empty="A missing node has the number 0.",
                join="It looks up (value, left number, right number) in the table, and adds it if it is new.",
                why="Two subtrees are equal exactly when their values and both sides are equal, and equal sides have equal numbers.",
                answer="If numbering the small tree adds nothing new, it occurs in the big one."),
    time="O(nodes of both trees)", space="O(nodes)", legend={**LEGEND, "now": "this node and its kind", "good": "numbered, or found", "bad": "not in the big tree", "out": "does not matter any more", "b": "the other kind"},
    why=intro("How to compare whole trees with one look.",
              ("Three little trees. Which of them are equal? You compare them piece by piece. For big trees that is a lot of work, again and again.", twins({0: "now", 3: "now", 6: "now"})),
              ("Start with the leaves. Every 4 is the same: call it #1. Every 6 is the same: call it #2.", twins({1: "now", 4: "now", 8: "now", 2: "b", 5: "b", 7: "b"}, {1: "#1", 4: "#1", 8: "#1", 2: "#2", 5: "#2", 7: "#2"})),
              ("Now describe a 7 by its children's numbers. The first two are (7, #1, #2). The third is (7, #2, #1), which is something else.",
               twins({0: "good", 3: "good", 6: "bad"}, {0: "7, #1, #2", 3: "7, #1, #2", 6: "7, #2, #1", 1: "#1", 4: "#1", 8: "#1", 2: "#2", 5: "#2", 7: "#2"}),
               ask("Which trees get the same number?", "first and second", ("all three", "The third has its children the other way round."), ("none", "The first two agree in all three parts."))),
              ("Equal description, equal number: #3, #3 and #4. From now on, comparing two trees of any size means comparing two numbers.",
               twins({0: "good", 3: "good", 6: "bad"}, {0: "#3", 3: "#3", 6: "#4"})),
              label="The key insight"),
    notes={"cpp": "emplace adds the kind only if it is new. In both cases it leads to the stored number.",
           "java": "A List is a good key for a HashMap: two lists with equal content count as equal. An int[] would not.",
           "python": "A tuple can be a key of a dictionary. setdefault stores the next number only if the kind is new."},
    blocks={
        "root": text("Number the big tree", "Fills the table with every kind of subtree that occurs in it."),
        "empty": text("Nothing here", "A missing node gets the number 0.", None, "Without telling \"nothing\" apart, 4 with a left child and 4 with a right child would look the same."),
        "below": text("Number both sides first", "The description of a node needs the numbers of its children."),
        "give": text("Look up the kind", "Value, left number, right number. A known kind returns its number, a new one gets the next free number."),
        "sub": text("Number the small tree", "With the same table. If the table does not grow, every part of the small tree was known, including the whole of it.",
                    "The kind of its root describes the complete small tree.", "Comparing only the values, as a text without marks for missing nodes, confuses different shapes."),
        "io": text("Read both trees", "Builds the nodes and prints true or false."),
    },
    frames={"root>": sub_root, "root": lambda e: MERGE, "empty": lambda e: MERGE, "below": lambda e: MERGE, "give": sub_give, "sub>": sub_small, "sub": sub_done},
    cases=[
        case("Example", "The small tree hangs on the left.", [3, 4, 5, 1, 2], [4, 1, 2]),
        case("One node too many", "The 4 is there, but something hangs below its 2.", [3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]),
        case("Same values, other shape", "The children hang on the other side.", [1, 1, None, 1], [1, None, 1]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Path Sum III
# ═════════════════════════════════════════════════════════════════════════════

def hike(e, node=None, sums=(), hits=(), chain=(), tones=None, **values):
    size = memory["deep"] + 2
    path = open_calls(e)
    colours = {i: "out" for i in memory["told"]}
    colours.update({n.id: "a" for n in path})
    colours.update({n.id: "c" for n in chain})
    if node:
        colours[node.id] = "now"
    colours.update(tones or {})
    trail = {(a.id, b.id): "a" for a, b in zip(path, path[1:])}
    trail.update({(a.id, b.id): "now" for a, b in zip(chain, chain[1:])})
    return board(line_up("sums", "seen: the sums on the way here (0 = before the root)", sums, size, {k: "c" if k in hits else "a" for k in range(len(sums))}),
                 graph=draw(colours, {n.id: f"sum {s}" for n, s in zip(path, sums[1:] if len(sums) > len(path) else [*sums[1:], values.pop("sum", None)]) if s is not None}, trail),
                 found=memory["found"], **values)


def hike_start(e):
    plant(e.a.root, fresh=True, found=0, left=0)
    return (f"We look for paths with the sum {e.a.target}. Before the first node the sum is 0. Write that down: it stands for paths that begin at the root.", hike(e, sums=[0]))


def hike_look(e):
    v, node = e.a, e.a.node
    path = open_calls(e)
    sums = [0] + [c.now for c in e.calls if hasattr(c, "now")][:-1]
    target = e.calls[0].target
    want = v.now - target
    hits = [k for k, s in enumerate(sums) if s == want]
    memory["found"] += len(hits)
    memory["told"][node.id] = ""
    chain = path[hits[0]:] if hits else []
    said = f"{node.val}: the sum from the top is {v.now}. A path that ends here has the sum {target} if the sum before it was {v.now} - {target} = {want}. ".replace("- -", "+ ")
    if hits:
        said += f"{'That was seen' if len(hits) == 1 else f'That was seen {len(hits)} times'}! Found: {' and '.join('+'.join(str(n.val) for n in path[k:]).replace('+-', '-') for k in hits)}."
    else:
        said += "Never seen on this way. No path."
    return (said, hike(e, node, sums, hits, chain, sum=v.now),
            ask(f"The sum from the top is {v.now}, and we want paths with the sum {target}. Seen so far: {names(sums)}. How many such paths end at {node.val}?", len(hits),
                (len(hits) + 1, f"Look for {want} among the sums."), *([(len(hits) - 1, f"{want} is among the sums.")] if hits else [])))


def hike_leave(e):
    v, node = e.a, e.a.node
    memory["left"] += 1
    if memory["left"] > 3 and not first_call(e):
        return MERGE
    if first_call(e):
        return MERGE
    sums = [0] + [c.now for c in e.calls if hasattr(c, "now")][:-1]
    return f"Done with {node.val} and everything below it. Go back up, and take its sum {v.now} off the list: what comes next does not lie below {node.val}.", hike(e, None, sums, tones={node.id: "out"}, sum=v.now)


def slope(tones, sums, edges=None, subs=True, **values):
    points = [(.05, .3, 5), (.35, .3, 3), (.65, .3, 2), (.95, .3, 1)]
    return board(line_up("s", "sums from the start", sums, 5, values.pop("marks", None)),
                 graph=graph(points, [(0, 1, None), (1, 2, None), (2, 3, None)], tones, edges, height=60), **values)


explain(
    "Path Sum III", "board", ("paths", "count"),
    plain="Count the paths that go straight down, from any node to any node below it, and add up to the target.",
    slow="Starting at every node and following every way down takes up to 50 million steps for 10,000 nodes in a line.",
    idea="While walking down, remember the sums from the root to every node on the way. If the sum here is S and an earlier sum on this way was S - target, then what lies between them adds up to "
         "exactly the target. A dictionary finds that at once. When going back up, take the sum off again.",
    recipe=dict(ask="How many good paths end at this node or below it?", empty="A missing node: 0 paths.",
                join="It counts the earlier sums that fit, and adds the answers of both children.",
                why="A path is what remains when a shorter way from the top is taken off a longer one. So every path is one pair of sums.", answer="What the root answers."),
    time="O(nodes)", space="O(depth)", legend={"now": "this node", "a": "the way here", "c": "a path that fits", "out": "finished, no longer on the way"},
    why=intro("Every piece is the difference of two sums.",
              ("Forget the tree for a moment: a straight line 5, 3, 2, 1. Which pieces add up to 6? Write down the sums from the start: 0, 5, 8, 10, 11.",
               slope({}, [0, 5, 8, 10, 11])),
              ("At the end the sum is 11. A piece of 6 that ends here must begin where the sum was 11 - 6 = 5. It was 5 after the first number!",
               slope({3: "now"}, [0, 5, 8, 10, 11], marks={4: "now", 1: "c"})),
              ("So the piece after it, 3 + 2 + 1, is 6. One look into the list replaces trying all starting points.",
               slope({1: "c", 2: "c", 3: "now"}, [0, 5, 8, 10, 11], {1: "now", 2: "now"}, marks={4: "now", 1: "c"}, piece="3 + 2 + 1 = 6"),
               ask("The sum here is 10 and we want a piece with the sum 5. Which earlier sum do we look for?", 5, (15, "The earlier sum is smaller: 10 - 5."), (10, "That would be the empty piece, with the sum 0."))),
              ("In a tree, each way down from the root is such a line. The only new thing: when you go back up and take another branch, the sums of the old branch must be taken off the list.",
               slope({0: "a", 1: "a", 2: "out", 3: "out"}, [0, 5, 8], {1: "out", 2: "out"})),
              label="The key insight"),
    notes={"cpp": "long long: 10,000 values of a million add up to 10^10. seen.find does not add the key, [] would.",
           "java": "long: 10,000 values of a million add up to 10^10. merge adds 1 or -1 to the stored count.",
           "python": "A defaultdict(int) gives 0 for a sum that was never seen."},
    blocks={
        "start": text("Before the first node", "The sum 0 has been seen once.", "It is needed for paths that begin at the root.",
                      "Without it, paths that start at the root are never found."),
        "empty": text("No node, no path", "The end of a branch."),
        "look": text("Does a path end here?", "Adds this value to the sum. Each earlier sum that is smaller by exactly the target is the start of a path.",
                     None, "Writing the own sum down before looking would count an empty path when the target is 0."),
        "enter": text("Write this sum down", "Now the nodes below can use it.", "The same sum can occur several times on one way, so it is counted."),
        "below": text("Go on below", "Adds the paths that end further down, on both sides."),
        "leave": text("Take the sum off again", "Going back up, this node is no longer on the way.",
                      None, "Without this, a node would use sums from a different branch, and find paths that do not go straight down."),
        "done": text("Start at the root", "Its answer covers the whole tree."),
        "io": text("Read the input", "Builds the tree, reads the target and prints the count."),
    },
    frames={"start": hike_start, "empty": lambda e: MERGE, "look": hike_look, "enter": lambda e: MERGE, "below": lambda e: MERGE, "leave": hike_leave,
            "done": lambda e: (f"Every node has been the end once. {plural(e.result, 'path')} found.", hike(e, sums=[0], answer=e.result))},
    cases=[
        case("Example", "Three paths with the sum 8.", [10, 5, -3, 3, 2, None, 11, 3, -2, None, 1], 8),
        case("Overlapping", "The same node can belong to several paths.", [1, 1, 1], 2),
        case("Target 0", "Negative values can cancel out. The empty path does not count.", [1, -1, 0, 1], 0),
    ])
