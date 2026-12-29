"""Linked lists whose arrows are turned around."""
from board import ask, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening
from list_draw import after, ids, place, plant, row_of, show, sketch, word

# ═════════════════════════════════════════════════════════════════════════════
# Reverse Linked List
# ═════════════════════════════════════════════════════════════════════════════

def turned():
    """Colours of the part whose arrows already point backwards."""
    return {i: "good" for i in memory["done"]}


def rev_start(e):
    order = ids(e.b.head)
    plant(e.b, max(4, len(order)), names=("prev", "cur", "after"))
    place(order)
    memory.update(done=[], order=order)
    return (f"cur stands at the first node, {e.a.cur.val}. prev is the node before it: there is none yet, so prev is nothing. Every arrow will be turned around, one after the other.", show(e, {e.a.cur.id: "now"}))


def rev_save(e):
    v = e.a
    nxt = v.after
    return ((f"Before we touch the arrow of {v.cur.val}: remember where it points. after = {nxt.val}. Otherwise the rest of the list would be lost." if nxt
             else f"{v.cur.val} is the last node, so there is nothing after it."), show(e, {**turned(), v.cur.id: "now", **({nxt.id: "a"} if nxt else {})}))


def rev_turn(e):
    v = e.a
    cur = v.cur
    memory["done"].append(cur.id)
    if v.prev is None:
        return (f"Turn the arrow of {cur.val} around: it points to prev, and that is nothing. So {cur.val} will be the last node of the new list.", show(e, {**turned(), cur.id: "now", **({v.after.id: "a"} if v.after else {})}),
                ask(f"{cur.val} was the first node. Where does its arrow point in the reversed list?", "to nothing", (f"to {v.after.val}" if v.after else "to itself", "That is the old direction." if v.after else "Then the list would never end.")))
    return (f"Turn the arrow of {cur.val} around: it points back to prev, {v.prev.val}, now. {plural(len(memory['done']), 'node')} already in the new order: {word(memory['done'][::-1])}.", show(e, {**turned(), cur.id: "now", **({v.after.id: "a"} if v.after else {})}, {(cur.id, v.prev.id): "now"}),
            ask(f"prev is {v.prev.val}, cur is {cur.val}. Where will the arrow of {cur.val} point?", f"to {v.prev.val}", *([(f"to {v.after.val}", "That is the old direction.")] if v.after else []), ("to nothing", "Then the part that is already turned would be lost.")))


def rev_step(e):
    v = e.a
    if v.cur is None:
        return f"Both move on by one: prev is {v.prev.val}, and cur is nothing. There is no arrow left to turn.", show(e, turned())
    how = f" There is no arrow from {v.prev.val} to {v.cur.val} any more, but cur knows the way, because we saved it." if len(memory["done"]) == 1 else ""
    return f"Both move on by one: prev is {v.prev.val}, cur is {v.cur.val}.{how}", show(e, {**turned(), v.cur.id: "now"}, names=("prev", "cur"))


def rev_done(e):
    order = ids(e.result)
    place(order)
    return f"prev is the new first node. Read from there: {word(order)}. No node was moved or copied, only the arrows were turned.", show(e, {i: "good" for i in order}, names=("prev",))


explain(
    "Reverse Linked List", "board", "reverse",
    plain="A chain of nodes, each one pointing to the next. Turn the chain around, so that the last node becomes the first.",
    slow="Copying all values into an array and writing them back in reverse order works, but takes memory for 100,000 values. The task wants the arrows changed.",
    idea="Walk along the list and turn each arrow around. For that you need to know two things: the node before, because the arrow has to point there, and the node after, because otherwise you would lose the rest.",
    recipe=dict(keep="prev, the node before, and cur, the node whose arrow is turned now.", start="prev is nothing, cur is the first node.", step="Save the next node, turn the arrow, move both on by one.",
                why="Before every step, everything up to prev is reversed, and everything from cur on is untouched.", answer="prev, when cur has run off the end."),
    time="O(n)", space="O(1)", legend={"now": "this node", "a": "saved for later", "good": "already turned", "bad": "lost"},
    why=intro("Three hands on a chain.",
              ("A linked list is a chain: each node only knows the next one. There is no way back, and no numbering like in an array.", sketch("ABCD", row_of(4))),
              ("To reverse it, B has to point to A, C to B, and D to C. So: turn the arrow of B around. But watch what happens to C and D!", sketch("ABCD", {(1, 0): "now", (2, 3): None}, {1: "now", 2: "bad", 3: "bad"}),
               ask("The arrow of B points to A now. How do we get to C?", "not at all", ("from B", "B had only one arrow, and it points to A now."), ("from A", "A never pointed to C."))),
              ("Nobody knows where C is any more: the rest is lost. So before turning an arrow, somebody has to hold on to the next node.", sketch("ABCD", {(1, 0): "now", (2, 3): None}, {1: "now", 2: "a", 3: ""}, {2: "after"})),
              ("That makes three names: prev holds the finished part, cur is the node in work, after holds the rest. With these three, you can walk through the whole chain.", sketch("ABCD", {(1, 0): "now", (2, 3): None}, {0: "good", 1: "now", 2: "a"}, {0: "prev", 1: "cur", 2: "after"})),
              label="The key insight"),
    notes={"cpp": "Node* is an address. cur->next = prev changes the arrow inside the node itself.", "java": "Variables hold references. cur.next = prev changes the arrow inside the node itself.",
           "python": "cur.next, prev, cur = prev, cur, cur.next does all of it in one line, but the order matters."},
    blocks={
        "start": text("Before the first node", "Nothing is reversed yet, so prev is nothing."),
        "save": text("Hold on to the rest", "Remembers the next node before its arrow is changed.", None, "Without this line, everything behind cur would be lost."),
        "turn": text("Turn the arrow", "The node now points to the one before it."),
        "step": text("Move on", "The finished part has grown by one node. First prev, then cur.", None, "In the other order, prev would become the node after, and the finished part would be lost."),
        "done": text("The new first node", "cur is nothing, so prev stands at the old last node."),
        "io": text("Read the input", "Builds the list from the input, and prints it."),
    },
    frames={"start": opening("prev")(rev_start), "save": rev_save, "turn": rev_turn, "step": rev_step, "done": rev_done},
    cases=[
        case("Example", "Four arrows to turn.", [1, 2, 3, 4]),
        case("Two nodes", "The shortest list with something to turn.", [8, 3]),
        case("One node", "It stays as it is.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Reverse a Sublist, and Reverse Nodes in K-Group
# ═════════════════════════════════════════════════════════════════════════════

def with_dummy(e, slots, names_):
    """The dummy node H stands before the list."""
    order = ids(e.b.head)
    d = e.a.dummy.id
    plant(e.a, slots, names=names_, bows=True, labels={d: "H"})
    memory.update(d=d)
    place([d, *order])
    return order


def settle():
    """Puts all nodes in the order of the list."""
    order = after(memory["d"])
    place(order)
    return order


def pull(e, inside):
    """The step both problems share: take the node behind tail and put it to the front."""
    v = e.a
    d = memory["d"]
    label = lambda n: "H" if n.id == d else n.val
    b, t, m = v.before, v.tail, v.moved
    old_first = e.b.before.next
    rest = t.next
    marks = {**{i: "good" for i in inside}, m.id: "now", b.id: "a", t.id: "c"}
    links = {(b.id, m.id): "now", (m.id, old_first.id): "now", **({(t.id, rest.id): "now"} if rest else {})}
    first = (f"Take {m.val} out and put it to the front. Three arrows change: {t.val} points to {rest.val if rest else 'nothing'}, {m.val} points to {old_first.val}, and {label(b)} points to {m.val}.",
             show(e, marks, links), ask(f"{m.val} is taken out from behind {t.val}. Where does the arrow of {t.val} point afterwards?", f"to {rest.val}" if rest else "to nothing",
                                        (f"to {m.val}", f"{m.val} has just been taken out from there."), (f"to {label(b)}", f"{t.val} is the end of the turned part. It points to what comes after it.")))
    order = settle()
    return [first, (f"Pull the chain straight: {word([i for i in order if i != d])}. {m.val} is at the front now, right behind {label(b)}, and {t.val} has moved back by one place.", show(e, marks))]


def front_part(e):
    """The nodes that are already in their new order: everything between before and tail."""
    order = ids(e.a.before)
    return order[1:order.index(e.a.tail.id)]


def sub_start(e):
    n = len(with_dummy(e, max(6, len(ids(e.b.head)) + 1), ("before", "tail", "moved")))
    v = e.a
    memory["part"] = after(e.b.head.id)[v.left - 1:v.right]
    return (f"Put a helper node H in front of the list. So even the first node has somebody before it. " + (f"Of {plural(n, 'node')}, number {v.left} to number {v.right} have to be turned around." if v.left < v.right else f"The piece is only number {v.left}, a single node."), show(e, {i: "b" for i in memory["part"]}))


def sub_walk(e):
    v = e.a
    if not hasattr(v, "tail"):
        return MERGE
    if hasattr(e.b, "tail"):
        return MERGE
    label = "H" if v.before.id == memory["d"] else v.before.val
    return (f"before goes to the last node that stays: {label}. The first node of the part, {v.tail.val}, gets the name tail, because it will be the LAST one of the turned part.", show(e, {**{i: "b" for i in memory["part"]}, v.before.id: "a", v.tail.id: "c"}))


explain(
    "Reverse a Sublist", "board", "reverse_between",
    plain="Turn around only a piece of the list, from position left to position right. Everything before and after stays.",
    slow="Cutting the piece out, reversing it and sewing it back in works too, but needs two passes and four loose ends to keep in mind.",
    idea="Stand right before the piece. Then again and again, take the node BEHIND the first one of the piece and put it to the front. After right - left moves, the piece is reversed, and the list was whole all the time.",
    recipe=dict(keep="before, the last node in front of the piece, and tail, the node that was first in the piece.", start="A helper node H in front of the list, and before = H. Walk left - 1 steps.", step="Take the node behind tail out and put it right behind before.",
                why="Each move puts the next node in front of all earlier ones. That is exactly the reversed order.", answer="The node behind H."),
    time="O(n)", space="O(1)", legend={"now": "moved to the front", "a": "before", "b": "to be turned", "c": "tail", "good": "in the turned part"},
    why=intro("Like taking cards from the back to the front.",
              ("Turn B C D around, between A and E. A and E must stay where they are.", sketch("ABCDE", row_of(5), {1: "b", 2: "b", 3: "b"}, bows=True)),
              ("Take C, the node behind B, and put it in front of B: A C B D E. B has moved back by itself.", sketch("ABCDE", {(0, 2): "now", (2, 1): "now", (1, 3): "now", (3, 4): None}, {0: "a", 1: "c", 2: "now", 3: "b"}, spots=[(0, 0), (2, 0), (1, 0), (3, 0), (4, 0)], bows=True)),
              ("Again the node behind B: that is D now. Put it to the front: A D C B E. Done! Two moves for three nodes, and the ends were never loose.",
               sketch("ABCDE", {(0, 3): "now", (3, 2): "now", (2, 1): None, (1, 4): "now"}, {0: "a", 1: "c", 2: "good", 3: "now"}, spots=[(0, 0), (3, 0), (2, 0), (1, 0), (4, 0)], bows=True),
               ask("How many moves does it take to turn 5 nodes around?", 4, (5, "The first one never moves. It ends up at the back by itself."), (2, "Every node except the first one has to move once."))),
              label="The key insight"),
    notes={"cpp": "The helper node lives on the stack, so nothing has to be deleted.", "java": "Without the helper node, left = 1 would need its own code, because the first node changes.",
           "python": "Without the helper node, left = 1 would need its own code, because the first node changes."},
    blocks={
        "start": text("A helper in front", "H points to the first node. So \"the node before the piece\" always exists.", None, "Without it, a piece that begins at the first node would be a special case."),
        "walk": text("Go to the piece", "before stops at the last node that stays. tail is the first node of the piece."),
        "move": text("From behind to the front", "Three arrows: tail skips the node, the node points to the piece, before points to the node.", "The order matters: moved.next is read before it is overwritten.",
                     "Setting before.next first would lose the old front of the piece."),
        "done": text("The list", "The node behind H is the first one."),
        "io": text("Read the input", "Reads the list and the two positions, and prints the result."),
    },
    frames={"start": opening("before")(sub_start), "walk": sub_walk,
            "move": lambda e: pull(e, front_part(e)),
            "done": lambda e: (f"The piece is turned around. The list from H's arrow on: {word(ids(e.result))}.", show(e, {i: "good" for i in memory["part"]}, names=("before", "tail")))},
    cases=[
        case("Example", "Three nodes in the middle.", [1, 2, 3, 4, 5], 2, 4),
        case("From the first node", "Here the helper node H shows its worth.", [1, 2, 3], 1, 3),
        case("A single node", "Nothing has to move.", [5, 6], 2, 2),
    ])


# ── Reverse Nodes in K-Group ─────────────────────────────────────────────────

def group_start(e):
    n = len(with_dummy(e, max(6, len(ids(e.b.head)) + 1), ("before", "tail", "moved", "last")))
    memory["done"] = []
    return f"A helper node H stands in front of the list, and before = H. {plural(n, 'node')}, in groups of {e.a.k}.", show(e, names=("before",))


def group_count(e):
    v = e.a
    if e.returned:
        rest = after(v.before.id)[1:]
        finished = {i: "good" for i in memory["done"]}
        order = [i for i in after(memory["d"]) if i != memory["d"]]
        said = f"Count {plural(v.k, 'node')} from here: only {len(rest)} left ({word(rest, ' and ' if len(rest) == 2 else ', ')}). {'It stays as it is' if len(rest) == 1 else 'They stay as they are'}." if rest else "Nothing is left."
        return f"{said} The list: {word(order)}.", show(e, {**finished, **{i: "b" for i in rest}}, names=("before",))
    part = after(v.before.id)[1:]
    if e.alone or len(part) < v.k or v.last.id != part[v.k - 1]:
        return MERGE
    group = part[:v.k]
    memory["group"] = group
    return (f"Count {plural(v.k, 'node')} from here: {word(group, ', ')}. There are enough. last = {v.last.val} is the end of this group, and will be its beginning.", show(e, {**{i: "good" for i in memory["done"]}, **{i: "b" for i in group}}, names=("before", "last")))


def group_move(e):
    v = e.a
    order = ids(v.before)
    return pull(e, memory["done"] + order[1:order.index(v.tail.id)])


def group_next(e):
    v = e.a
    memory["done"] = memory["done"] + after(e.b.before.id)[1:v.k + 1]
    return f"This group is done: {word(after(e.b.before.id)[1:v.k + 1])}. before goes to its last node, {v.before.val}, and the next group begins behind it.", show(e, {**{i: "good" for i in memory["done"]}, v.before.id: "a"}, names=("before",))


explain(
    "Reverse Nodes in K-Group", "board", "reverse_groups",
    plain="Cut the list into groups of k nodes and turn each group around. If fewer than k nodes remain at the end, they stay as they are.",
    slow="Copying the values into an array makes it easy, but takes memory for all of them. Here only O(1) is allowed.",
    idea="Look before you leap: first count whether k nodes are left. If yes, turn exactly these around, in the same way as in Reverse a Sublist: take the node behind the first one to the front, again and again. Then the next group.",
    recipe=dict(keep="before, the last node in front of the group, and last, the end of the group.", start="A helper node H in front of the list, and before = H.", step="Count k nodes. Pull the nodes to the front until last is at the front. Then before moves to the end of the group.",
                why="Everything up to before is finished, everything behind the group is untouched. So the groups never get in each other's way.", answer="The node behind H, as soon as fewer than k nodes are left."),
    time="O(n)", space="O(1)", legend={"now": "moved to the front", "a": "before", "b": "this group, or the rest", "c": "tail", "good": "in the new order", "bad": "not the right target"},
    why=intro("One group after the other.",
              ("Five nodes, groups of 2: A B, then C D, and E is alone.", sketch("ABCDE", row_of(5), {0: "a", 1: "a", 2: "b", 3: "b"}, bows=True)),
              ("The first group is turned: B A. But careful: A has to point to the first node of the NEXT group, and that one will be D after its turn, not C!", sketch("ABCDE", {(1, 0): "now", (0, 2): "bad", (2, 3): None, (3, 4): None}, {0: "c", 1: "now", 2: "b", 3: "b"}, spots=[(1, 0), (0, 0), (2, 0), (3, 0), (4, 0)], bows=True)),
              ("No need to worry about that. Remember A as before. Turning the next group sets the arrow of before by itself: A points to D. E is alone and stays.",
               sketch("ABCDE", {(1, 0): None, (0, 3): "now", (3, 2): "now", (2, 4): "now"}, {0: "a", 1: "good", 2: "c", 3: "now"}, {0: "before"}, spots=[(1, 0), (0, 0), (3, 0), (2, 0), (4, 0)], bows=True),
               ask("7 nodes, groups of 3. How many nodes are not turned?", 1, (0, "3 + 3 = 6, and one is left over."), (4, "Two full groups fit: 6 nodes."))),
              label="The key insight"),
    notes={"cpp": "while (true) ends with the return inside the counting loop.", "java": "while (true) ends with the return inside the counting loop.", "python": "\"is not\" compares the nodes themselves, not their values. Equal values may occur."},
    blocks={
        "start": text("A helper in front", "H points to the first node, so the first group is no special case."),
        "count": text("Are k nodes left?", "Goes k nodes ahead. If the list ends before that, the rest stays, and we are done.", None, "Turning first and counting later would mean turning the rest back again."),
        "first": text("The first becomes the last", "The first node of the group will be its last one. It gets the name tail."),
        "move": text("From behind to the front", "Takes the node behind tail and puts it to the front of the group."),
        "next": text("On to the next group", "tail is the end of the finished group. So it is the node before the next one."),
        "io": text("Read the input", "Reads the list and k, and prints the result."),
    },
    frames={"start": opening("before")(group_start), "count": group_count, "first": lambda e: MERGE, "move": group_move, "next": group_next},
    cases=[
        case("Example", "Two groups, one node is left over.", [1, 2, 3, 4, 5], 2),
        case("Groups of three", "Two nodes are left over.", [1, 2, 3, 4, 5], 3),
        case("The whole list", "One group, nothing is left over.", [4, 7, 9], 3),
        case("k = 1", "Every group is a single node.", [6, 2], 1),
    ])
