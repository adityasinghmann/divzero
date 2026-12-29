"""Binary search trees: smaller values on the left, larger ones on the right."""
import copy
from math import inf

from board import ask, board, graph, grid, intro, line_up, show
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names
from tree_draw import children, draw, first_call, leaf, level_of, lines, open_calls, places, plant, walk
from tree_orders import STACK_LEGEND, grow, part, sprout, stack_dive, stack_start, stack_visit, stacked

# ═════════════════════════════════════════════════════════════════════════════
# Validate Binary Search Tree
# ═════════════════════════════════════════════════════════════════════════════

def fence(low, high):
    if low == -inf and high == inf:
        return "any value"
    return f"below {high}" if low == -inf else f"above {low}" if high == inf else f"{low} to {high}"


def ranged(e, node=None, tone="now", **values):
    path = open_calls(e)
    colours = {**{i: "good" for i in memory["told"]}, **{n.id: "a" for n in path}, **({node.id: tone} if node else {})}
    subs = dict(memory["told"])
    subs.update({c.node.id: fence(c.low, c.high) for c in e.calls if c.node})
    v = e.a
    inside = [[show(v.low), node.val, show(v.high)]] if node else [[None] * 3]
    return board(grid("range", inside, "must lie strictly between the two borders", cols=["low", "value", "high"], tones={1: tone, 0: "a", 2: "a"} if node else {}),
                 graph=draw(colours, subs, {(a.id, b.id): "a" for a, b in zip(path, path[1:])}), **values)


def valid_empty(e):
    if len(e.calls) == 1 and e.a.node:
        plant(e.a.node)
    return MERGE


def valid_range(e):
    v, node = e.a, e.a.node
    left_open, right_open = v.low == -inf, v.high == inf
    rule = "The root may have any value" if left_open and right_open else f"{node.val} must be " + (f"below {v.high}" if left_open else f"above {v.low}" if right_open else f"above {v.low} and below {v.high}")
    q = None
    if not (left_open and right_open):
        q = ask(f"Here only values {fence(v.low, v.high).replace(' to ', ' < ? < ')} are allowed. Is {node.val} fine?", "no" if e.returned else "yes",
                ("yes" if e.returned else "no", f"{node.val} is not between the borders." if e.returned else f"{node.val} is between the borders."))
    if e.returned:
        parent = open_calls(e)[-2] if len(open_calls(e)) > 1 else None
        fits = parent and (node.val < parent.val) == (parent.left is not None and parent.left.id == node.id) and node.val != parent.val
        return (f"{rule}. It is not! " + (f"Compared with its parent {parent.val} it looks fine, but the border {v.low if node.val <= v.low else v.high} comes from further up." if fits else "This breaks the order.") + " Not a search tree.",
                ranged(e, node, "bad"), q)
    said = f"{rule}. " + ("" if left_open and right_open else "It is. ")
    parts = ([f"everything on its left must stay below {node.val}"] if node.left else []) + ([f"everything on its right above {node.val}"] if node.right else [])
    said += (" and ".join(parts) + ".").capitalize() if parts else "Nothing hangs below it."
    shown = ranged(e, node)
    memory["told"][node.id] = "ok"
    return said, shown, q


def valid_below(e):
    if len(e.calls) > 1:
        return MERGE
    return ("Every node lies between its borders. This is a search tree: true." if e.result else "One node is out of place, so the answer is false.", ranged(e, None, answer="true" if e.result else "false"))


FAN = [(.5, 0, 5), (.22, .5, 4), (.78, .5, 6), (.62, 1, 3), (.94, 1, 7)]


def fan(tones, subs=None, edges=None, **values):
    return board(graph=graph(FAN, [(0, 1, None), (0, 2, None), (2, 3, None), (2, 4, None)], tones, edges, subs, height=150), **values)


explain(
    "Validate Binary Search Tree", "board", "valid",
    plain="In a search tree, EVERYTHING on the left of a node is smaller than it, and EVERYTHING on the right is larger. Is this one a search tree?",
    slow="Checking, for every node, all values on its left and on its right takes up to 50 million steps for 10,000 nodes in a line.",
    idea="Walk down with two borders: the value must be above low and below high. Going left, the node's value becomes the new upper border. Going right, it becomes the new lower one. "
         "The borders remember everything that the nodes further up demand.",
    recipe=dict(ask="Is this subtree in order, with all values between low and high?", empty="A missing node breaks no rule: true.",
                join="Its own value must lie between the borders, and both sides must be fine with their tighter borders.",
                why="A value is right exactly when it respects every node above it, and the two borders are the strictest of those demands.", answer="What the root answers, starting without borders."),
    time="O(nodes)", space="O(depth)", legend={"now": "this node", "a": "waiting, or the borders", "good": "in order", "bad": "breaks the order"},
    why=intro("The mistake almost everybody makes.",
              ("Compare each node with its children: 4 < 5, 6 > 5, 3 < 6, 7 > 6. All fine. So is this a search tree?", fan({0: "good", 1: "good", 2: "good", 3: "good", 4: "good"})),
              ("No! 3 lies on the right side of 5, where everything must be larger than 5. Its parent does not mind, but its grandparent does.", fan({0: "now", 3: "bad"}, None, {1: "bad", 2: "bad"}),
               ask("3 is smaller than its parent 6. Which node does it conflict with?", 5, (6, "3 is on the left of 6 and smaller. That is fine."), (4, "4 is on another branch and has no say here."))),
              ("So every node carries the demands of ALL nodes above it. But two of them are enough: the largest \"must be above\" and the smallest \"must be below\". 6 must be above 5.",
               fan({2: "now"}, {2: "above 5"})),
              ("Going left from 6 adds \"below 6\", and \"above 5\" stays. So this place allows only values between 5 and 6. 3 is caught at once.",
               fan({3: "bad"}, {2: "above 5", 3: "5 to 6"})),
              label="The key insight"),
    notes={"cpp": "The borders are long long, because the values themselves may be the smallest and the largest int.",
           "java": "The borders are long, because the values themselves may be the smallest and the largest int.",
           "python": "low < value < high checks both borders at once. inf is larger than every number."},
    blocks={
        "empty": text("Nothing here", "A missing node cannot break the order."),
        "range": text("Between the borders?", "Equal is not allowed either: the values must be strictly smaller or larger.",
                      None, "Comparing only with the parent misses values that conflict with a node further up."),
        "below": text("Tighter borders", "Left side: below this value. Right side: above this value. The other border stays as it was.",
                      "The borders come from all nodes on the way down, not only from the parent."),
        "io": text("Read the tree", "Builds the nodes, starts without borders, and prints true or false."),
    },
    frames={"empty": valid_empty, "range": valid_range, "below": valid_below},
    cases=[
        case("Example", "Every value is between its borders.", [5, 3, 8, 1, 4, None, 9]),
        case("The trap", "3 gets along with its parent, but not with the root.", [5, 4, 6, None, None, 3, 7]),
        case("Equal values", "Equal is not smaller.", [2, 2, 3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Kth Smallest Element in a BST
# ═════════════════════════════════════════════════════════════════════════════

def kth_visit(e):
    said, shown, q = stack_visit(e)
    v, node = e.a, e.a.node
    k = len(memory["order"])
    nth = {1: "smallest", 2: "2nd smallest", 3: "3rd smallest"}.get(k, f"{k}th smallest")
    if e.returned:
        return f"{node.val} comes off: the {nth} value. That is the one we want. Stop, and leave the rest of the tree alone.", stacked(e, now=node, answer=node.val), None
    after = f"Next comes its right side, starting at {node.right.val}." if node.right else f"It has no right side, so {v.stack[-1].val} is next." if v.stack else ""
    return f"{node.val} is on top: the {nth} value. {v.k} more to go. {after}", stacked(e, now=node, to_go=v.k), q


def sorted_tree(tones, order, stack=(), **values):
    points = [(.5, 0, 5), (.25, .5, 3), (.75, .5, 6), (.1, 1, 2), (.4, 1, 4)]
    return board(line_up("stack", "stack: the next one is on the right", stack, 3, {k: "a" for k in range(len(stack))}), line_up("order", "in rising order", order, 5, {k: "good" for k in range(len(order))}),
                 graph=graph(points, [(0, 1, None), (0, 2, None), (1, 3, None), (1, 4, None)], tones, height=150), **values)


explain(
    "Kth Smallest Element in a BST", "board", "kth_smallest",
    plain="The values of a search tree in rising order: which one is number k?",
    slow="Collecting all values and sorting them works, but it ignores that the tree is sorted already, and it always looks at every node.",
    idea="In a search tree, going from left to right means going from small to large. So walk through it in inorder, with a stack, and count. The k-th node that comes off the stack is the answer, "
         "and the walk stops right there.",
    recipe=dict(keep="A stack of nodes whose left side is in progress, and how many values are still to come.", start="The stack is empty, and we stand at the root.",
                step="Go left to the end. Take the top node and count it. If it was the k-th, stop. Otherwise go to its right child.",
                why="Everything on the left of a node is smaller, so it comes off before the node. The nodes come off in rising order.", answer="The node at which the count reaches 0."),
    time="O(depth + k)", space="O(depth)", legend={**STACK_LEGEND, "out": "never looked at"},
    why=intro("Why nothing has to be sorted.",
              ("Read this search tree from left to right: 2, 3, 4, 5, 6. It is in order! That is no accident.", sorted_tree({3: "good", 1: "good", 4: "good", 0: "good", 2: "good"}, [2, 3, 4, 5, 6])),
              ("Smaller values are always on the left. So the smallest of all is found by going left until it ends: 2.", sorted_tree({0: "a", 1: "a", 3: "now"}, [2], [5, 3])),
              ("The nodes on the way wait on a stack. After 2 comes 3, then the right side of 3, which is 4, then 5.", sorted_tree({0: "a", 3: "good", 1: "good", 4: "now"}, [2, 3, 4], [5]),
               ask("2 and 3 are done. 5 waits on the stack, and 3 has the right child 4. Which value is the 3rd smallest?", 4, (5, "4 is on the left side of 5, so it comes first."), (6, "6 is larger than 5. It comes last."))),
              ("For the 3rd smallest value, we stop here. 5 is still on the stack, and nobody ever looked at 6. In a big tree that saves almost all the work.",
               sorted_tree({0: "a", 3: "good", 1: "good", 4: "good", 2: "out"}, [2, 3, 4], [5])),
              label="The key insight"),
    notes={"cpp": "while (true) never runs forever here: k is at most the number of nodes, so return is always reached.",
           "java": "while (true) never runs forever here: k is at most the number of nodes, so return is always reached.",
           "python": "while True never runs forever here: k is at most the number of nodes, so return is always reached."},
    blocks={
        "start": text("An empty stack", "node is where we stand: at the root."),
        "dive": text("Left as far as it goes", "Everything on the left is smaller, so it comes first. The nodes on the way wait on the stack."),
        "visit": text("Take the next smallest", "The top of the stack is the smallest value that is left. Count it, and stop at the k-th.",
                      "Its left side is done, and all others on the stack are larger."),
        "turn": text("Continue on its right", "The values there are larger than this one, but smaller than everything on the stack.",
                     None, "Going back to the stack at once would skip the right side."),
        "io": text("Read the input", "Builds the tree, reads k and prints the value."),
    },
    frames={"start": stack_start("in rising order", lambda e: f"We want the { {1: 'smallest', 2: '2nd smallest', 3: '3rd smallest'}.get(e.a.k, str(e.a.k) + 'th smallest')} value. We stand at the root, {e.a.node.val}. Smaller values are on its left."),
            "dive": stack_dive, "visit": kth_visit, "turn": lambda e: MERGE},
    cases=[
        case("Example", "The walk stops before it reaches the right side.", [5, 3, 6, 2, 4, None, None, 1], 3),
        case("In a right side", "The answer hangs on the right of a smaller node.", [5, 2, 8, 1, 3, 7, 9], 3),
        case("The largest", "k is the number of nodes, so everything is visited.", [2, 1, 3], 3),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Lowest Common Ancestor of a BST
# ═════════════════════════════════════════════════════════════════════════════

def trail_to(e, node, tones=None, **values):
    way = memory["way"]
    v = e.a
    ids = {x: i for i, x in memory["vals"].items()}
    colours = {**{i: "a" for i in way}, ids[v.p]: "c", ids[v.q]: "c", node.id: "now", **(tones or {})}
    return board(graph=draw(colours, {ids[v.p]: "p", ids[v.q]: "q"}, {pair: "a" for pair in zip(way, way[1:])}), p=v.p, q=v.q, **values)


def bst_step(side):
    def frame(e):
        old, new = e.b.node, e.a.node
        if old.id == new.id:
            return MERGE
        v = e.a
        memory["way"].append(new.id)
        word = "smaller" if side == "left" else "larger"
        return (f"{v.p} and {v.q} are both {word} than {old.val}. So both are on its {side}, and so is their meeting point. Go to {new.val}.", trail_to(e, new),
                ask(f"We stand at {old.val} and look for {v.p} and {v.q}. Where do we go?", f"{side}", ("right" if side == "left" else "left", f"Both values are {word}, so they are on the {side}."),
                    ("stay here", f"Both are on the same side of {old.val}, so they meet further down.")))
    return frame


def bst_first(e):
    root = e.a.node
    if root.id:
        return MERGE  # not the root: the walk is under way
    plant(root, way=[root.id])
    return f"We look for the place where the ways to {e.a.p} and {e.a.q} part. Start at the root, {root.val}.", trail_to(e, root)


def bst_split(e):
    v, node = e.a, e.a.node
    if node.val in (v.p, v.q):
        other = v.q if node.val == v.p else v.p
        said = f"We stand at {node.val}, one of the two. {other} is somewhere below it. A node counts as its own ancestor, so {node.val} is the answer."
    else:
        low, high = sorted((v.p, v.q))
        said = f"{low} is smaller than {node.val}, {high} is larger. One is on the left, the other on the right: here the ways part. {node.val} is the answer."
    return (said, trail_to(e, node, {node.id: "good"}, answer=node.val),
            ask(f"We stand at {node.val} and look for {v.p} and {v.q}. What now?", "this is it", ("go left", "Not both values are smaller."), ("go right", "Not both values are larger.")))


def signpost(tones, edges=None, subs=None, **values):
    points = [(.5, 0, 6), (.25, .5, 2), (.75, .5, 8), (.1, 1, 0), (.4, 1, 4)]
    return board(graph=graph(points, [(0, 1, None), (0, 2, None), (1, 3, None), (1, 4, None)], tones, edges, subs, height=150), **values)


explain(
    "Lowest Common Ancestor of a BST", "board", "meeting",
    plain="Two values in a search tree. Walk down from the root to both of them. At which node do the two ways part?",
    slow="The solution for ordinary trees looks at all nodes. It works here too, but it does not use that the tree is sorted.",
    idea="In a search tree every node is a signpost: smaller values left, larger ones right. As long as p and q point to the same side, go there. At the first node where they do not, the ways part.",
    recipe=dict(keep="Only the node where we stand.", start="At the root, which is above everything.",
                step="Both values smaller: go left. Both larger: go right. Otherwise stop.",
                why="As long as both are on one side, that side holds their meeting point too. When they are not, no node further down is above both.", answer="The node where we stop."),
    time="O(depth)", space="O(1)", legend={"now": "we stand here", "a": "the way down", "c": "p and q", "good": "the ways part here", "out": "not looked at"},
    why=intro("Every node is a signpost.",
              ("Where is 4? At the root 6 you know at once: 4 is smaller, so it is on the left. You never have to look at the right side.", signpost({0: "now", 4: "c", 2: "out"}, {0: "a", 1: "out"})),
              ("Now two values, 0 and 4. At 6 both are smaller. So both are on the left, and the place where their ways part is there too.", signpost({0: "a", 1: "now", 3: "c", 4: "c", 2: "out"}, {0: "a", 1: "out"})),
              ("At 2: 0 is smaller, 4 is larger. One goes left, the other goes right. The ways part here, so 2 is the lowest node above both.",
               signpost({1: "good", 3: "c", 4: "c"}, {2: "a", 3: "a"}), ask("We look for 2 and 8 and stand at 6. What do we do?", "stop here", ("go left", "8 is larger than 6, so it is not on the left."), ("go right", "2 is smaller than 6, so it is not on the right."))),
              ("Only one way from the top down was visited. In a balanced tree with a million nodes that is about 20 looks.", signpost({1: "good", 0: "a", 2: "out"}, {0: "a", 1: "out"})),
              label="The key insight"),
    notes={"cpp": "If p or q is the node itself, neither of the first two tests is true, so the loop stops there. Correct.",
           "java": "If p or q is the node itself, neither of the first two tests is true, so the loop stops there. Correct.",
           "python": "If p or q is the node itself, neither of the first two tests is true, so the loop stops there. Correct."},
    blocks={
        "left": text("Both on the left", "If both values are smaller than this node, the answer lies on its left."),
        "right": text("Both on the right", "If both are larger, it lies on its right.",
                      None, "Using <= or >= here would walk past a node that is itself p or q."),
        "split": text("The ways part", "One smaller and one larger, or this node is one of the two. This is the answer.",
                      "Every node further down has lost one of the two."),
        "io": text("Read the input", "Builds the tree, reads both values and prints the answer."),
    },
    frames={"left>": bst_first, "left": bst_step("left"), "right": bst_step("right"), "split": bst_split},
    cases=[
        case("Deep inside", "First left, then right, then the ways part.", [8, 3, 10, 1, 6, None, 14, None, None, 4, 7], 4, 7),
        case("At the root", "One value on each side of the root.", [6, 2, 8, 0, 4, 7, 9], 2, 8),
        case("One above the other", "2 is above 4, so it is the answer itself.", [6, 2, 8, 0, 4, 7, 9], 2, 4),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Sorted Array to Height-Balanced BST
# ═════════════════════════════════════════════════════════════════════════════

def nums_row(low, high, middle):
    nums = memory["nums"]
    return grid("nums", nums, "nums", cols=range(len(nums)), tones=part(low, high, middle, len(nums)))


def middle_first(e):
    v = e.a
    if len(e.calls) == 1:
        plant(grow(v.nums, lambda low, high: (low + high) // 2), nums=v.nums)
        return f"A sorted list. Which value should be the root? The one in the middle: then both sides get the same number of values, give or take one.", sprout(0, None, nums_row(0, len(v.nums) - 1, None))
    return MERGE


def middle_split(e):
    v, node = e.a, e.a.node
    low, high, m = v.low, v.high, v.middle
    made = node.id + 1
    shown = sprout(made, node.id, nums_row(low, high, m), formula=f"middle = ({low} + {high}) / 2 = {m}@now")
    count = high - low + 1
    if count == 1:
        return f"Only {node.val} is left in this part. It becomes a leaf.", shown
    left, right = v.nums[low:m], v.nums[m + 1:high + 1]
    said = f"Places {low} to {high}: the middle is place {m}, so {node.val} is the root of this part."
    if count % 2 == 0:
        said += " With an even count there are two middle values, and the task wants the left one."
    said += f" {names(left).capitalize() if left else 'Nothing'} {'go' if len(left) > 1 else 'goes'} left, {names(right)} {'go' if len(right) > 1 else 'goes'} right."
    return (said, shown, ask(f"This part holds {' '.join(map(str, v.nums[low:high + 1]))}. Which value becomes its root?", node.val,
                             *([(v.nums[m + 1], "With two middle values, the task wants the left one.")] if count % 2 == 0 else []), (v.nums[low], "Then everything would hang on one side.") if low != m else (v.nums[high], "The left one of the middle values.")))


def shelf(tones, spots, height=150):
    points = [(.5, 0, 4), (.25, .5, 2), (.75, .5, 6), (.12, 1, 1), (.38, 1, 3), (.62, 1, 5), (.88, 1, 7)]
    return graph(points, [(0, 1, None), (0, 2, None), (1, 3, None), (1, 4, None), (2, 5, None), (2, 6, None)], tones, spots, height=height)


def shelf_step(row, shown):
    tones = {i: shown.get(i, "hide") for i in range(7)}
    parent = [None, 0, 0, 1, 1, 2, 2]
    return board(grid("l", [1, 2, 3, 4, 5, 6, 7], "a sorted list", tones=row), graph=shelf(tones, {i - 1: "hide" for i in range(1, 7) if tones[i] == "hide" or tones[parent[i]] == "hide"}))


explain(
    "Sorted Array to Height-Balanced BST", "board", "build",
    plain="Turn a sorted list into a search tree that is as flat as possible: no side may be more than one level deeper than the other.",
    slow="Inserting the values one after the other gives a tree that leans to one side completely: with 10,000 values, 10,000 levels.",
    idea="Take the middle value as the root. Everything before it is smaller and goes left, everything after it is larger and goes right. Both halves are sorted lists again, so do the same with each.",
    recipe=dict(ask="Build a flat tree from the values at places low to high.", empty="low > high: no values, no node.",
                join="The middle value becomes the node. The part before it becomes the left side, the part after it the right side.",
                why="Halves differ by at most one value, so their trees differ by at most one level.", answer="The node for the whole list."),
    time="O(n)", space="O(log n)", legend={"now": "the middle value", "a": "goes to the left", "b": "goes to the right", "good": "built", "out": "not in this part", "bad": "a chain, far too deep"},
    why=intro("Why the middle.",
              ("The numbers 1 to 7, sorted. If 1 became the root, all others would be larger and hang on its right: a long chain, with 7 levels.", shelf_step({0: "bad"}, {})),
              ("With 4 as the root, three values go left and three go right. That is as fair as it gets.", shelf_step({0: "a", 1: "a", 2: "a", 3: "now", 4: "b", 5: "b", 6: "b"}, {0: "now"}),
               ask("The left part is 1 2 3. Which value should be its root?", 2, (1, "Then 2 and 3 would both hang on one side."), (3, "Then 1 and 2 would both hang on one side."))),
              ("The same question for each half: the middle of 1 2 3 is 2, the middle of 5 6 7 is 6. Then only single values are left. 7 values, 3 levels.",
               shelf_step({}, {0: "good", 1: "good", 2: "good", 3: "good", 4: "good", 5: "good", 6: "good"})),
              ("Notice how the tree grew from its root down, always from the middle of a part. The list was never copied: two numbers, low and high, say which part is meant.",
               shelf_step({0: "a", 1: "now", 2: "b", 3: "out", 4: "out", 5: "out", 6: "out"}, {0: "good", 1: "now"})),
              label="The key insight"),
    notes={"cpp": "(low + high) / 2 rounds down, and so takes the left one of two middle values.",
           "java": "(low + high) / 2 rounds down, and so takes the left one of two middle values.",
           "python": "// divides and rounds down, and so takes the left one of two middle values."},
    blocks={
        "empty": text("An empty part", "No values, so no node: the parent has no child here."),
        "middle": text("The middle becomes the node", "Half of the values are smaller, half are larger."),
        "below": text("Both halves", "The part before the middle builds the left side, the part after it the right side.",
                      "Everything before the middle is smaller and everything after it larger, so the order of a search tree is right by itself."),
        "up": text("Hand it to the parent", "The subtree is complete."),
        "io": text("Read and print", "Reads the list and prints the tree level by level."),
    },
    frames={"empty": middle_first, "middle": middle_split, "below": lambda e: MERGE,
            "up": lambda e: MERGE if len(e.calls) > 1 else (f"{'Both values' if len(memory['nums']) == 2 else 'All ' + plural(len(memory['nums']), 'value')} are in place, on {plural(memory['deep'] + 1, 'level')}." if len(memory["nums"]) > 1 else "One value, one node.",
                                                           sprout(len(memory["vals"]), None, nums_row(0, len(memory["nums"]) - 1, None)))},
    cases=[
        case("Example", "Five values, three levels.", [-10, -3, 0, 5, 9]),
        case("Two middle values", "With four values, the left one of the middle two is taken.", [1, 2, 3, 4]),
        case("Two values", "The smaller one becomes the root.", [1, 3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Delete Node in a BST
# ═════════════════════════════════════════════════════════════════════════════

def cut(node, key):
    """What the program does, to know all links that will ever be needed."""
    if node is None:
        return None
    if key < node.val:
        node.left = cut(node.left, key)
    elif key > node.val:
        node.right = cut(node.right, key)
    elif not node.left or not node.right:
        return node.left or node.right
    else:
        low = node.right
        while low.left:
            low = low.left
        node.val = low.val
        node.right = cut(node.right, low.val)
    return node


def pruned(e, root, tones=None, **values):
    """The tree as it is now. Nodes that are gone are hidden, the others glide to their places."""
    now = walk(root)
    here = {n.id for n in now}
    links = set(lines(root)) if root else set()
    colours = {i: "hide" for i in memory["vals"] if i not in here}
    colours.update({i: t for i, t in (tones or {}).items() if i in here})
    spots = {**{i: memory["spots"][i] for i in memory["vals"]}, **(places(root, memory["deep"]) if root else {})}
    return board(graph=draw(colours, None, {pair: None if pair in links else "hide" for pair in memory["edges"]}, at=spots, labels={n.id: n.val for n in now}), **values)


def root_now(e):
    return e.calls[0].node


def del_missing(e):
    v = e.a
    if len(e.calls) == 1:
        plant(v.node)
        final = cut(copy.deepcopy(v.node), v.key)
        memory["edges"] = list(dict.fromkeys(memory["edges"] + (lines(final) if final else [])))
        memory["key"] = v.key
    if v.node is None:
        return f"There is no node here, so {v.key} is not in the tree. Nothing has to be deleted.", pruned(e, root_now(e))
    return MERGE


def path_tones(e):
    return {n.id: "a" for n in open_calls(e)}


def del_search(e):
    v, node = e.a, e.a.node
    if v.key == node.val:
        return MERGE
    side = "left" if v.key < node.val else "right"
    again = v.key != memory["key"]
    child = getattr(node, side)
    return (f"{'Look for the old ' + str(v.key) + '. It' if again else 'We want to delete ' + str(v.key) + '. It'} is {'smaller' if side == 'left' else 'larger'} than {node.val}, so it can only be on the {side}.",
            pruned(e, root_now(e), {**path_tones(e), node.id: "now"}, key=v.key),
            ask(f"We look for {v.key} and stand at {node.val}. Where do we go?", side, ("right" if side == "left" else "left", f"{v.key} is {'smaller' if side == 'left' else 'larger'} than {node.val}.")))


def moved(e, before, said):
    """A step after a link has changed, if it has."""
    a, b = root_now(e), before
    if set(lines(a)) == set(lines(b)):
        return MERGE
    return said, pruned(e, a, {n.id: "a" for n in open_calls(e)[:-1]} | {e.a.node.id: "good"})


def del_searched(e):
    v, node = e.a, e.a.node
    old = e.b.node
    side = "left" if v.key < node.val else "right"
    was, now = getattr(old, side), getattr(node, side)
    if (was and was.id) == (now and now.id):
        return MERGE
    return (f"{node.val} gets the answer from below: {'its ' + side + ' child is now ' + str(now.val) if now else 'it has no ' + side + ' child any more'}. {was.val} is no longer linked, so it is gone." if was else MERGE,
            pruned(e, root_now(e), {**path_tones(e), node.id: "now", **({now.id: "good"} if now else {})}))


def del_simple(e):
    v, node = e.a, e.a.node
    if not e.returned:
        return MERGE
    heir = node.left or node.right
    said = f"Found {node.val}. " + (f"It has only one child, {heir.val}. So {heir.val} can take its place, with everything below it." if heir else "It is a leaf. Nobody hangs on it, so it can simply go.")
    q = ask(f"{node.val} has to go. It has {'only the child ' + str(heir.val) if heir else 'no children'}. What takes its place?", heir.val if heir else "nothing",
            ("nothing" if heir else "its parent", "Then everything below it would be lost." if heir else "The parent stays where it is."))
    out = [(said, pruned(e, root_now(e), {**path_tones(e), node.id: "bad", **({heir.id: "c"} if heir else {})}), q)]
    if len(e.calls) == 1:
        out.append((f"{node.val} was the root. " + (f"{heir.val} is the new root." if heir else "The tree is empty now."), pruned(e, heir, {heir.id: "good"} if heir else {}, **({} if heir else {"tree": "EMPTY"}))))
    return out


def del_successor(e):
    v, node = e.a, e.a.node
    old = e.b.node.val
    if old == node.val:
        return MERGE  # still going left
    low = v.following
    return [(f"Found {old}, but it has two children, and its parent can take only one. We need a value that fits between both sides: the smallest one on the right. Go right once, then left to the end: {low.val}.",
             pruned(e, e.b.node if len(e.calls) == 1 else _with(e, old), {**path_tones(e), node.id: "bad", low.id: "c"}),
             ask(f"{old} has two children. Which value can take its place?", low.val, (node.right.val, f"Then {low.val}, which is smaller, would be on the wrong side.") if node.right.val != low.val else (node.left.val, "The task asks for the smallest value of the RIGHT side."),
                 (node.right.right.val, "The smaller values on the right side would then be in the wrong place.") if node.right.right else (old, "That is the one to be deleted."))),
            (f"Write {low.val} into the node. It is larger than everything on the left and smaller than everything else on the right. But now {low.val} is there twice.",
             pruned(e, root_now(e), {**path_tones(e), node.id: "good", low.id: "bad"}))]


def _with(e, val):
    """The tree with the old value still in the node."""
    root = copy.deepcopy(root_now(e))
    next(n for n in walk(root) if n.id == e.a.node.id).val = val
    return root


def del_again(e):
    v, node = e.a, e.a.node
    return (f"The second {node.val} is gone. It had no left child, so this was one of the easy cases.", pruned(e, root_now(e), {**path_tones(e), node.id: "good"}))


def del_up(e):
    if len(e.calls) > 1:
        return MERGE
    same = set(memory["vals"].values()) == {n.val for n in walk(e.a.node)}
    return ("The tree is as it was." if same else "Done. The tree is still sorted: smaller on the left, larger on the right.", pruned(e, e.a.node, {n.id: "good" for n in walk(e.a.node)}))


def gap(tones, edges=None, labels=None, at=None, **values):
    points = [(.5, 0, 5), (.25, .5, 2), (.75, .5, 8), (.6, 1, 6), (.92, 1, 9)]
    return board(graph=graph(points, [(0, 1, None), (0, 2, None), (2, 3, None), (2, 4, None)], tones, edges, height=150, labels=labels, at=at), **values)


explain(
    "Delete Node in a BST", "board", "erase",
    plain="Take one value out of a search tree. The tree has to stay sorted: smaller values left, larger ones right.",
    slow="Collecting all other values and building a new tree works, but it touches every node, and the tree looks completely different afterwards.",
    idea="Search the node: left if the key is smaller, right if it is larger. With at most one child, that child moves up into its place. With two children, copy the next larger value into the node, "
         "and delete that value from the right side, where it is always an easy case.",
    recipe=dict(ask="Delete the key from this subtree, and tell me its new root.", empty="A missing node: the key is not there, nothing changes.",
                join="It hangs what it gets back onto the correct side. The node with the key answers with its replacement.",
                why="The next larger value is the smallest one on the right side. It fits between both sides, and it has no left child.", answer="The new root of the whole tree."),
    time="O(depth)", space="O(depth)", legend={"now": "we stand here", "a": "the way here", "bad": "has to go", "c": "takes its place", "good": "in its new place"},
    why=intro("Three cases, and only one of them is hard.",
              ("Delete 6: a leaf. Nobody hangs on it. Cut it off, done.", gap({3: "bad"}, {2: "bad"})),
              ("Delete 5: it has two children, and only one place becomes free above them. Who can stand there? Everything on the left must be smaller than it, everything on the right larger.", gap({0: "bad", 1: "a", 2: "a"})),
              ("Take the next larger value: go right once, then left as far as possible. That is 6, the smallest one on the right side.", gap({0: "bad", 2: "a", 3: "c"}, {1: "a", 2: "a"}),
               ask("5 is deleted. Would 8 also fit in its place, with 6 and 9 staying on the right?", "no", ("yes", "6 is smaller than 8, so it would be on the wrong side."))),
              ("Copy 6 to the top, and delete the old 6 further down. It went left to the end, so it has no left child: always an easy case.", gap({0: "good", 3: "hide"}, {2: "hide"}, {0: "6"})),
              label="The key insight"),
    notes={"cpp": "The function is called erase, because delete is a word of the language. A long-running program would also free the memory of the removed node.",
           "java": "The removed node is not linked any more, so Java frees its memory by itself.",
           "python": "The removed node is not linked any more, so Python frees its memory by itself."},
    blocks={
        "missing": text("Not found", "The search has reached the end of a branch. The key is not in the tree."),
        "search": text("Left or right", "Searches on the side where the key must be, and hangs the answer back in the same place.",
                       "The answer is the same subtree without the key, so its place does not change.",
                       "Without storing the answer, the parent would still point to the deleted node."),
        "simple": text("At most one child", "The child moves up. If there is none, the answer is nobody.",
                       "Everything below the child was on this side of all nodes above, and still is."),
        "successor": text("Two children", "The smallest value on the right side takes the place: once right, then left to the end.",
                          "It is larger than everything on the left and smaller than the rest of the right side."),
        "again": text("Remove the copy", "Deletes that value from the right side. It has no left child, so this is an easy case."),
        "up": text("Answer the parent", "This subtree keeps its root."),
        "io": text("Read and print", "Builds the tree, reads the key, and prints the new tree level by level."),
    },
    frames={"missing": del_missing, "search>": del_search, "search": lambda e: MERGE if e.a.key == e.a.node.val else del_searched(e), "simple": del_simple, "successor": del_successor, "again": del_again, "up": del_up},
    cases=[
        case("Two children", "The hard case: 4 takes the place of 3.", [5, 3, 6, 2, 4, None, 7], 3),
        case("One child", "7 moves up, with everything below it.", [5, 3, 6, 2, 4, None, 7], 6),
        case("The root", "The next larger value lies deeper on the right.", [5, 2, 9, None, None, 7, 10, 6, 8], 5),
        case("Only the root", "The tree is empty afterwards.", [1], 1),
        case("Not there", "The search ends at a missing node.", [5, 3, 6], 9),
    ])
