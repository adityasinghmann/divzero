"""Linked lists that are cut, joined, or walked side by side."""
from board import ask, board, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, opening
from list_draw import after, ids, place, plant, row_of, show, sketch, word

JOIN = {"now": "taken just now", "a": "front of a", "b": "front of b", "good": "in the new list"}


def fronts(v):
    """The two nodes that are compared."""
    return {**({v.a.id: "a"} if v.a else {}), **({v.b.id: "b"} if v.b else {})}


# ═════════════════════════════════════════════════════════════════════════════
# Merge Two Sorted Lists
# ═════════════════════════════════════════════════════════════════════════════

def join_start(e):
    a, b = ids(e.b.a), ids(e.b.b)
    h = e.a.dummy.id
    plant(e.a, max(5, len(a) + len(b) + 1), 3, names=("a", "b", "tail"), labels={h: "H"})
    memory.update(h=h, new=[])
    place([h], 0)
    place(a, 1, 1)
    place(b, 2, 1)
    return "Below are the two sorted lists. Above, a helper node H: behind it, the new list will grow. tail is always its last node, H at the beginning.", show(e, fronts(e.a))


def join_take(e):
    b, v = e.b, e.a
    x, y = b.a, b.b
    from_a = x.val <= y.val
    node = x if from_a else y
    memory["new"].append(node.id)
    place(memory["new"], 0, 1)
    same = x.val == y.val
    said = (f"{x.val} and {y.val} are equal. Then a goes first." if same else f"Compare the two fronts: {x.val} and {y.val}. {node.val} is smaller" + (", and nothing in either list is smaller than that." if len(memory["new"]) == 1 or not from_a and len(memory["new"]) == 2 else "."))
    rest = v.a if from_a else v.b
    more = f" Its arrow still points to {rest.val}. That will be changed when the next node comes." if rest and len(memory["new"]) == 1 else ""
    old = memory["next"].get(memory["new"][-2] if len(memory["new"]) > 1 else memory["h"])
    return (f"{said} It moves behind {'H' if len(memory['new']) == 1 else memory['vals'][memory['new'][-2]]}.{more}", show(e, {**{i: "good" for i in memory["new"]}, **fronts(v), node.id: "now"}, {(memory["new"][-2] if len(memory["new"]) > 1 else memory["h"], node.id): "now"}),
            ask(f"The fronts are {x.val} and {y.val}. Which one is next?", f"the {node.val} of {'a' if from_a else 'b'}", (f"the {(y if from_a else x).val} of {'b' if from_a else 'a'}", "For equal values, the program takes a, because it tests <=." if same else "It is larger, so it has to wait.")))


def join_rest(e):
    v = e.a
    rest = ids(v.a or v.b)
    name = "a" if v.a else "b"
    old = list(memory["new"])
    memory["new"] += rest
    place(memory["new"], 0, 1)
    return (f"{'b' if v.a else 'a'} is empty. What is left of {name} ({word(rest)}) is sorted already, and nothing in it is smaller than what we have. One arrow is enough: hang it on as a whole.", show(e, {**{i: "good" for i in old}, **{i: "now" for i in rest}}, {((old or [memory["h"]])[-1], rest[0]): "now"}, names=("tail",)),
            ask(f"One list is empty, and {plural(len(rest), 'node')} {'is' if len(rest) == 1 else 'are'} left in the other. How many arrows have to be changed?", 1, (len(rest), "They hang together already."), (0, "The end of the new list has to point to them.")))


explain(
    "Merge Two Sorted Lists", "board", "merge",
    plain="Two sorted chains. Make one sorted chain out of all their nodes.",
    slow="Copying all values into an array and sorting them forgets that both lists are sorted already.",
    idea="The smallest of all nodes is at the front of one of the two lists. So compare only the two fronts, take the smaller one, and hang it onto the new list. When one list is empty, hang on the rest of the other.",
    recipe=dict(keep="The fronts of a and b, and tail, the end of the new list.", start="A helper node H. The new list grows behind it, and tail = H.", step="Compare the fronts, hang the smaller one behind tail, move on in that list.",
                why="Both lists are sorted, so everything behind a front is at least as large. The smaller front is the smallest of all that is left.", answer="The node behind H."),
    time="O(n + m)", space="O(1)", legend=JOIN,
    why=intro("Two queues, one door.",
              ("Two groups of people wait, each sorted by height, the smallest in front. Everybody has to go through one door, the smallest first.", sketch([2, 5, 8, 3, 4], {(0, 1): None, (1, 2): None, (3, 4): None}, None, None, [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1)], 5, 2)),
              ("Who is the smallest of all? It can only be one of the two in front! Everybody else stands behind somebody smaller. So one comparison is enough: 2 goes.", sketch([2, 5, 8, 3, 4], {(0, 1): None, (1, 2): None, (3, 4): None}, {0: "now", 3: "b"}, None, [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1)], 5, 2),
               ask("2 has gone. Who is next?", 3, (5, "3 is smaller, at the front of the other queue."), (4, "4 stands behind 3."))),
              ("After 3 and 4, the second queue is empty. 5 and 8 can go through one after the other, without any comparison.", sketch([2, 5, 8, 3, 4], {(0, 3): None, (3, 4): None, (4, 1): "now", (1, 2): None}, {0: "good", 3: "good", 4: "good", 1: "now", 2: "now"}, None, [(0, 0), (3, 0), (4, 0), (1, 0), (2, 0)], 5, 2)),
              label="The key insight"),
    notes={"cpp": "The helper node lies on the stack. Only its next is ever used.", "java": "dummy never moves. tail walks along with the end of the new list.", "python": "a or b gives the list that is not empty."},
    blocks={
        "start": text("A helper for the beginning", "The new list grows behind H, so the first node is no special case."),
        "take": text("The smaller front", "Hang it behind tail and move on in its list. tail moves to the new end.", "With <=, equal values keep their order: a before b."),
        "rest": text("Hang on the rest", "One list is empty. The other one is sorted, so it can be added as a whole."),
        "done": text("The new list", "It begins behind H."),
        "io": text("Read the input", "Reads both lists, and prints the joined one."),
    },
    frames={"start": opening("dummy")(join_start), "take": join_take, "rest": join_rest,
            "done": lambda e: (f"Everything hangs behind H: {word(ids(e.result))}.", show(e, {i: "good" for i in memory["new"]}, names=()))},
    cases=[
        case("Example", "Equal values occur, too.", [1, 2, 4], [1, 3, 4]),
        case("One after the other", "Everything in b is smaller. Then a is added as a whole.", [7, 9], [2, 3]),
        case("One node each", "The shortest input.", [5], [1]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Sort List
# ═════════════════════════════════════════════════════════════════════════════

def level(e):
    """How deep the recursion is: the number of open calls of sort_list."""
    return sum(hasattr(c, "head") for c in e.calls)


def sort_small(e):
    if len(e.calls) == 1:
        memory.clear()
        order = ids(e.b.head)
        n = len(order)
        deep = 0
        while 1 << deep < n:
            deep += 1
        plant(e.b, max(5, n), deep + 1, names=(), limit=n)
        memory.update(order=order, n=n)
        place(order)
        if e.returned:
            return [("One node. Can it be cut? No, and it need not be.", show(e)), ("A single node is always sorted. This is where every cutting ends.", show(e, {order[0]: "good"}))]
        return f"{plural(n, 'node')}, unsorted. A list with a single node is sorted. So cut the list in half, and the halves again, until only single nodes are left. Then join them in order.", show(e)
    return MERGE


def sort_cut(e):
    v = e.a
    left, right = ids(v.head), ids(v.second)
    row = level(e)
    first = memory["spots"][left[0]][0]
    place(left, row, first)
    place(right, row, first + len(left))
    return (f"Cut {word(left + right)} in the middle: slow has stopped at {v.slow.val}, and its arrow is removed. Now there are two lists: {word(left)} and {word(right)}.",
            show(e, {**{i: "a" for i in left}, **{i: "b" for i in right}}),
            ask(f"Where is {word(left + right)} cut?", f"after {v.slow.val}", *[(f"after {memory['vals'][i]}", "The two halves should be as equal as possible.") for i in (left + right)[:-1] if i != v.slow.id][:2]) if len(left + right) > 2 else None)


def sort_take(e):
    b, v = e.b, e.a
    row = level(e) - 1
    from_a = b.a.val <= b.b.val
    node = b.a if from_a else b.b
    if memory.get("join") is None:
        memory["join"] = [], min(memory["spots"][i][0] for i in ids(b.a) + ids(b.b))
    done, first = memory["join"]
    done.append(node.id)
    place(done, row, first)
    return (f"Compare the fronts {b.a.val} and {b.b.val}: {node.val} {'is smaller' if b.a.val != b.b.val else 'comes first'} and goes up into the joined list.", show(e, {**{i: "good" for i in done}, **fronts(v), node.id: "now"}),
            ask(f"Two sorted lists: {word(ids(b.a))} and {word(ids(b.b))}. Which node comes next?", node.val, ((b.b if from_a else b.a).val, "The other front is smaller.")))


def sort_rest(e):
    v = e.b
    row = level(e) - 1
    rest = ids(v.a or v.b)
    done, first = memory["join"]
    memory["join"] = None
    place(done + rest, row, first)
    whole = done + rest
    end = " Everything is sorted." if len(whole) == memory["n"] else ""
    return f"One list is empty, so the rest, {word(rest)}, is hung on as a whole. Joined: {word(whole)}.{end}", show(e, {**{i: "good" for i in done}, **{i: "now" for i in rest}})


HALF = [4, 2, 1, 3]


def tower(spots, links, tones=None, **more):
    return sketch(HALF, links, tones, None, spots, 5, 3, **more)


explain(
    "Sort List", "board", ("sort_list", "merge"),
    plain="Sort a linked list. There is no way to jump to a certain place in it, only forward from node to node.",
    slow="Taking the smallest node out again and again: 5 billion steps for 100,000 nodes.",
    idea="Joining two SORTED lists is easy: always compare only the two fronts. So cut the list in half, sort each half in the same way, and join them. A half with a single node is sorted already, so the cutting comes to an end. This is merge sort, and it never needs to jump.",
    recipe=dict(ask="sort_list(head): the first node of the same nodes, sorted.", empty="A single node is sorted already.", join="Cut in the middle, sort both halves, join them.",
                why="Each level of cutting has n nodes to join, and there are only about 17 levels for 100,000 nodes.", answer="What the first call returns."),
    time="O(n log n)", space="O(log n) for the recursion", legend={"now": "taken just now", "a": "first half, or front of a", "b": "second half, or front of b", "good": "joined, in order"},
    why=intro("Cut until it is trivial, then join.",
              ("4 2 1 3. Sorting that directly means jumping back and forth, and a linked list cannot do that.", tower([(k, 0) for k in range(4)], row_of(4))),
              ("Cut it in half, and again. Now there are four lists with one node each. A list with one node is always sorted!", tower([(k, 2) for k in range(4)], {}, {k: "good" for k in range(4)})),
              ("Now only join, and always two sorted lists: 4 and 2 become 2 4. 1 and 3 become 1 3.", tower([(1, 1), (0, 1), (2, 1), (3, 1)], {(1, 0): None, (2, 3): None}, {0: "good", 1: "good", 2: "good", 3: "good"})),
              ("Once more: the fronts are 2 and 1. 1 goes first, then 2, then 3, and 4 is left. Sorted, and nobody ever had to jump.", tower([(3, 0), (1, 0), (0, 0), (2, 0)], {(2, 1): None, (1, 3): None, (3, 0): None}, {k: "good" for k in range(4)}),
               ask("8 nodes. How often can you halve until only single nodes are left?", 3, (4, "8, 4, 2, 1: that is halving three times."), (8, "All lists of a level are halved at the same time."))),
              label="The key insight"),
    notes={"cpp": "The recursion is only about 17 calls deep, because each call halves the list.", "java": "fast starts at head.next, so that two nodes are cut into one and one.", "python": "fast starts at head.next, so that two nodes are cut into one and one."},
    blocks={
        "small": text("One node?", "A single node is sorted. Here the cutting ends.", None, "Without this test, the recursion would never stop."),
        "split": text("Find the middle", "slow and fast: when fast is at the end, slow is in the middle."),
        "cut": text("Cut", "The second half begins behind slow. Then slow's arrow is removed.", None, "Without removing the arrow, the first half would still contain the second one."),
        "halves": text("Sort both halves", "Each half is sorted in just the same way."),
        "join": text("Join them", "Both halves are sorted now, so only the fronts have to be compared."),
        "empty": text("A helper for the beginning", "The joined list grows behind a helper node."),
        "take": text("The smaller front", "Hang it onto the end of the joined list."),
        "rest": text("Hang on the rest", "One list is empty. The other one is sorted already."),
        "io": text("Read the input", "Builds the list, and prints it sorted."),
    },
    frames={"small": sort_small, "split": lambda e: MERGE, "cut": sort_cut, "halves": lambda e: MERGE, "join": lambda e: MERGE, "empty": lambda e: MERGE, "take": sort_take, "rest": sort_rest},
    cases=[
        case("Example", "Four nodes, two levels.", [4, 2, 1, 3]),
        case("Odd number", "The halves differ by one node.", [5, -1, 3, 0, 4]),
        case("One node", "Nothing to cut.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Add Two Numbers as Lists
# ═════════════════════════════════════════════════════════════════════════════

def number(order):
    return int("".join(str(memory["vals"][i]) for i in reversed(order)))


def sum_start(e):
    a, b = ids(e.b.a), ids(e.b.b)
    h = e.a.dummy.id
    wide = max(len(a), len(b))
    plant(e.a, max(5, wide + 2), 3, len(a) + len(b) + wide + 2, names=("a", "b", "tail"), labels={h: "H"})
    memory.update(h=h, new=[], numbers=(number(a), number(b)), wide=wide)
    place(a, 0, 1)
    place(b, 1, 1)
    place([h], 2)
    x, y = memory["numbers"]
    return f"The digits stand backwards: a is {x}, b is {y}. So the ones are in front, exactly where adding on paper begins. The sum will grow behind the helper node H.", show(e, fronts(e.a), carry=0)


def sum_add(e):
    v = e.a
    k = len(memory["new"])
    column = ("ones", "tens", "hundreds", "thousands")[k] if k < 4 else f"column {k + 1}"
    x, y = v.a.val if v.a else None, v.b.val if v.b else None
    parts = [str(d) for d in (x, y) if d is not None] + ([f"{v.carry} carried"] if v.carry else [])
    if x is None and y is None:
        said = f"Both lists are at their end, but there is still a {v.carry} to carry. So one more column is needed."
    else:
        said = (f"The {column}: {' + '.join(parts)} = {v.total}." if len(parts) > 1 else f"The {column}: only a {v.total}, and nothing was carried.") + (" One list has ended. It counts as 0." if None in (x, y) else "")
    return said, show(e, {**{i: "good" for i in memory["new"]}, **fronts(v)}, carry=v.carry, total=v.total), ask(f"{' + '.join(parts)}: which digit is written, and what is carried?", f"write {v.total % 10}, carry {v.total // 10}",
                                                                                                                   (f"write {v.total}, carry 0", "Only one digit fits into a node.") if v.total > 9 else (f"write 0, carry {v.total}", "It fits into one digit, so nothing is carried."), (f"write {v.total // 10}, carry {v.total % 10}", "The other way round: the ones are written, the ten is carried.")) if len(parts) > 1 else None


def sum_write(e):
    v = e.a
    node = v.tail
    memory["next"][node.id], memory["vals"][node.id] = None, node.val
    old = memory["new"][-1] if memory["new"] else memory["h"]
    memory["new"].append(node.id)
    place(memory["new"], 2, 1)
    said = f"{v.total} is {v.carry} ten and {node.val} {'one' if node.val == 1 else 'ones'}. Write {node.val} into a new node, and carry {v.carry}." if v.total > 9 else f"{v.total} is a single digit. Write it into a new node. Nothing to carry."
    return said, show(e, {**{i: "good" for i in memory["new"]}, **fronts(v), node.id: "now"}, {(old, node.id): "now"}, carry=v.carry)


explain(
    "Add Two Numbers as Lists", "board", "add",
    plain="Two numbers are written digit by digit into two lists, with the ones first. Write their sum in the same way.",
    slow="Turning the lists into ordinary numbers fails: with 1000 digits they do not fit into any number type of C++ or Java.",
    idea="Add as you learned on paper: from the ones to the left, column by column, and carry a 1 when a column reaches 10. The lists are stored backwards, so the ones are in front: just walk along both.",
    recipe=dict(keep="The two current digits, and the carry.", start="The first nodes, which are the ones. Carry 0.", step="Add both digits and the carry. Write the last digit of the total into a new node, carry the rest.",
                why="A column is at most 9 + 9 + 1 = 19, so the carry is never more than 1.", answer="The node behind H, when both lists and the carry are used up."),
    time="O(n + m)", space="O(1) besides the answer", legend={**JOIN, "now": "written just now", "a": "digit of a", "b": "digit of b", "good": "the sum so far", "c": "carried"},
    why=intro("Adding on paper, only from left to right.",
              ("342 + 465. On paper you begin on the right, with the ones: 2 + 5. In the lists, the ones come first: 2 4 3 and 5 6 4.", sketch([2, 4, 3, 5, 6, 4], {(0, 1): None, (1, 2): None, (3, 4): None, (4, 5): None}, {0: "a", 3: "b"}, {0: "ones", 1: "tens", 2: "hundreds"}, [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)], 4, 3)),
              ("2 + 5 = 7. Then 4 + 6 = 10: that does not fit into one digit. Write 0, and carry 1 to the next column.",
               sketch([2, 4, 3, 5, 6, 4], {(0, 1): None, (1, 2): None, (3, 4): None, (4, 5): None}, {0: "good", 3: "good", 1: "a", 4: "b"}, {0: "ones", 1: "tens", 2: "hundreds"}, [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)], 4, 3, sum_so_far="7 0", carry=1)),
              ("3 + 4 and the carried 1: 8. The sum is 7 0 8, read backwards: 807. Correct!", sketch([2, 4, 3, 5, 6, 4], {(0, 1): None, (1, 2): None, (3, 4): None, (4, 5): None}, {k: "good" for k in range(6)}, {0: "ones", 1: "tens", 2: "hundreds"}, [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)], 4, 3, sum_so_far="7 0 8", carry=0),
               ask("9 + 9 and a carried 1. What is written, and what is carried?", "write 9, carry 1", ("write 19, carry 0", "Only one digit fits into a node."), ("write 1, carry 9", "The ones are written, the ten is carried."))),
              label="The key insight"),
    notes={"cpp": "a ? a->val : 0 counts a list that has ended as 0.", "java": "a != null ? a.val : 0 counts a list that has ended as 0.", "python": "a.val if a else 0 counts a list that has ended as 0."},
    blocks={
        "start": text("Begin with the ones", "Both lists begin with the ones. The loop runs while there is a digit or a carry left.", None, "Without \"or carry\", 999 + 1 would give 000."),
        "add": text("Add one column", "Both digits and the carry. A list that has ended counts as 0."),
        "write": text("Write one digit", "The last digit of the total goes into a new node. What is left, 0 or 1, is carried."),
        "step": text("Next column", "Both lists move on, if they are not at their end."),
        "done": text("The sum", "It begins behind H, again with the ones first."),
        "io": text("Read the input", "Reads both lists, and prints the sum."),
    },
    frames={"start": opening("dummy")(sum_start), "add": sum_add, "write": sum_write, "step": lambda e: MERGE,
            "done": lambda e: (f"The sum list is {word(ids(e.result))}. Read backwards: {memory['numbers'][0]} + {memory['numbers'][1]} = {number(memory['new'])}.", show(e, {i: "good" for i in memory["new"]}, names=()))},
    cases=[
        case("Example", "342 + 465 = 807.", [2, 4, 3], [5, 6, 4]),
        case("A new column", "999 + 1 has one digit more than 999.", [9, 9, 9], [1]),
        case("Different lengths", "The shorter number counts as 0 from its end on.", [5], [7, 2, 1]),
        case("Single digits", "No carry.", [2], [3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Reorder List
# ═════════════════════════════════════════════════════════════════════════════

def zip_start(e):
    order = ids(e.b.head)
    plant(e.b, max(5, len(order)), 2, names=("slow", "fast"), lines=1)
    memory.update(order=order, turned=[], woven=[])
    place(order)
    n = len(order)
    if n < 3:
        return "Two nodes: first, last. That is the right order already, and the program will not spoil it." if n == 2 else "One node. There is nothing to deal.", show(e, {e.a.slow.id: "now"})
    return "First, last, second, second to last ... The way from the back is the problem: a list only goes forward. Part 1: find the middle, with a slow and a fast walker.", show(e, {e.a.slow.id: "now"})


def zip_middle(e):
    v = e.a
    return f"slow goes one step, to {v.slow.val}. fast goes two, to {v.fast.val}." + ("" if v.fast.next and v.fast.next.next else f" fast cannot take two more. So the first half ends at {v.slow.val}."), show(e, {v.slow.id: "a", v.fast.id: "c"})


def zip_cut(e):
    v = e.a
    if hasattr(e.b, "prev"):
        return MERGE
    front, back = ids(v.head), ids(v.cur)
    memory.update(front=front, back=back)
    if not back:
        return "There is no second half, so nothing has to be done.", show(e, {i: "a" for i in front}, names=())
    place(back, 1, 1)
    return f"Part 2: cut behind {v.slow.val}. The second half is {word(back)}. We need it from the back, so turn its arrows around.", show(e, {**{i: "a" for i in front}, **{i: "b" for i in back}}, names=("cur",))


def zip_turn(e):
    v = e.a
    node = v.prev
    memory["turned"].insert(0, node.id)
    done = memory["turned"]
    rest = ids(v.cur)
    picture = show(e, {**{i: "a" for i in memory["front"]}, **{i: "b" for i in memory["back"]}, node.id: "now"}, {(done[0], done[1]): "now"} if len(done) > 1 else {}, names=("prev", "cur"))
    return f"Turn {node.val}: " + (f"it points back to {memory['vals'][done[1]]} now." if len(done) > 1 else "it will be the last one, so it points to nothing.") + ("" if rest else f" The second half is turned: {word(done)}."), picture


def zip_zip(e):
    if hasattr(e.b, "a"):
        return MERGE
    v = e.a
    if not v.b:
        return MERGE
    place(ids(v.b), 1, 0)
    return f"Part 3: two lists lie side by side now, {word(ids(v.a))} and {word(ids(v.b))}. Close them like a zipper: one from above, one from below.", show(e, {**{i: "a" for i in ids(v.a)}, **{i: "b" for i in ids(v.b)}}, names=("a", "b"))


def zip_weave(e):
    b, v = e.b, e.a
    x, y = b.a, b.b
    memory["woven"] += [x.id, y.id]
    done = memory["woven"]
    rest_a, rest_b = ids(v.a) if v.a and v.a.id not in done else [], ids(v.b)
    place(done, 0, 0)
    place([i for i in rest_a if i not in done], 0, len(done))
    place(rest_b, 1, len(done))
    here = {(x.id, y.id): "now", **({(y.id, rest_a[0]): "now"} if rest_a else {})}
    return (f"{x.val} points to {y.val}" + (f", and {y.val} points to {v.a.val}, the next one from above." if rest_a else ". Everything is woven in.") + f" So far: {word(done)}.", show(e, {**{i: "good" for i in done}, **{i: "a" for i in rest_a}, **{i: "b" for i in rest_b}, y.id: "now"}, here, names=("a", "b")),
            ask(f"Above waits {x.val}, below {y.val}. What does {x.val} point to?", f"to {y.val}", *([(f"to {x.next.val}", f"{y.val} from the back has to come in between.")] if x.next else []), ("to nothing", f"Then {y.val} would be lost.")))


explain(
    "Reorder List", "board", "reorder",
    plain="Deal the list from both ends: the first node, the last one, the second one, the second to last one, and so on.",
    slow="Walking to the last node again and again: 2.5 billion steps for 100,000 nodes.",
    idea="The trouble is the way back from the end. So cut the list in the middle and turn the second half around. Now \"from the back\" has become \"from the front\", and both halves can be closed like a zipper.",
    recipe=dict(keep="Three known tools, one after the other.", start="slow and fast at the first node.", step="Find the middle. Turn the second half around. Weave the two halves together.",
                why="The last node is needed first, the second to last next, and so on. That is exactly the second half in reversed order.", answer="The list still begins at its first node."),
    time="O(n)", space="O(1)", legend={"now": "changed just now", "a": "first half (or slow)", "b": "second half", "c": "fast", "good": "in the new order"},
    why=intro("Three tools you know already.",
              ("A B C D E should become A E B D C. A, then the last one, E. But from A there is no quick way to E, and none from E back to D.", sketch("ABCDE", row_of(5), {0: "a", 4: "b"}, None, None, 5, 2)),
              ("Cut in the middle and turn the second half around. Then E is in front, and D behind it: just the order in which they are needed.", sketch("ABCDE", {(0, 1): None, (1, 2): None, (4, 3): "now"}, {0: "a", 1: "a", 2: "a", 3: "b", 4: "b"}, None, [(0, 0), (1, 0), (2, 0), (1, 1), (0, 1)], 5, 2)),
              ("Now close the zipper: A from above, E from below, B from above, D from below, and C is left. A E B D C!", sketch("ABCDE", {(0, 4): "now", (4, 1): "now", (1, 3): "now", (3, 2): "now"}, {k: "good" for k in range(5)}, None, [(0, 0), (2, 0), (4, 0), (3, 0), (1, 0)], 5, 2),
               ask("1 2 3 4 5 6 is cut into 1 2 3 and 4 5 6. How does the second half look when the zipper begins?", "6 5 4", ("4 5 6", "Then 4 would come after 1, but we need 6."), ("5 4 6", "It is turned around completely."))),
              label="The key insight"),
    notes={"cpp": "The first half is never shorter than the second one. So the loop only has to watch b.", "java": "The first half is never shorter than the second one. So the loop only has to watch b.", "python": "The first half is never shorter than the second one. So the loop only has to watch b."},
    blocks={
        "start": text("Part 1: the middle", "slow and fast begin together. The loop runs while fast can take two steps."),
        "middle": text("One step, two steps", "When fast is at the end, slow is at the end of the first half."),
        "cut": text("Part 2: cut", "The second half begins behind slow. slow's arrow is removed.", None, "Without the cut, the list would end in a circle."),
        "turn": text("Turn the second half", "Exactly as in Reverse Linked List."),
        "zip": text("Part 3: the zipper", "a is the front of the first half, b the front of the turned second half."),
        "weave": text("One from each side", "a points to b, and b to the next one of a. Both next nodes are saved before.", None, "Without saving them, both rests would be lost."),
        "done": text("The new order", "The first node has not changed."),
        "io": text("Read the input", "Builds the list, and prints it in the new order."),
    },
    frames={"start": opening("slow")(zip_start), "middle": zip_middle, "cut": zip_cut, "turn": zip_turn, "zip": zip_zip, "weave": zip_weave,
            "done": lambda e: (f"The new order: {word(ids(e.result))}.", show(e, {i: "good" for i in ids(e.result)}, names=()))},
    cases=[
        case("Example", "Five nodes. The middle one ends up last.", [1, 2, 3, 4, 5]),
        case("Even number", "Two halves of the same length.", [1, 2, 3, 4]),
        case("Two nodes", "Nothing changes.", [8, 9]),
        case("One node", "There is no second half.", [6]),
    ])
