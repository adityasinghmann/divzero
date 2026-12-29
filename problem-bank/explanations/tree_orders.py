"""Trees and their traversals: inorder with a stack, and building trees from lists."""
from types import SimpleNamespace

from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names
from tree_draw import children, draw, leaf, plant, walk

# ═════════════════════════════════════════════════════════════════════════════
# Inorder with a stack (also used by Kth Smallest)
# ═════════════════════════════════════════════════════════════════════════════

STACK_LEGEND = {"now": "written down now", "a": "on the stack", "good": "done", "c": "added just now"}


def stacked(e, now=None, fresh=(), order=None, **values):
    stack = e.a.stack
    order = memory["order"] if order is None else order
    colours = {**{i: "good" for i in memory["told"]}, **{n.id: "a" for n in stack}, **{n.id: "c" for n in fresh}, **({now.id: "now"} if now else {})}
    size = memory["deep"] + 1
    return board(line_up("stack", "stack: the next one is on the right", [n.val for n in stack], size, {k: "c" if n.id in {f.id for f in fresh} else "a" for k, n in enumerate(stack)}),
                 line_up("order", memory["title"], order, min(13, len(memory["vals"])), {k: "good" for k in range(len(order))}),
                 graph=draw(colours), **values)


def stack_start(title, said):
    def frame(e):
        plant(e.a.node, order=[], title=title, before=0)
        return said(e), stacked(e)
    return frame


def stack_dive(e):
    v = e.a
    if not e.alone or len(v.stack) <= memory["before"]:
        return MERGE
    new = v.stack[memory["before"]:]
    memory["before"] = len(v.stack)
    vals = names([n.val for n in new])
    if len(new) == 1:
        return f"Put {vals} on the stack. It has no left child, so nothing comes before it here.", stacked(e, fresh=new)
    return (f"Go left as far as it goes, and put every node on the way on the stack: {vals}. None of them may be written down before its left side is done. {new[-1].val} has no left side.", stacked(e, fresh=new),
            ask(f"The stack gets {vals}, in this order. Which one comes off first?", new[-1].val, (new[0].val, "Its left side is not done yet. The last one on is the first one off.")))


def stack_visit(e, more=None):
    v, node = e.a, e.a.node
    memory["before"] = len(v.stack)
    memory["order"].append(node.val)
    shown = stacked(e, now=node)
    memory["told"][node.id] = ""
    after = f"Next comes its right side, starting at {node.right.val}." if node.right else "It has no right side" + (f", so the next one is on the stack: {v.stack[-1].val}." if v.stack else ".")
    q = ask(f"{node.val} has just been written down, and it has {'the right child ' + str(node.right.val) if node.right else 'no right child'}. What happens next?",
            f"look at {node.right.val}" if node.right else f"take {v.stack[-1].val} off the stack",
            (f"take {v.stack[-1].val} off the stack" if node.right else "stop", "First the right side of this node has to be done." if node.right else "There are still nodes on the stack.")) if v.stack else None
    return f"{node.val} is on top, and its left side is done. Write it down. {after}", shown, q


def tripod(tones, order, stack=(), **values):
    points = [(.5, 0, "D"), (.25, .5, "B"), (.75, .5, "E"), (.1, 1, "A"), (.4, 1, "C")]
    return board(line_up("stack", "stack: the next one is on the right", stack, 3, {k: "a" for k in range(len(stack))}),
                 line_up("order", "written down", order, 5, {k: "good" for k in range(len(order))}),
                 graph=graph(points, [(0, 1, None), (0, 2, None), (1, 3, None), (1, 4, None)], tones, height=150), **values)


explain(
    "Binary Tree Inorder Traversal", "board", "inorder",
    plain="Read the tree from left to right, as if all nodes fell straight down onto a line. For each node: first everything on its left, then the node, then everything on its right.",
    slow="The recursive solution is short, but in many languages a tree with 10,000 levels makes it crash, because every open call takes room on a small stack.",
    idea="Keep the open nodes on a stack of your own. Go left as far as possible and put every node on the stack. Take the top one off, write it down, and continue with its right child in the same way.",
    recipe=dict(keep="A stack of nodes whose left side is in progress.", start="The stack is empty, and we stand at the root.",
                step="Go left to the end, putting everything on the stack. Take the top node, write it down, go to its right child.",
                why="The top of the stack is always the node with everything on its left finished.", answer="The values in the order in which they left the stack."),
    time="O(nodes)", space="O(depth)", legend=STACK_LEGEND,
    why=intro("What a stack is good for here.",
              ("Which node comes first? Not the root D: everything on its left comes before it. Not B either. Go left until it ends: A.", tripod({0: "now", 1: "now", 3: "good"}, [])),
              ("On the way we passed D and B. They are not done, only postponed. Put them on a stack, so that we find our way back.", tripod({0: "a", 1: "a", 3: "a"}, [], ["D", "B", "A"])),
              ("Take A off: written. Then B is on top, and its left side is done. So B comes next.", tripod({0: "a", 1: "now", 3: "good"}, ["A", "B"], ["D"]),
               ask("A and B are written down. D is on the stack, and B has a right child C. Which one comes next?", "C", ("D", "C belongs to the left side of D, so it comes before D."))),
              ("After B comes its right side, C. Only then is D on top again. The stack brings back the postponed nodes in exactly the right order: the last one first.",
               tripod({0: "now", 1: "good", 3: "good", 4: "good"}, ["A", "B", "C", "D"])),
              label="The key insight"),
    notes={"cpp": "A vector works as a stack: push_back, back and pop_back all work at its end.",
           "java": "ArrayDeque is the usual stack in Java. The old class Stack is slower.",
           "python": "A list works as a stack: append and pop both work at its end."},
    blocks={
        "start": text("Nothing written yet", "An empty stack and an empty list. node is where we stand: at the root."),
        "dive": text("Left as far as it goes", "Puts every node on the way on the stack. If there is no node here, nothing happens.",
                     "Each of these nodes has to wait for its left side.",
                     "Checking only the stack would stop before the first step, because it is empty at the start."),
        "visit": text("Take the top node", "Its left side is done, so it is written down now."),
        "turn": text("Continue on its right", "The right side is handled in the same way: left as far as it goes, and so on. If it is missing, the next round takes the top of the stack."),
        "done": text("Everything is written", "No node here and none on the stack."),
        "io": text("Read the tree", "Builds the nodes and prints the values."),
    },
    frames={"start": stack_start("written down", lambda e: f"We stand at the root, {e.a.node.val}. " + ("But everything on its left has to come first." if e.a.node.left else "Nothing is on its left, but the rule stays the same: always look left first.")), "dive": stack_dive, "visit": stack_visit,
            "turn": lambda e: MERGE, "done": lambda e: (f"No node is left. The order is {' '.join(map(str, e.result))}.", stacked(e, answer=" ".join(map(str, e.result))))},
    cases=[
        case("Example", "A node with both children on the left side.", [4, 2, 6, 1, 3, 5]),
        case("Zigzag", "Right first, then left.", [1, None, 2, 3]),
        case("Only right children", "The stack never holds more than one node.", [1, None, 2, None, 3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Building a tree from ranges
# ═════════════════════════════════════════════════════════════════════════════

def grow(values, split, low=0, high=None):
    """The finished tree, with ids in the order in which the program makes the nodes. split(low, high) is the place of the root."""
    count = [0]

    def build(low, high):
        if low > high:
            return None
        node = SimpleNamespace(id=count[0], val=None, left=None, right=None)
        count[0] += 1
        k = split(low, high)
        node.val, node.place = values[k], k
        node.left, node.right = build(low, k - 1), build(k + 1, high)
        return node

    return build(0, len(values) - 1)


def sprout(made, now=None, *grids, tones=None, **values):
    """The part of the finished tree that exists already: the nodes with an id below made."""
    colours = {i: "hide" if i >= made else "now" if i == now else "good" for i in memory["vals"]}
    colours.update(tones or {})
    return board(*grids, graph=draw(colours, None, {(a, b): "hide" if b >= made else None for a, b in memory["edges"]}), **values)


def part(low, high, middle=None, size=0):
    """Colours for a list of which only low..high matters."""
    out = {k: "out" for k in range(size) if not low <= k <= high}
    out.update({k: "a" if middle is None or k < middle else "b" for k in range(low, high + 1)})
    if middle is not None:
        out[middle] = "now"
    return out


def twin_lists(e, made, low, high, middle, **values):
    pre, ino = memory["pre"], memory["ino"]
    n = len(pre)
    return [grid("pre", pre, "preorder: root first", cols=range(n), tones={k: "now" if k == made - 1 else "out" if k < made - 1 else None for k in range(n)}),
            grid("ino", ino, "inorder: left side, root, right side", cols=range(n), tones=part(low, high, middle, n) if low is not None else {})]


def rebuild_start(e):
    v = e.a
    if not hasattr(v, "roots"):
        return MERGE
    count = iter(v.preorder)
    place = v.place
    plant(grow(v.inorder, lambda low, high: place[next(count)]), pre=v.preorder, ino=v.inorder)
    return ("Two lists of the same tree. Preorder names each root BEFORE its parts. Inorder puts each root BETWEEN its left and its right part. Together they give the tree away.",
            sprout(0, None, *twin_lists(e, 0, None, None, None)))


def rebuild_split(e):
    v = e.a
    if not hasattr(v, "node"):
        return MERGE
    node, low, high = v.node, v.low, v.high
    middle = v.place[node.val]
    left, right = memory["ino"][low:middle], memory["ino"][middle + 1:high + 1]
    made = node.id + 1
    shown = sprout(made, node.id, *twin_lists(e, made, low, high, middle))
    if low == high:
        return f"The next value in preorder is {node.val}. Its part of the inorder list holds only {node.val} itself, so it is a leaf.", shown
    said = f"The next value in preorder is {node.val}: the root of this part. In inorder, {names(left) if left else 'nothing'} {'stand' if len(left) > 1 else 'stands'} to its left and {names(right) if right else 'nothing'} to its right. "
    said += "So those form its left and right subtrees." if left and right else f"So it has only a {'left' if left else 'right'} side."
    return (said, shown,
            ask(f"{node.val} is a root. Its part of the inorder list is {' '.join(map(str, memory['ino'][low:high + 1]))}. What is in its left subtree?", names(left) if left else "nothing",
                (names(right) if right else "nothing", f"That stands to the right of {node.val}."), (names([*left, *right]), "Both sides together. Only what stands before it belongs to the left.")))


SPLIT = [(.5, 0, "B"), (.2, .9, "A"), (.8, .9, "D")]


def lists(pre_tones, in_tones, tones, edges=None):
    return board(grid("pre", list("BADCE"), "preorder: root first", tones=pre_tones), grid("ino", list("ABCDE"), "inorder: left side, root, right side", tones=in_tones),
                 graph=graph([(.4, 0, "B"), (.12, .5, "A"), (.68, .5, "D"), (.5, 1, "C"), (.86, 1, "E")], [(0, 1, None), (0, 2, None), (2, 3, None), (2, 4, None)],
                             {**{i: "hide" for i in range(5)}, **tones}, {**{i: "hide" for i in range(4)}, **{i: None for i in (edges or [])}}, height=140))


explain(
    "Build Tree from Preorder and Inorder", "board", ("rebuild", "build"),
    plain="Somebody wrote down the same tree twice, in two different orders. Draw the tree again from these two lists.",
    slow="Searching each root in the inorder list, and copying parts of the lists, takes up to 50 million steps for 10,000 nodes.",
    idea="The first value in preorder is the root. Find it in inorder: everything before it is the left subtree, everything after it the right one. Do the same for both parts. "
         "A dictionary tells the place of every value at once, and two numbers, low and high, replace all copying.",
    recipe=dict(ask="Build the subtree whose values are inorder[low] to inorder[high].", empty="low > high: no values, no node.",
                join="It takes the next value of preorder as its root, finds it in inorder, and builds the left part and then the right part.",
                why="Preorder lists a root, then its whole left subtree, then its right one. If the parts are built in this order, the next unused value is always the right root.",
                answer="The node for the whole list."),
    time="O(nodes)", space="O(nodes)", legend={"now": "the root of this part", "a": "its left part", "b": "its right part", "good": "built", "out": "not part of this, or used"},
    why=intro("Why it takes both lists.",
              ("Preorder is B A D C E. The first value is the root: B. But where does the left side end and the right side begin? Preorder does not say.", lists({0: "now"}, {}, {0: "now"})),
              ("Inorder does. Look for B in it: A stands before it, C D E after it. So A is the left side, and C D E the right side.", lists({0: "now"}, {0: "a", 1: "now", 2: "b", 3: "b", 4: "b"}, {0: "now"}),
               ask("B is the root. In inorder A stands before it, C D E after it. How many nodes has the right subtree?", 3, (4, "A stands before B, so it belongs to the left."), (1, "All three values after B belong to it."))),
              ("Next in preorder is A. It is the root of the left part, which has only this value.", lists({1: "now", 0: "out"}, {0: "now", 1: "out", 2: "out", 3: "out", 4: "out"}, {0: "good", 1: "now"}, [0])),
              ("Then D: the root of C D E. C stands before it, E after it. The same rule again, on a smaller part.", lists({2: "now", 0: "out", 1: "out"}, {0: "out", 1: "out", 2: "a", 3: "now", 4: "b"}, {0: "good", 1: "good", 2: "now"}, [0, 1])),
              label="The key insight"),
    notes={"cpp": "int& next is shared by all calls: each one takes the next unused value of preorder.",
           "java": "next is a field of the class, so all calls share it: each one takes the next unused value of preorder.",
           "python": "iter(preorder) hands out one value after the other, and next(roots) takes the next unused one."},
    blocks={
        "start": text("Where is each value?", "A dictionary from value to place in the inorder list. All values are different, so it is unique.",
                      None, "Searching the list for every root would cost up to n steps each time."),
        "empty": text("An empty part", "No values, so no node: the parent has no child here."),
        "root": text("The next root", "The next unused value of preorder is the root of this part.",
                     "Preorder names the root of a part before anything else in it.",
                     "Building the right side first would take the values in the wrong order."),
        "split": text("Left part, right part", "Finds the root in inorder. What stands before it goes left, what stands after it goes right."),
        "up": text("Hand it to the parent", "The subtree is complete."),
        "done": text("The whole list", "Starts with everything from the first place to the last."),
        "io": text("Read and print", "Reads both lists and prints the tree level by level."),
    },
    frames={"start": rebuild_start, "empty": lambda e: MERGE, "root": lambda e: MERGE, "split>": rebuild_split, "split": lambda e: MERGE, "up": lambda e: MERGE,
            "done": lambda e: ("All values of preorder are used. The tree is complete.", sprout(len(memory["vals"]), None, *twin_lists(e, 0, None, None, None)))},
    cases=[
        case("Example", "The right side has two leaves.", [3, 9, 20, 15, 7], [9, 3, 15, 20, 7]),
        case("Six nodes", "Both sides have to be split again.", [4, 2, 1, 3, 6, 5], [1, 2, 3, 4, 5, 6]),
        case("Leaning", "Same preorder as a tree that leans to the right. Only inorder tells the difference.", [1, 2, 3], [3, 2, 1]),
    ])
