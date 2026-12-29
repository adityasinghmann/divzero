"""Recursion on trees: ask the children, then answer."""
from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names
from tree_draw import LEGEND, children, climb, climbing, draw, enter, first_call, leaf, level_of, lines, open_calls, places, plant, start, walk

SMALL = [(.5, 0, "A"), (.22, .5, "B"), (.78, .5, "C"), (.06, 1, "D"), (.38, 1, "E")]
TWIGS = [(0, 1, None), (0, 2, None), (1, 3, None), (1, 4, None)]


def small(tones=None, subs=None, edges=None, **values):
    """The little tree of the openings: A over B and C, B over D and E."""
    return board(graph=graph(SMALL, TWIGS, tones, edges, subs, height=150), **values)


def sides(e):
    """"left 1, right 2", with a missing child as 0."""
    v = e.a
    return f"left {v.left}" + ("" if v.node.left else " (missing)") + f", right {v.right}" + ("" if v.node.right else " (missing)")


def down(e, node):
    """The caption for a call that has to wait."""
    ks = children(node)
    if not ks:
        return f"The tree is just the root, {node.val}. There are no children to ask."
    if first_call(e):
        return f"Start at the root, {node.val}. It cannot answer yet: it has to ask {'its children' if len(ks) > 1 else 'its only child'} first. So it waits."
    return f"{node.val} is asked. It has {'children' if len(ks) > 1 else 'a child'} too ({names([c.val for c in ks])}), so it asks {'them' if len(ks) > 1 else 'that one'} and waits."


# ═════════════════════════════════════════════════════════════════════════════
# Maximum Depth of Binary Tree
# ═════════════════════════════════════════════════════════════════════════════

def depth_join(e):
    v, node = e.a, e.a.node
    shown = climb(e, node, read=children(node), formula=f"depth@now = 1 + max({v.left},{v.right})@c = {e.result}@now")
    memory["told"][node.id] = f"depth {e.result}"
    if leaf(node):
        return f"{node.val} has nothing below it: both sides count as 0. With itself that makes 1.", climb(e, node)
    end = " That is the whole tree, so it is the answer." if first_call(e) else ""
    return (f"{node.val} has both answers: {sides(e)}. The longer side plus the node itself: 1 + {max(v.left, v.right)} = {e.result}.{end}", shown,
            ask(f"Node {node.val} hears {v.left} from the left and {v.right} from the right. What does it answer?", e.result,
                (v.left + v.right + 1, "A path goes down only one side. Take the larger one."), (max(v.left, v.right), "The node itself counts too: add 1.")))


DEPTH_BLOCKS = dict(
    empty=text("No node, no depth", "Below a leaf there is nothing. That counts as 0.", "It stops the recursion, and nodes with one child need no special case.",
               "Without it the program would ask a node that does not exist, and crash."),
    below=text("Ask both children", "Each child finds out its own depth in exactly the same way.", None,
               None))

explain(
    "Maximum Depth of Binary Tree", "board", "depth",
    plain="How many levels does the tree have? Count the nodes on the longest way from the top down to a leaf.",
    slow="Listing every path from the root to a leaf and measuring each one walks over the upper nodes again and again.",
    idea="Let every node ask its children: how deep are you? The larger answer plus 1, for the node itself, is its own depth. The questions travel down, the answers travel up.",
    recipe=dict(ask="How many levels are there from this node down?", empty="A missing node has depth 0.",
                join="It takes the larger of the two answers and adds 1 for itself.", why="The longest way down goes through one of the two children, and both know their longest way.",
                answer="What the root answers."),
    time="O(nodes)", space="O(depth)", legend=LEGEND,
    why=intro("Why nobody has to see the whole tree.",
              ("How deep is this tree? You can see it at a glance. A program cannot: it stands at A and knows only A's two children.", small({0: "now"})),
              ("But suppose B told A: \"I have 2 levels\". And C told A: \"I have 1\". Then A would be done at once.", small({0: "now", 1: "c", 2: "c"}, {1: "2 levels", 2: "1 level"})),
              ("The larger answer counts, and A itself is one level more: 1 + 2 = 3.", small({0: "now", 1: "c", 2: "c"}, {0: "1 + 2 = 3", 1: "2 levels", 2: "1 level"}),
               ask("B has 2 levels, C has 1. How many levels does the tree have from A down?", 3, (4, "Levels are not added up from both sides. The longer side counts."), (2, "A itself is a level too."))),
              ("And how does B know? In the same way: it asks D and E. They have nobody to ask, so they answer 1. One small rule, used at every node: that is recursion.",
               small({0: "a", 1: "now", 3: "c", 4: "c"}, {3: "1 level", 4: "1 level", 1: "1 + 1 = 2"})),
              label="The key insight"),
    notes={"cpp": "!node is true for nullptr, the pointer to nothing.",
           "java": "Each open call takes room on the stack. For a tree with 10,000 levels the program asks for a larger one.",
           "python": "Python allows only 1000 nested calls by default. setrecursionlimit raises that."},
    blocks={**DEPTH_BLOCKS,
            "join": text("The longer side, plus one", "Takes the larger of the two answers and adds the node itself.",
                         "Every way down from here starts with this node and continues in one of the two children."),
            "io": text("Read the tree", "Builds the nodes from the list, level by level, and prints the depth.")},
    frames=climbing(down, join=depth_join),
    cases=[
        case("Example", "The right side is deeper.", [3, 9, 20, None, None, 15, 7]),
        case("One long arm", "Nodes with only one child.", [1, 2, None, 3, None, 4]),
        case("One node", "Nobody to ask.", [5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Diameter of Binary Tree
# ═════════════════════════════════════════════════════════════════════════════

def arm(node, worth):
    """The best way down from here: always into the child that is worth more."""
    way = []
    while node:
        way.append(node.id)
        node = max(children(node), key=lambda c: worth[c.id], default=None)
        if node and worth[node.id] <= 0:
            break
    return way


def links(way):
    return {k: None for k in zip(way, way[1:])}


def over(node, worth):
    """The path that bends at this node: (ids, its links from parent to child)."""
    ways = [[node.id] + arm(c, worth) for c in children(node) if worth[c.id] > 0]
    return [i for w in ways for i in w[1:]] + [node.id], [k for w in ways for k in zip(w, w[1:])]


def bend_picture(e, node, worth, **values):
    ids, ways = over(node, worth)
    return ids, ways, climb(e, node, tones={**{i: "c" for i in ids}, node.id: "now"}, edges={k: "now" for k in ways}, **values)


def diameter_bend(e):
    v, node = e.a, e.a.node
    if leaf(node):
        return MERGE
    worth = memory.setdefault("worth", {})
    ids, ways, shown = bend_picture(e, node, worth, best=v.best)
    better = v.best > e.b.best
    if better:
        memory["best"] = ids, ways
    total = v.left + v.right
    return (f"The longest path that turns at {node.val}: {plural(v.left, 'edge')} down on the left, {v.right} on the right. {v.left} + {v.right} = {total}. "
            + (f"A new record." if better else f"Not more than the best so far, {v.best}."), shown,
            ask(f"Below {node.val} it goes {v.left} deep on the left and {v.right} on the right. How many edges has the path that turns here?", total,
                (total + 1, "That is the number of nodes. The task counts edges."), (max(v.left, v.right), "The path uses both sides.")))


def diameter_up(e):
    v, node = e.a, e.a.node
    memory.setdefault("worth", {})[node.id] = e.result
    shown = climb(e, node, read=children(node), best=v.best)
    memory["told"][node.id] = f"depth {e.result}"
    if leaf(node):
        return f"{node.val} is a leaf. It tells its parent: from me it goes down 1 level.", climb(e, node, best=v.best)
    if first_call(e):
        return f"The root would answer 1 + {max(v.left, v.right)} = {e.result}, but nobody above needs that. What counts is the record.", shown
    return f"To its parent, {node.val} may offer only ONE side, the longer one: 1 + {max(v.left, v.right)} = {e.result}. A path that comes from above cannot turn into both.", shown


def record_done(unit):
    def frame(e):
        ids, ways = memory.get("best", ([memory["root"].id], []))
        return (f"Every node has been the turning point once. The best path is green: {plural(e.result, unit) if unit else f'its sum is {e.result}'}.",
                board(line_up("calls", "open calls: each waits for the one to its right", [], memory["deep"] + 1),
                      graph=draw({i: "good" for i in ids}, {}, {k: "good" for k in ways}), answer=e.result))
    return frame


RECORD_LEGEND = {**LEGEND, "now": "this node, and the path that turns here", "c": "answers being read, or on the path", "good": "finished, or the best path"}

explain(
    "Diameter of Binary Tree", "board", ("diameter", "depth"),
    plain="How far apart are the two nodes that are farthest from each other? Count the edges between them.",
    slow="Measuring the way between every two nodes takes 50 million measurements for 10,000 nodes.",
    idea="Every path has a highest point, where it turns from going up to going down. For each node ask: how long is the longest path that turns HERE? That is the depth on the left plus the depth on "
         "the right. Both depths are known when the recursion comes back up, so one walk is enough.",
    recipe=dict(ask="How many levels are there from this node down?", empty="A missing node has depth 0.",
                join="It adds the two depths for the record, and passes on the larger one plus 1.",
                why="Every path turns at exactly one node, and every node is tried.", answer="The record, not what the root answers."),
    time="O(nodes)", space="O(depth)", legend=RECORD_LEGEND,
    why=intro("Two different numbers at every node.",
              ("The longest path here is D, B, A, C or E, B, A, C: 3 edges. It goes up, turns at A, and comes down again.", small({0: "now", 1: "good", 3: "good", 2: "good"}, None, {0: "good", 1: "good", 2: "good"}, edges_on_it=3)),
              ("Every path has such a turning point. If it turns at B, the best is D, B, E: one step on each side, 2 edges.", small({1: "now", 3: "good", 4: "good"}, None, {2: "good", 3: "good"}, edges_on_it=2)),
              ("So at each node, add the depth on the left and the depth on the right. A: 2 + 1 = 3. B: 1 + 1 = 2. The largest sum wins.",
               small({0: "now", 1: "now"}, {0: "2 + 1", 1: "1 + 1"}), ask("The left side of A is 2 levels deep, the right side 1. How many edges has the longest path that turns at A?", 3,
                                                                          (4, "That counts the nodes. Between 4 nodes there are 3 edges."), (2, "The path goes down on both sides."))),
              ("But what does B tell A? Not 2, its own sum. A path from A into B cannot take D and E both. B passes on its depth: the longer side only. Mixing up these two numbers is the classic mistake.",
               small({0: "now", 1: "c", 3: "good"}, {1: "depth 2"}, {0: "good", 2: "good"})),
              label="The key insight"),
    notes={"cpp": "int& best is a reference: all calls share the same record.",
           "java": "best is a field of the class, so all calls share it.",
           "python": "nonlocal best: the inner function changes the variable of the outer one."},
    blocks={
        "start": text("No record yet", "best will hold the longest path seen so far, in edges."),
        "empty": text("No node, no depth", "Below a leaf there is nothing. That counts as 0."),
        "below": text("Ask both children", "Each child answers how deep it goes, and updates the record on the way."),
        "bend": text("The path that turns here", "Depth on the left plus depth on the right is its number of edges. A new record is written down.",
                     "From the node, the first edge leads to a child, and a depth of d means d edges counted from here.",
                     "Looking only at the root misses paths that lie completely in one half of the tree."),
        "up": text("Answer the parent", "Passes on the longer side plus 1.", None,
                   "Passing on left + right would let a path branch, and then it is no path any more."),
        "done": text("Start the walk, return the record", "The answer of the root itself is not needed."),
        "io": text("Read the tree", "Builds the nodes and prints the diameter."),
    },
    frames={"start": start("best holds the longest path found so far. Now ask the root for its depth, and keep the record on the way.", best=0),
            **climbing(down), "bend": diameter_bend, "up": diameter_up, "done": record_done("edge")},
    cases=[
        case("Example", "The longest path turns at the root.", [1, 2, 3, 4, 5]),
        case("Not through the root", "The best path turns further down.", [1, 2, None, 3, 4, 5, None, None, 6]),
        case("One node", "No edges at all.", [1]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Balanced Binary Tree
# ═════════════════════════════════════════════════════════════════════════════

def balance_judge(e):
    v, node = e.a, e.a.node
    if not e.returned:
        return MERGE
    shown = climb(e, node, read=children(node), now="bad")
    memory["told"][node.id] = "-1"
    if -1 in (v.left, v.right):
        return f"{node.val} hears -1 from below: something there is out of balance. Then the whole tree is. No need to compute anything, just pass -1 on.", shown
    return (f"{node.val}: {sides(e)}. The difference is {abs(v.left - v.right)}, and only 1 is allowed. Not balanced! It answers -1, which no real depth can be.", shown,
            ask(f"Node {node.val} hears {v.left} from the left and {v.right} from the right. Is it balanced?", "no", ("yes", f"The difference is {abs(v.left - v.right)}. At most 1 is allowed.")))


def balance_up(e):
    v, node = e.a, e.a.node
    shown = climb(e, node, read=children(node))
    memory["told"][node.id] = f"depth {e.result}"
    if leaf(node):
        return f"{node.val} is a leaf: 0 on both sides. Balanced, with depth 1.", climb(e, node)
    gap = abs(v.left - v.right)
    return (f"{node.val}: {sides(e)}. The difference is {gap}, which is fine. So it answers its depth, 1 + {max(v.left, v.right)} = {e.result}.", shown,
            ask(f"Node {node.val} hears {v.left} from the left and {v.right} from the right. What does it answer?", e.result, (-1, f"The difference is only {gap}. That is balanced."),
                (max(v.left, v.right), "The node itself counts too: add 1.")))


explain(
    "Balanced Binary Tree", "board", ("balanced", "depth"),
    plain="A tree is balanced if, at every single node, the left and the right side differ by at most one level. Is this tree balanced?",
    slow="Measuring both sides anew at every node walks over the lower nodes again and again: up to 50 million steps for 10,000 nodes in a line.",
    idea="Compute the depths from the bottom up, as in Maximum Depth. Every node sees both depths anyway, so it can check the difference right there. If it is too large, the node answers -1 instead of "
         "a depth, and everybody above just passes that on.",
    recipe=dict(ask="How deep are you, or are you out of balance (-1)?", empty="A missing node has depth 0 and is balanced.",
                join="A -1 is passed on. If the depths differ by more than 1, the answer is -1. Otherwise the larger one plus 1.",
                why="Each node is checked once, with depths that are already known.", answer="Balanced, if the root does not answer -1."),
    time="O(nodes)", space="O(depth)", legend={**LEGEND, "bad": "out of balance"},
    why=intro("One answer that carries two messages.",
              ("At A the left side has 2 levels and the right side 1. The difference is 1, which is allowed. But the rule holds for EVERY node, so B has to be checked as well.",
               small({0: "now"}, {1: "depth 2", 2: "depth 1"})),
              ("The simple way: at A, measure B and C. Then go to B and measure D and E, which were already measured for A. In a deep tree the same nodes are measured thousands of times.",
               small({1: "now", 3: "bad", 4: "bad"}, {3: "again", 4: "again"})),
              ("Better: go from the bottom up. When a node has heard both depths, it can check itself AND answer its parent. Everything is measured once.",
               small({1: "now", 3: "c", 4: "c"}, {3: "depth 1", 4: "depth 1", 1: "ok, 2"})),
              ("And if the check fails? The answer is only one number. So use one that no depth can be: -1. It means: forget it, the tree is not balanced.",
               small({0: "a", 1: "bad"}, {1: "-1"}), ask("A node hears -1 from its left child and 4 from its right. What should it answer?", -1, (5, "The -1 says that something below is out of balance. That cannot be repaired further up."))),
              label="The key insight"),
    notes={"cpp": "abs needs <cstdlib>. The tests for -1 come first, so the difference is only taken between real depths.",
           "java": "The tests for -1 come first, so the difference is only taken between real depths.",
           "python": "or stops at the first true test, so the difference is only taken between real depths."},
    blocks={**DEPTH_BLOCKS,
            "judge": text("Out of balance?", "If a child reported -1, or the depths differ by more than 1, answers -1.",
                          "One node out of balance is enough, so the message travels all the way up.",
                          "Without passing on -1, a problem deep down would be hidden by balanced nodes above it."),
            "up": text("Fine: answer the depth", "The longer side plus the node itself."),
            "done": text("What does the root say?", "Anything but -1 means that every node is balanced."),
            "io": text("Read the tree", "Builds the nodes and prints true or false.")},
    frames={**climbing(down), "judge": balance_judge, "up": balance_up,
            "done": lambda e: (f"The root answered {memory['told'][memory['root'].id].replace('depth ', '')}. " + ("Not -1, so every node is balanced: true." if e.result else "So the tree is not balanced: false."),
                               board(line_up("calls", "open calls: each waits for the one to its right", [], memory["deep"] + 1),
                                     graph=draw({i: "bad" if t == "-1" else "good" for i, t in memory["told"].items()}, memory["told"]), answer="true" if e.result else "false"))},
    cases=[
        case("Example", "No node has sides that differ by more than 1.", [3, 9, 20, None, None, 15, 7]),
        case("Trouble below", "The root looks fine from above, but a node further down is not.", [1, 2, 3, 4, None, None, 5, 6, None, None, 7]),
        case("Leaning", "All nodes on one side.", [1, 2, None, 3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Binary Tree Maximum Path Sum
# ═════════════════════════════════════════════════════════════════════════════

def gain_bend(e):
    v, node = e.a, e.a.node
    worth = memory.setdefault("worth", {})
    ids, ways, shown = bend_picture(e, node, worth, best=v.best)
    if e.a.best > e.b.best or "best" not in memory and v.node.val + v.left + v.right == v.best:
        memory["best"] = ids, ways
    if leaf(node):
        return MERGE
    total = node.val + v.left + v.right
    cut = [c.val for c in children(node) if worth[c.id] < 0]
    said = f"The best path that turns at {node.val}: {node.val} + {v.left} + {v.right} = {total}."
    if cut:
        said += f" The side of {names(cut)} would only cost something, so it counts as 0: leave it out."
    said += " A new record." if v.best > e.b.best else f" The record stays {v.best}."
    raw = node.val + sum(worth[c.id] for c in children(node))
    return (said, shown, ask(f"Node {node.val} hears {names([worth[c.id] for c in children(node)])} from {'its children' if len(children(node)) > 1 else 'its child'}. What is the best path that turns here?", total,
                             *([(raw, "A side with a negative sum is better left out.")] if raw != total else []), (node.val + max(v.left, v.right), "A path that turns here may use both sides.")))


def gain_up(e):
    v, node = e.a, e.a.node
    memory["worth"][node.id] = e.result
    shown = climb(e, node, read=children(node), best=v.best)
    memory["told"][node.id] = f"gives {e.result}"
    if leaf(node):
        return f"{node.val} is a leaf. The path of just this node is worth {node.val}{', a new record' if memory.get('best') == ([node.id], []) and v.best == node.val else ''}. It offers its parent {e.result}.", climb(e, node, best=v.best)
    if first_call(e):
        return "Nobody is above the root, so what it offers does not matter. What counts is the record.", shown
    useless = " That is negative, so the parent will ignore it." if e.result < 0 else ""
    return f"To its parent, {node.val} can offer only one side, the better one: {node.val} + {max(v.left, v.right)} = {e.result}.{useless}", shown


explain(
    "Binary Tree Maximum Path Sum", "board", ("max_path_sum", "gain"),
    plain="Nodes have values, some of them negative. A path runs along the edges and visits each node at most once. Which path has the largest sum?",
    slow="Adding up the path between every two nodes takes 50 million paths for 10,000 nodes.",
    idea="As in Diameter, every path turns at one node. The best path that turns here is the node itself plus the best arm on each side. An arm with a negative sum is left out. "
         "To its parent, the node offers itself plus only one arm.",
    recipe=dict(ask="What is the best sum of a path that starts here and only goes down?", empty="A missing node gives 0.",
                join="It adds itself and both arms for the record, and passes on itself plus the better arm.",
                why="Every path turns at exactly one node, and every node is tried.", answer="The record, not what the root answers."),
    time="O(nodes)", space="O(depth)", legend={**RECORD_LEGEND, "out": "left out", "bad": "negative"},
    why=intro("What a bad arm is worth.",
              ("A is worth 5. B offers a path of 4, C one of -3. What is the best path that turns at A?", small({0: "now", 1: "c", 2: "c"}, {0: "worth 5", 1: "offers 4", 2: "offers -3"})),
              ("Taking both gives 5 + 4 - 3 = 6. But nobody forces us to go into C. Without it: 5 + 4 = 9.", small({0: "now", 1: "good", 2: "out"}, {0: "worth 5", 1: "offers 4", 2: "left out"}, {0: "good", 1: "out"}, sum=9),
               ask("A is worth 5, B offers 4, C offers -3. What is the best path that turns at A?", 9, (6, "C makes it worse. It may be left out."), (12, "The -3 has to be subtracted, or better: left out."))),
              ("So a negative arm counts as 0. That is the only new thing compared with Diameter: max(0, arm).", small({0: "now", 1: "c", 2: "out"}, {1: "max(0, 4)", 2: "max(0, -3)"})),
              ("One trap: if ALL values are negative, the answer is negative too, because the path must not be empty. So the record starts with a real node, not with 0.",
               small({0: "bad", 1: "bad", 2: "good", 3: "bad", 4: "bad"}, {0: "-8", 1: "-5", 2: "-1", 3: "-4", 4: "-9"}, best=-1)),
              label="The key insight"),
    notes={"cpp": "long long: 10,000 nodes worth a million each add up to 10^10, which does not fit into an int.",
           "java": "long: 10,000 nodes worth a million each add up to 10^10, which does not fit into an int.",
           "python": "nonlocal best: the inner function changes the variable of the outer one."},
    blocks={
        "start": text("The first record", "The path that consists of the root alone.", "The path must not be empty.",
                      "Starting with 0 gives a wrong answer if all values are negative."),
        "empty": text("No node, nothing to gain", "A missing child gives 0."),
        "below": text("Ask both children", "Each child offers its best way down. If that is negative, it counts as 0: the path simply does not go there.",
                      None, "Without max(0, ...) a bad side would pull good paths down."),
        "bend": text("The path that turns here", "The node and both arms. If the sum beats the record, it is written down."),
        "up": text("Offer the parent one arm", "The node and its better arm. A path that comes from above cannot go down both sides."),
        "done": text("Start the walk, return the record", "What the root itself offers is not needed."),
        "io": text("Read the tree", "Builds the nodes and prints the largest sum."),
    },
    frames={"start": lambda e: start(f"The record starts with the root alone: {e.a.best}. A path must have at least one node.", best=e.a.best)(e),
            **climbing(down), "bend": gain_bend, "up": gain_up, "done": record_done(None)},
    cases=[
        case("Example", "The best path does not touch the root, which is negative.", [-10, 9, 20, None, None, 15, 7]),
        case("A bad arm", "The left side only costs something.", [5, 4, 8, -11, None, 13, 4]),
        case("All negative", "The path must not be empty, so the best is one single node.", [-3, -1, -2]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Lowest Common Ancestor
# ═════════════════════════════════════════════════════════════════════════════

def lca_stop(e):
    v, node = e.a, e.a.node
    if len(e.calls) == 1:
        plant(node)
        ids = {i for i, x in memory["vals"].items() if x in (v.p, v.q)}
        memory["wanted"] = ids
    if node is None:
        return MERGE
    if e.returned:
        shown = climb(e, node, now="good")
        memory["told"][node.id] = f"found {node.val}"
        more = f" Nobody looks below {node.val}: if the other one is there, {node.val} is the answer anyway." if children(node) else ""
        return (f"This is {node.val}, one of the two. Report it upward.{more}", shown,
                ask(f"We look for {v.p} and {v.q} and arrive at {node.val}. Do we have to search below it?", "no", ("yes", f"If the other one is below, {node.val} is the common ancestor. If not, somebody else will find it."))
                if children(node) else None)
    return MERGE


def lca_ask(e, node):
    v = e.a
    if len(e.calls) == 1:
        return f"We look for {v.p} and {v.q}. The root {node.val} is neither. Ask both sides: have you seen one of them?"
    return f"{node.val} is neither {v.p} nor {v.q}. Ask {'both sides' if len(children(node)) > 1 else 'the only child'}."


def lca_both(e):
    v, node = e.a, e.a.node
    if not e.returned:
        return MERGE
    shown = climb(e, node, now="good", tones={c.id: "c" for c in children(node)}, answer=node.val)
    memory["told"][node.id] = "the answer"
    return (f"{node.val} hears {v.left.val} from the left and {v.right.val} from the right. The two are on different sides, so their paths meet right here. {node.val} is the answer.", shown,
            ask(f"From the left comes {v.left.val}, from the right {v.right.val}. Which node is the lowest common ancestor?", node.val,
                (v.left.val, f"{v.right.val} is not below it."), (v.right.val, f"{v.left.val} is not below it.")))


def lca_up(e):
    v, node = e.a, e.a.node
    shown = climb(e, node, read=children(node))
    memory["told"][node.id] = f"passes {e.result.val}" if e.result else "nothing"
    end = first_call(e)
    if e.result is None:
        return f"{node.val}{' is a leaf and' if leaf(node) else ''} has seen nothing. It reports nothing.", climb(e, node)
    side = "left" if v.left else "right"
    if end:
        return f"Only the {side} side has found something: {e.result.val}. So both nodes are there, and {e.result.val} is the answer.", climb(e, node, tones={e.result.id: "good"}, answer=e.result.val)
    return f"{node.val} hears {e.result.val} from the {side}, and nothing from the other side. So it only passes {e.result.val} on.", shown


explain(
    "Lowest Common Ancestor", "board", "find",
    plain="Take two nodes of a family tree and go up from both. Where do the two ways meet for the first time? A node counts as its own ancestor.",
    slow="For every node, search its whole subtree for both values: up to 50 million steps for 10,000 nodes in a line.",
    idea="Ask every node: have you seen p or q? A node that IS one of them reports itself. All others pass on what they hear. The first node that hears something from BOTH sides is where the two ways meet.",
    recipe=dict(ask="Which of the two did you find? If both are here: where do they meet?", empty="A missing node reports nothing.",
                join="Something from both sides: it reports itself. From one side: it passes that on.",
                why="The paths from p and q up to the root meet at exactly one lowest node, and only there both messages arrive.", answer="What the root reports."),
    time="O(nodes)", space="O(depth)", legend={**LEGEND, "good": "found, or finished", "out": "not looked at"},
    why=intro("Messages that travel up.",
              ("Which node is the lowest one above both D and C? Go up from each: D, B, A and C, A. They meet at A.", small({3: "good", 2: "good", 0: "now"}, None, {2: "good", 0: "good", 1: "good"}, answer="A")),
              ("Nodes do not know their parents. So let the found nodes report upward: D tells B, and B tells A \"I have heard of D\". C tells A as well.",
               small({3: "good", 2: "good", 1: "c", 0: "now"}, {3: "found D", 1: "heard: D", 2: "found C"}, {2: "good", 0: "good", 1: "good"})),
              ("A hears from both sides. That can only happen at the meeting point: below it, one of the two is always missing.",
               small({3: "good", 2: "good", 1: "c", 0: "now"}, {0: "both!", 1: "heard: D", 2: "found C"}, {2: "good", 0: "good", 1: "good"}),
               ask("We look for D and E. Which node hears from both sides?", "B", ("A", "A hears only from B's side. C has nothing to report."))),
              ("And if one is above the other, say B and D? B reports itself without looking further. Nobody else reports anything, so B arrives at the top. Correct: B is its own ancestor.",
               small({1: "good", 3: "out", 4: "out", 0: "now"}, {1: "found B", 2: "nothing", 0: "answer B"}, {0: "good"})),
              label="The key insight"),
    notes={"cpp": "The function returns a pointer to a node. nullptr means: nothing found.",
           "java": "The function returns a node. null means: nothing found.",
           "python": "left or right gives the first one that is not None."},
    blocks={
        "stop": text("Found, or nothing here", "A missing node reports nothing. If this node is p or q, it reports itself at once.",
                     "If the other one is below it, this node is the answer. So looking further is not needed."),
        "below": text("Ask both children", "Each side reports p, q, their meeting point, or nothing."),
        "both": text("Heard from both sides", "p is on one side and q on the other. Their ways meet here.",
                     None, "Without this test the meeting point would pass on just one of the two."),
        "up": text("Pass it on", "At most one side has found something. Report that, or nothing."),
        "io": text("Read the input", "Builds the tree, reads p and q, and prints the value of the answer."),
    },
    frames={"stop": lca_stop, "below>": enter(lca_ask), "below": lambda e: MERGE, "both": lca_both, "up": lca_up},
    cases=[
        case("Different sides", "5 is on the left, 1 on the right.", [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1),
        case("One above the other", "4 lies below 5, so 5 is the answer.", [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4),
        case("Deep inside", "Both are far down on the left.", [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 6, 4),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Invert Binary Tree
# ═════════════════════════════════════════════════════════════════════════════

def turned(e, node=None, tones=None, **values):
    """The tree as it is now: the nodes glide to the places they have."""
    root = memory["root"] = e.calls[0].node or memory["root"]
    path = open_calls(e)
    done = {i: "good" for i in memory["told"]}
    colours = {**done, **{n.id: "a" for n in path}, **({node.id: "now"} if node else {}), **(tones or {})}
    return board(line_up("calls", "open calls: each waits for the one to its right", [n.val for n in path], memory["deep"] + 1, {k: "now" if k == len(path) - 1 else "a" for k in range(len(path))}),
                 graph=draw(colours, None, {(a.id, b.id): "a" for a, b in zip(path, path[1:])}, at=places(root, memory["deep"])), **values)


def invert_empty(e):
    node = e.a.node
    if len(e.calls) == 1:
        plant(node)
        return f"We stand at the root, {node.val}. Rule: swap your two children, then let each of them do the same.", turned(e, node)
    return MERGE


def invert_swap(e):
    node = e.a.node
    if leaf(node):
        return MERGE
    left, right = node.left, node.right
    if left and right:
        said = f"At {node.val}: swap {right.val} and {left.val}. Everything that hangs below them comes along."
    else:
        said = f"At {node.val}: there is only one child, {(left or right).val}. It moves from the {'right' if left else 'left'} to the {'left' if left else 'right'}."
    return (said, turned(e, node, {c.id: "c" for c in children(node)}),
            ask(f"Node {node.val} has {right.val if right else 'nobody'} on the left and {left.val if left else 'nobody'} on the right. Who is on the left after the swap?", left.val if left else "nobody",
                (right.val if right else "nobody", "The two change places.")))


def invert_below(e):
    memory["told"][e.a.node.id] = ""
    if len(e.calls) > 1:
        return MERGE
    return "Every node has swapped its children. The whole tree is now its own mirror image.", turned(e, None, {i: "good" for i in memory["vals"]})


explain(
    "Invert Binary Tree", "board", "invert",
    plain="Hold a mirror next to the tree: everything on the left is on the right now, and the other way round.",
    slow=None,
    idea="Swap the two children of the root. Whole halves change places, but inside they are still the wrong way round. So do the same at each child, and at their children, down to the leaves.",
    recipe=dict(ask="Mirror everything below you.", empty="A missing node has nothing to mirror.", join="It swaps its two children. Then both of them mirror themselves.",
                why="After the swap both halves are on the correct side. What is left to do lies inside the halves, and that is the same task again.", answer="The same tree, changed in place."),
    time="O(nodes)", space="O(depth)", legend={"now": "this node", "c": "just swapped", "a": "waiting", "good": "finished", "bad": "still wrong"},
    why=intro("Why one swap is not enough.",
              ("The mirror image of this tree has C on the left and B on the right.", small({0: "now", 1: "a", 2: "c"})),
              ("Swap B and C, with everything that hangs on them. The halves are on the right sides now. But look at D and E: D is still left of E.",
               board(graph=graph(SMALL, TWIGS, {0: "now", 1: "a", 2: "c", 3: "bad", 4: "bad"}, height=150, at={1: (.78, .5), 2: (.22, .5), 3: (.62, 1), 4: (.94, 1)}))),
              ("So B has to swap its children as well. Now everything is mirrored.",
               board(graph=graph(SMALL, TWIGS, {1: "now", 2: "good", 3: "good", 4: "good", 0: "good"}, height=150, at={1: (.78, .5), 2: (.22, .5), 3: (.94, 1), 4: (.62, 1)})),
               ask("How many nodes have to swap their children in this tree, not counting leaves?", 2, (1, "The root alone leaves D and E in the wrong order."), (5, "Leaves have no children to swap."))),
              label="The key insight"),
    notes={"cpp": "swap exchanges the two pointers. Nothing else moves in memory, however large the subtrees are.",
           "java": "Java has no swap, so one child is kept in a variable for a moment.",
           "python": "Both names on the right are read before anything is assigned, so no extra variable is needed."},
    blocks={
        "empty": text("Nothing to mirror", "The end of a branch."),
        "swap": text("Swap the children", "Only the two links change. The subtrees come along.",
                     None, "In languages without a swap: saving one child first is essential, or both sides end up the same."),
        "below": text("The same for both children", "Each half still has to be mirrored inside.", "The order does not matter: the two halves have nothing to do with each other."),
        "io": text("Read and print the tree", "Builds the nodes, and later prints them level by level with null for missing children."),
    },
    frames={"empty": invert_empty, "swap": invert_swap, "below": invert_below},
    cases=[
        case("Example", "Watch the whole halves move.", [4, 2, 7, 1, 3, 6, 9]),
        case("One child", "A single child changes sides.", [1, 2, None, 3]),
        case("Uneven", "Missing children are swapped as well.", [1, 2, 3, 4, None, None, 5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Symmetric Tree
# ═════════════════════════════════════════════════════════════════════════════

def pair(e, bad=False, only=None, **values):
    a, b = e.a.a, e.a.b
    colours = {i: "good" for i in memory["told"]}
    if a:
        colours[a.id] = "bad" if bad else "now"
    if b:
        colours[b.id] = "bad" if bad else "now"
    calls = [f"{c.a.val if c.a else '–'}|{c.b.val if c.b else '–'}" for c in e.calls if hasattr(c, "a")]
    return board(line_up("calls", "open calls: the pairs that are being compared", calls, max(1, memory["deep"]), {k: "now" if k == len(calls) - 1 else "a" for k in range(len(calls))}),
                 graph=draw(colours), **values)


def sym_missing(e):
    v = e.a
    if len([c for c in e.calls if hasattr(c, "a")]) == 1:
        plant(e.calls[0].root)
        if v.a is v.b is None:
            return "The root has no children. Two empty halves mirror each other.", pair(e)
    if not e.returned or v.a is None and v.b is None:
        return MERGE
    here = v.a or v.b
    return (f"On one side there is {here.val}, on the other side nobody. A mirror image would have a node in both places. Not symmetric.", pair(e, bad=True),
            ask(f"One place holds {here.val}, its mirror place is empty. Can the tree be symmetric?", "no", ("yes", "In a mirror image both places are filled, or both are empty.")))


def sym_values(e):
    v = e.a
    if e.returned:
        return (f"{v.a.val} and {v.b.val} stand in mirrored places but are different. Not symmetric.", pair(e, bad=True),
                ask(f"Mirrored places hold {v.a.val} and {v.b.val}. Can the tree be symmetric?", "no", ("yes", "Mirrored places must hold the same value.")))
    shown = pair(e)
    memory["told"].update({v.a.id: "", v.b.id: ""})
    if leaf(v.a) and leaf(v.b):
        return f"{v.a.val} and {v.b.val}: equal, and neither has children. This pair is fine.", shown
    return (f"{v.a.val} and {v.b.val} are equal. Next compare what hangs below: the two OUTER children with each other, then the two INNER ones.", shown,
            ask(f"{v.a.val} on the left has a left child. Which child of the right {v.b.val} is its mirror image?", "the right one", ("the left one", "A mirror turns left into right. Outer goes with outer.")) if v.a.left else None)


def fold(tones, done=None):
    points = [(.5, 0, 1), (.25, .5, 2), (.75, .5, 2), (.08, 1, 3), (.38, 1, 4), (.62, 1, 4), (.92, 1, 3)]
    return board(graph=graph(points, [(0, 1, None), (0, 2, None), (1, 3, None), (1, 4, None), (2, 5, None), (2, 6, None)], {**(done or {}), **tones}, height=150))


explain(
    "Symmetric Tree", "board", ("symmetric", "mirror"),
    plain="Fold the tree along a vertical line through the root. Do both halves match exactly?",
    slow="Mirroring one half and comparing it with the other works, but it needs a copy of half the tree.",
    idea="Walk through both halves at the same time, but mirrored: when one hand goes left, the other goes right. At each pair of places, both must be empty, or both must hold the same value.",
    recipe=dict(ask="Are these two subtrees mirror images of each other?", empty="Both missing: yes. Only one missing: no.",
                join="The values must be equal, the outer children must mirror each other, and the inner ones too.",
                why="Every place in the left half has exactly one mirror place in the right half, and all such pairs are compared.", answer="The answer for the two children of the root."),
    time="O(nodes)", space="O(depth)", legend={"now": "this pair", "good": "pairs that match", "bad": "no match", "a": "waiting", "c": "the second pair"},
    why=intro("Which places belong together.",
              ("The mirror line runs through the root. The left child is reflected onto the right child: 2 and 2.", fold({1: "now", 2: "now"})),
              ("On the next level: the OUTER ones belong together, 3 on the far left and 3 on the far right.", fold({3: "now", 6: "now"}, {1: "good", 2: "good"})),
              ("And the INNER ones: 4 and 4.", fold({4: "now", 5: "now"}, {1: "good", 2: "good", 3: "good", 6: "good"}),
               ask("The left 2 has the children 3 and 4. Which children, from left to right, must the right 2 have?", "4 and 3", ("3 and 4", "That would be a copy, not a mirror image."))),
              ("So one question compares two nodes a and b: same value? Then ask again for (a.left, b.right) and (a.right, b.left). Left with right, right with left.",
               fold({1: "now", 2: "now", 3: "a", 6: "a", 4: "c", 5: "c"})),
              label="The key insight"),
    notes={"cpp": "a == b compares the pointers. It is only true here if both are nullptr.",
           "java": "a == b compares the references. It is only true here if both are null.",
           "python": "a is b is only true here if both are None."},
    blocks={
        "missing": text("Is somebody missing?", "Both places empty: they match. Only one empty: they do not.",
                        None, "Without this test, reading the value of a missing node crashes the program."),
        "values": text("The same value?", "Different values in mirrored places: not symmetric."),
        "below": text("Outer pair, then inner pair", "Left child of one with the right child of the other, and the other way round. Both have to match.",
                      "&& (and) stops at the first mismatch, so nothing is compared in vain.",
                      "Comparing left with left would check whether the halves are equal, not whether they are mirrored."),
        "done": text("Start with the two halves", "The root lies on the mirror line, so it matches itself."),
        "io": text("Read the tree", "Builds the nodes and prints true or false."),
    },
    frames={"missing": sym_missing, "values": sym_values, "below": lambda e: MERGE,
            "done": lambda e: ("Every pair matches. The tree is symmetric: true." if e.result else "One pair does not match, so the comparison stops: false.",
                               board(line_up("calls", "open calls: the pairs that are being compared", [], max(1, memory["deep"])),
                                     graph=draw({i: "good" for i in memory["told"]} if not e.result else {i: "good" for i in memory["vals"]}), answer="true" if e.result else "false"))},
    cases=[
        case("Example", "Every place has its mirror image.", [1, 2, 2, 3, 4, 4, 3]),
        case("Leaning the same way", "Equal values, but both 3s hang on the right.", [1, 2, 2, None, 3, None, 3]),
        case("A wrong value", "The shape fits. One value does not.", [1, 2, 2, 3, 4, 5, 3]),
        case("One node", "Nothing to compare.", [1]),
    ])
