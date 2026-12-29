"""Linked lists where two pointers run at different speeds, or with a gap between them."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, opening
from list_draw import after, ids, place, plant, row_of, show, sketch, word

RACE = {"now": "slow and fast together", "a": "slow", "c": "fast", "good": "the answer", "out": "done"}


def racers(v, slow="slow", fast="fast"):
    s, f = getattr(v, slow), getattr(v, fast)
    tones = {}
    if f is not None:
        tones[f.id] = "c"
    if s is not None:
        tones[s.id] = "now" if f is not None and s.id == f.id else "a"
    return tones


# ═════════════════════════════════════════════════════════════════════════════
# Middle of the Linked List
# ═════════════════════════════════════════════════════════════════════════════

def mid_start(e):
    order = ids(e.b.head)
    plant(e.b, max(5, len(order)), names=("slow", "fast"), lines=2)
    place(order)
    memory.update(round=0, order=order)
    return "Both start at the first node. slow will take one step at a time, fast two.", show(e, racers(e.a))


def mid_run(e):
    v = e.a
    memory["round"] += 1
    r = memory["round"]
    n = len(memory["order"])
    where = f"fast has gone {plural(2 * r, 'step')}"
    if v.fast is None:
        end = f"{where} and has run off the end. The list has {n} nodes, an even number."
    elif v.fast.next is None:
        end = f"{where} and stands at the last node. The list has {n} nodes, an odd number."
    else:
        end = f"{where}, and there is still list ahead."
    return (f"slow goes one step, to {v.slow.val}. {end}", show(e, racers(v)),
            ask(f"slow stands at {e.b.slow.val}, fast at {e.b.fast.val}. Where is fast after this round?", f"at {v.fast.val}" if v.fast else "off the end", (f"at {e.b.fast.next.val}", "fast takes two steps, not one."), ("at the last node", "It goes one step further, to nothing.") if v.fast is None else (f"at {v.slow.val}", "That is where slow is.")))


explain(
    "Middle of the Linked List", "board", "middle",
    plain="Find the middle node of a list, without knowing how long it is, in a single walk.",
    slow="Counting all nodes first and then walking half the way again: that takes two walks.",
    idea="Send two walkers at the same time, one twice as fast as the other. When the fast one reaches the end, the slow one has gone exactly half the way: it stands in the middle.",
    recipe=dict(keep="slow and fast.", start="Both at the first node.", step="slow takes one step, fast takes two.", why="fast has always gone twice as far as slow. So when fast has done the whole list, slow has done half of it.",
                answer="slow, when fast cannot take two more steps."),
    time="O(n)", space="O(1)", legend=RACE,
    why=intro("Two walkers, one twice as fast.",
              ("How long is this list? Nobody knows before walking to its end. And from there, no way leads back to the middle.", sketch("ABCDE", row_of(5))),
              ("Two walkers start together. After one round: slow has gone 1 step, fast 2.", sketch("ABCDE", row_of(5), {1: "a", 2: "c"}, {1: "slow", 2: "fast"})),
              ("After two rounds: 2 steps and 4 steps. fast is at the end, and slow is in the middle. It cannot be anywhere else, because 2 is half of 4.", sketch("ABCDE", row_of(5), {2: "a", 4: "c"}, {2: "slow", 4: "fast"}),
               ask("fast has gone 100 steps and is at the end. Where is slow?", "at step 50", ("at step 99", "slow goes half as fast, not one step behind."), ("at step 51", "Half of 100 is 50."))),
              label="The key insight"),
    notes={"cpp": "fast && fast->next: the first test protects the second one.", "java": "fast != null && fast.next != null: the first test protects the second one.", "python": "fast and fast.next: the first test protects the second one."},
    blocks={
        "start": text("Both at the start", "The loop runs as long as fast can take two steps.", None, "Testing only fast would fail in odd lists: fast.next.next would ask nothing for its next node."),
        "run": text("One step, two steps", "slow moves on by one node, fast by two."),
        "done": text("The middle", "fast is at the end, so slow is in the middle. For an even number of nodes it is the second one of the two."),
        "io": text("Read the input", "Builds the list, and prints it from the middle on."),
    },
    frames={"start": opening("slow")(mid_start), "run": mid_run,
            "done": lambda e: (f"fast cannot take two more steps. slow is in the middle, at {e.result.val}. The answer is the list from there: {word(ids(e.result))}.", show(e, {i: "good" for i in ids(e.result)}, names=("slow",)))},
    cases=[
        case("Example", "Five nodes: there is exactly one middle.", [1, 2, 3, 4, 5]),
        case("Even number", "Two middle nodes. The second one counts.", [1, 2, 3, 4, 5, 6]),
        case("One node", "It is the middle itself.", [9]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Linked List Cycle Start
# ═════════════════════════════════════════════════════════════════════════════

def loop_spots(lead, size, slots):
    """Places for a list with `lead` nodes in a line and `size` nodes in a circle: two rows, there and back."""
    top = (size + 1) // 2 if size > 2 else size
    spots = [(k, 0) for k in range(lead + top)]
    return spots + [(lead + top - 1 - k, 1) for k in range(size - top)]


def plant_loop(e, head, names_, **more):
    order = ids(head)
    last = head
    while last.next is not None and len(order) > 1 and last.id != order[-1]:
        last = last.next
    first = last.next.id if last.next is not None else None
    lead = order.index(first) if first is not None else len(order)
    size = len(order) - lead
    spots = loop_spots(lead, size, 0) if size else [(k, 0) for k in range(len(order))]
    plant(e.b, max(5, max(x for x, _ in spots) + 1), 2 if size > 2 else 1, names=names_, lines=2, bows=size == 1 or size == 2)
    memory["spots"] = {i: s for i, s in zip(order, spots)}
    memory.update(lead=lead, size=size, order=order, round=0, walk=0, first=first, **more)


def ring_start(e):
    plant_loop(e, e.b.head, ("slow", "fast"))
    return "slow and fast start at the first node. Is there an end? We only see it if fast gets there. slow takes one step, fast two.", show(e, racers(e.a))


def ring_run(e):
    v = e.a
    memory["round"] += 1
    r = memory["round"]
    m = memory
    place_of = lambda n: m["order"].index(n.id)
    said = f"Round {r}: slow goes to {v.slow.val}" + (f", fast goes two steps, to {v.fast.val}." if v.fast else ", and fast runs off the end.")
    if v.fast and v.slow.id != v.fast.id and m["size"] and place_of(v.slow) >= m["lead"] and place_of(v.fast) >= m["lead"]:
        gap = (place_of(v.slow) - place_of(v.fast)) % m["size"]
        said += f" Both are in the circle. fast is {plural(gap, 'step')} behind slow and catches up one step in every round."
    return said, show(e, racers(v)), ask(f"slow is at {e.b.slow.val}, fast at {e.b.fast.val}. Where is fast after this round?", v.fast.val if v.fast else "off the end", (e.b.fast.next.val, "fast takes two steps."), (e.b.fast.val, "fast moves in every round.")) if r > 1 else None


def ring_meet(e):
    v = e.a
    if not hasattr(v, "finder"):
        return MERGE
    if hasattr(e.b, "finder"):
        return MERGE
    r = memory["round"]
    return (f"They meet at {v.slow.val}! So there is a circle. slow has gone {plural(r, 'step')}, fast {2 * r}. The {r} steps more were spent going round: {r} is a multiple of the circle's length. A third walker, finder, starts at the first node.",
            show(e, {v.slow.id: "now", v.finder.id: "b"}, names=("slow", "finder")),
            ask(f"slow has gone {plural(r, 'step')}. How many has fast gone?", 2 * r, (r + 1, "fast goes twice as fast, not one step more."), (r, "Then they would have moved together.")))


def ring_walk(e):
    v = e.a
    memory["walk"] += 1
    same = v.finder.id == v.slow.id
    return f"Both take one step: finder to {v.finder.val}, slow to {v.slow.val}." + (" They meet!" if same else ""), show(e, {v.slow.id: "a", v.finder.id: "b", **({v.slow.id: "now"} if same else {})}, names=("slow", "finder"))


def ring_found(e):
    m = memory
    k, r = m["walk"], m["round"]
    if k == 0:
        said = f"finder and slow are at the same node already. The circle begins at the first node, {e.result.val}."
    else:
        said = f"finder has gone {plural(k, 'step')} from the first node. slow has gone {r} + {k}, and {r} is only full circles. So both have gone the same way from the start, and the first node they share is the beginning of the circle: {e.result.val}."
    return said, show(e, {e.result.id: "good"}, names=("finder",))


CIRCLE = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (3, 1), (2, 1)]
CIRCLE_LINKS = {**{(k, k + 1): None for k in range(7)}, (7, 2): None}


def track(tones=None, subs=None, links=None, **more):
    return sketch("ABCDEFGH", {**CIRCLE_LINKS, **(links or {})}, tones, subs, CIRCLE, 5, 2, **more)


explain(
    "Linked List Cycle Start", "board", "cycle_start",
    plain="The last node of a list may point back to an earlier one. Then the list never ends. Find the node where the circle begins, without writing down which nodes you have seen.",
    slow="Remembering every visited node in a set works, but takes memory for all of them. Here only O(1) is allowed.",
    idea="A slow and a fast walker: in a circle, the fast one catches the slow one from behind. And their meeting point hides the answer: from there, it is as far to the beginning of the circle as from the first node.",
    recipe=dict(keep="slow and fast, later slow and finder.", start="All at the first node.", step="First: one step and two steps, until they meet. Then finder starts at the first node, and both take one step at a time.",
                why="When they meet, slow has gone k steps and fast 2k. The difference, k, is full circles only. So k steps from any node of the circle lead back to that node, and finder and slow stay in step.", answer="Where finder and slow meet. If fast finds an end, there is no circle."),
    time="O(n)", space="O(1)", legend={**RACE, "now": "they meet", "b": "finder", "bad": "the way around"},
    why=intro("Why the two always meet, and what that tells.",
              ("A line, A B, leads into a circle: C D E F G H, and from H back to C. If you walk here, you never find an end.", track({2: "good"})),
              ("In the circle, fast runs behind slow. In every round it goes two steps, and slow one. So the gap shrinks by exactly 1 each time: 3, 2, 1, 0. It cannot jump over slow.", track({5: "a", 2: "c"}, {5: "slow", 2: "fast"}),
               ask("fast is 4 steps behind slow. After how many rounds do they meet?", 4, (2, "Each round, slow runs away by 1. The gap shrinks by 1, not by 2."), ("never", "The gap becomes 0 for certain, because it shrinks by exactly 1."))),
              ("They start at A and meet after 6 rounds, at G. slow has gone 6 steps, fast 12. The 6 steps more were nothing but going round: the circle has 6 nodes. So 6 steps lead from G back to G.", track({6: "now"}, {6: "meet"}, steps_of_slow=6, circle=6)),
              ("Now the trick. slow needed 6 steps from A to G. Let a new walker start at A and slow go on from G. After 6 steps, both are at G. And they walk in step, so they are together from the first node they share: C!",
               track({2: "good", 6: "a", 0: "b"}, {0: "finder", 6: "slow", 2: "start"}, {(0, 1): "b", (1, 2): "b", (6, 7): "a", (7, 2): "a"})),
              label="The key insight"),
    notes={"cpp": "slow == fast compares the addresses, not the values. Equal values may occur.", "java": "slow == fast compares the nodes, not the values. Equal values may occur.", "python": "\"is\" compares the nodes themselves, not the values. Equal values may occur."},
    blocks={
        "start": text("Both at the start", "The loop ends when fast finds an end."),
        "run": text("One step, two steps", "In a circle, the distance between them shrinks by one in every round."),
        "meet": text("Do they stand on the same node?", "Then there is a circle, and the second part begins."),
        "walk": text("Both one step at a time", "finder comes from the first node, slow from the meeting point."),
        "found": text("The beginning of the circle", "The first node that both of them reach."),
        "none": text("There is an end", "fast has found the end, so nothing points back."),
        "io": text("Read the input", "Builds the list, lets the last node point back to position pos, and prints the answer."),
    },
    frames={"start": opening("slow")(ring_start), "run": ring_run, "meet": ring_meet, "walk": ring_walk, "found": ring_found,
            "none": lambda e: ("fast has found the end. So no node points back, there is no circle: NONE.", show(e, {i: "out" for i in memory["order"]}, answer="NONE"))},
    cases=[
        case("Example", "One node, then a circle of three.", [3, 2, 0, -4], 1),
        case("A longer way", "Two nodes lead into a circle of six.", [1, 2, 3, 4, 5, 6, 7, 8], 2),
        case("Everything is a circle", "The last node points to the first.", [5, 6, 7], 0),
        case("No circle", "fast finds the end.", [1, 2, 3], -1),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Find the Duplicate Number
# ═════════════════════════════════════════════════════════════════════════════

def web(nums, tones=None, subs=None, links=None, boxes=None, **values):
    """The places 0, 1, 2 ... as nodes, each with an arrow to the place that its number names."""
    n = len(nums)
    path = [0]
    while nums[path[-1]] not in path:
        path.append(nums[path[-1]])
    lead = path.index(nums[path[-1]])
    spots = dict(zip(path, loop_spots(lead, len(path) - lead, 0)))
    rows = max(y for _, y in spots.values()) + 1
    rest = [i for i in range(n) if i not in spots]
    spots.update({i: (k + .3, rows) for k, i in enumerate(rest)})
    under = {i: "to itself" for i in range(n) if nums[i] == i}
    for i, t in (subs or {}).items():
        under[i] = t + ("\nto itself" if i in under else "")
    colours = {**{i: "out" for i in rest}, **(tones or {})}
    return sketch(range(n), {**{(i, x): "out" if i in rest else None for i, x in enumerate(nums) if i != x}, **(links or {})}, colours, under, [spots[i] for i in range(n)],
                  max(5, int(max(x for x, _ in spots.values()) + 1.9)), rows + bool(rest), 2, **{**values, "grids": [grid("nums", nums, "nums: the number at a place names the next place", cols=range(n), tones=boxes)]})


def dup_racers(slow, fast=None, finder=None):
    tones, subs = {}, {}
    for i, name, tone in ((fast, "fast", "c"), (finder, "finder", "b"), (slow, "slow", "a")):
        if i is not None:
            tones[i] = "now" if i in tones else tone
            subs[i] = name + ("\n" + subs[i] if i in subs else "")
    return tones, subs


def dup_start(e):
    memory.update(round=0, walk=0)
    return "Read each place as a node: from place i an arrow goes to place nums[i]. slow and fast start at place 0. No number is 0, so no arrow leads back there.", web(e.a.nums, *dup_racers(0, 0))


def dup_run(e):
    v = e.a
    memory["round"] += 1
    jump = v.nums[e.b.fast]
    return (f"Round {memory['round']}: slow goes from {e.b.slow} to nums[{e.b.slow}] = {v.slow}. fast jumps twice: {e.b.fast} → {jump} → {v.fast}.", web(v.nums, *dup_racers(v.slow, v.fast)),
            ask(f"fast is at place {e.b.fast}, and nums[{e.b.fast}] = {jump}. Where does it stand after two jumps?", f"place {v.fast}", (f"place {jump}", f"That is only one jump. The next one goes to nums[{jump}]."), (f"place {e.b.fast + 2}", "It does not go to the right. It follows the numbers.") if e.b.fast + 2 < len(v.nums) else (f"place {e.b.fast}", "It moves in every round.")))


def dup_meet(e):
    v = e.a
    if v.slow != v.fast:
        return MERGE
    return f"slow and fast are both at place {v.slow}. So they are in the circle. slow has gone {plural(memory['round'], 'step')}, and that is a multiple of the circle's length.", web(v.nums, *dup_racers(v.slow, v.fast))


def dup_again(e):
    v = e.a
    if hasattr(e.b, "finder"):
        return MERGE
    return "Now finder starts at place 0. finder and slow go one step at a time until they meet.", web(v.nums, *dup_racers(v.slow, None, 0))


def dup_walk(e):
    v = e.a
    memory["walk"] += 1
    return f"finder goes from {e.b.finder} to {v.finder}, slow from {e.b.slow} to {v.slow}." + (" They meet!" if v.finder == v.slow else ""), web(v.nums, *dup_racers(v.slow, None, v.finder))


def dup_found(e):
    v = e.b
    d = e.result
    here = [i for i, x in enumerate(v.nums) if x == d]
    return (f"The circle begins at place {d}. Why is {d} the answer? {len(here)} arrows lead there, from the places {' and '.join(map(str, here)) if len(here) == 2 else ', '.join(map(str, here))}. So {d} stands at {len(here)} places in the list.",
            web(v.nums, {d: "good"}, None, {(i, d): "good" for i in here if i != d}, {i: "good" for i in here}, answer=d))


FIVE = [1, 3, 4, 2, 2]

explain(
    "Find the Duplicate Number", "board", "duplicate",
    plain="n + 1 numbers, each from 1 to n. So at least one of them occurs twice. Which one? The list must not be changed, and no second list is allowed.",
    slow="Comparing each number with every other one: 5 billion comparisons for 100,000 numbers. Sorting or a set would be fast, but both are forbidden here.",
    idea="Read the list as a map: from place i, go to place nums[i]. A number that occurs twice means: two arrows lead to the same place. Whoever starts at 0 runs into a circle, and the circle begins exactly at that place. So this is Linked List Cycle Start in disguise.",
    recipe=dict(keep="slow and fast, later slow and finder.", start="All at place 0.", step="First: one jump and two jumps, until they meet. Then finder starts at 0, and both take one jump at a time.",
                why="Where the way enters the circle, two arrows arrive: one from outside, one from the circle. Two arrows to place x mean that x stands in the list twice.", answer="Where finder and slow meet."),
    time="O(n)", space="O(1)", legend={**RACE, "now": "they meet", "b": "finder", "out": "never visited", "good": "the duplicate"},
    why=intro("A list that is secretly a treasure hunt.",
              ("Every number names a place: at place 0 stands 1, so go to place 1. There stands 3, so go to place 3. Each number is the next clue.", web(FIVE, {0: "a", 1: "a", 3: "a"}, None, {(0, 1): "a", (1, 3): "a"}, {0: "a", 1: "a"})),
              ("Go on: 3 → 2 → 4 → 2 → 4 ... You are in a circle! It has to happen: there is always a next clue, but only 5 places.", web(FIVE, {2: "c", 4: "c"}, None, {(2, 4): "c", (4, 2): "c"}, {2: "c", 4: "c"})),
              ("Look at place 2, where the circle begins. Two arrows arrive there: from place 3 and from place 4. Two arrows to 2 mean that the number 2 stands at both places. That is the duplicate!",
               web(FIVE, {2: "good"}, None, {(3, 2): "good", (4, 2): "good"}, {3: "good", 4: "good"}), ask("Two arrows lead to place 7. What do you know?", "7 is in the list twice", ("place 7 holds a duplicate", "The number AT place 7 says where the next arrow goes. It is the 7 itself that occurs twice."))),
              ("So the question is: where does the circle begin? Slow and fast answer that without writing anything down, exactly as in a linked list.", web(FIVE, {0: "now", 2: "good"})),
              label="The key insight"),
    notes={"cpp": "Place 0 is a safe start: no number is 0, so it can never be part of the circle.", "java": "Place 0 is a safe start: no number is 0, so it can never be part of the circle.", "python": "Place 0 is a safe start: no number is 0, so it can never be part of the circle."},
    blocks={
        "start": text("Both at place 0", "Nothing leads to place 0. So it lies outside the circle."),
        "run": text("One jump, two jumps", "nums[slow] is the next place. nums[nums[fast]] is the one after the next."),
        "meet": text("Do they meet?", "They certainly will, because every way ends in a circle."),
        "again": text("The second part", "finder starts at place 0, slow stays where they met."),
        "walk": text("Both one jump at a time", "They meet at the first place both of them reach: the beginning of the circle."),
        "found": text("The duplicate", "Two arrows lead to this place, so its number occurs at least twice."),
        "io": text("Read the input", "Reads the numbers and prints the one that is repeated."),
    },
    frames={"start": opening("slow")(dup_start), "run": dup_run, "meet": dup_meet, "again": dup_again, "walk": dup_walk, "found": dup_found},
    cases=[
        case("Example", "2 occurs twice.", FIVE),
        case("A place apart", "Place 1 holds 1. It leads to itself and is never visited.", [3, 1, 3, 4, 2]),
        case("Only one number", "Every arrow leads to place 3.", [3, 3, 3, 3, 3]),
        case("The shortest list", "Two numbers, both 1.", [1, 1]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Remove Nth Node From End of List
# ═════════════════════════════════════════════════════════════════════════════

def gap_start(e):
    order = ids(e.b.head)
    h = e.a.dummy.id
    plant(e.a, max(5, len(order) + 1), names=("slow", "fast"), lines=2, bows=True, labels={h: "H"})
    memory.update(h=h, k=e.a.k)
    place([h, *order])
    return f"A helper node H stands in front of the list. slow and fast both begin there. We want to remove node number {e.a.k} from the end.", show(e, racers(e.a), names=("slow", "fast"))


def called(n):
    return "H" if n.id == memory["h"] else n.val


def gap_lead(e):
    v = e.a
    if e.alone or v.slow.id != memory["h"] or len(ids(v.slow)) - len(ids(v.fast)) != v.k or getattr(e.b, "fast").id == v.fast.id:
        return MERGE
    between = ids(v.slow)[1:v.k + 1]
    return f"fast goes ahead {plural(v.k, 'step')}, to {called(v.fast)}. slow waits. From now on the gap between them is always {v.k}.", show(e, {**{i: "b" for i in between}, **racers(v)}, gap=v.k)


def gap_run(e):
    v = e.a
    return (f"Both take one step: slow to {called(v.slow)}, fast to {called(v.fast)}. The gap is still {v.k}." + ("" if v.fast.next else " fast stands at the last node now."), show(e, racers(v), gap=v.k),
            ask(f"slow is at {called(e.b.slow)}, fast at {called(e.b.fast)}. Both take one step. How large is the gap?", v.k, (v.k + 1, "Both move by one, so the gap stays the same."), (v.k - 1, "Both move by one, so the gap stays the same.")))


def gap_remove(e):
    b, v = e.b, e.a
    out = b.slow.next
    to = v.slow.next
    first = (f"fast is at the end, so slow is right BEFORE the node to remove: {out.val} is number {v.k} from the end. The arrow of {called(v.slow)} now goes past it, to {to.val if to else 'nothing'}.",
             show(e, {**racers(v), out.id: "bad"}, {(v.slow.id, to.id): "now"} if to else {}),
             ask(f"fast is at the last node, and the gap is {v.k}. Which node is removed?", out.val, (called(v.slow), "slow stands one node before it, so that it can change the arrow."), (b.fast.val, "That is the last node.") if v.k > 1 else ("none", "k = 1 means the last node.")))
    order = after(memory["h"])
    place(order)
    return [first, (f"Nobody points to {out.val} any more, so it is no longer part of the list.", show(e, {i: "good" for i in order if i != memory["h"]}, gone=(out.id,), names=()))]


explain(
    "Remove Nth Node From End of List", "board", "remove_from_end",
    plain="Remove the k-th node counted from the end. The list only knows the way forward, and only one walk is allowed.",
    slow="Counting the nodes first and then walking again to the right place: two walks.",
    idea="Send one walker k steps ahead. Then both go on at the same speed, always k apart. When the first one reaches the last node, the second one stands right before the node that has to go.",
    recipe=dict(keep="slow and fast, always k steps apart.", start="Both at a helper node H in front of the list. fast goes k steps ahead.", step="Both take one step.",
                why="The distance never changes. So \"k before the end\" is measured without knowing the length.", answer="The node behind H, after slow's arrow has skipped one node."),
    time="O(n)", space="O(1)", legend={**RACE, "now": "both, or the new arrow", "b": "the gap", "bad": "removed", "good": "what is left"},
    why=intro("Carry a ruler along the list.",
              ("Remove number 2 from the end: D. But standing at D, you do not know that only one more node follows. And removing D is a job for C, because the arrow to D belongs to C.", sketch("ABCDE", row_of(5), {3: "bad", 2: "a"}, bows=True)),
              ("Take a ruler of length 2 and push it along the list. Its front end touches the last node, E. Then its back end lies exactly 2 before it: at C!", sketch("ABCDE", row_of(5), {2: "a", 3: "b", 4: "c"}, {2: "back", 4: "front"}, bows=True),
               ask("The ruler has length 3, and its front end is at E. Where is the back end?", "at B", ("at C", "That is only 2 before E."), ("at A", "That is 4 before E."))),
              ("C lets its arrow go past D, to E. That is all it takes to remove a node.", sketch("ABCDE", {(0, 1): None, (1, 2): None, (2, 4): "now", (3, 4): "out"}, {2: "a", 3: "bad", 4: "c"}, bows=True)),
              label="The key insight"),
    notes={"cpp": "The removed node is not deleted here. A long-running program would call delete for it.", "java": "Nobody refers to the removed node any more, so the garbage collector takes it.", "python": "Nobody refers to the removed node any more, so Python frees it by itself."},
    blocks={
        "start": text("A helper in front", "Both begin at H. So slow can also stop before the FIRST node, if that one has to go.", None, "Without H, removing the first node would need its own code."),
        "lead": text("A head start", "fast goes k steps ahead. The gap stays like this."),
        "run": text("Side by side", "Both take one step, until fast is at the last node."),
        "remove": text("Skip one node", "slow's arrow goes to the node after the next one."),
        "done": text("What is left", "The list begins behind H. It may be empty now."),
        "io": text("Read the input", "Reads the list and k, and prints what is left, or EMPTY."),
    },
    frames={"start": opening("slow")(gap_start), "lead": gap_lead, "run": gap_run, "remove": gap_remove,
            "done": lambda e: (f"The list from H's arrow on: {word(ids(e.result))}." if e.result else "H points to nothing. The list is empty: EMPTY.", show(e, {i: "good" for i in ids(e.result)}, gone=[i for i in memory["next"] if i not in after(memory["h"])], names=()))},
    cases=[
        case("Example", "Number 2 from the end.", [1, 2, 3, 4, 5], 2),
        case("The first node", "The gap is as long as the list.", [4, 7, 9], 3),
        case("The last node", "k = 1.", [6, 8], 1),
        case("The only node", "Nothing is left.", [1], 1),
    ])
