"""Dynamic programming with a budget: knapsacks and coins."""
from board import NO, ask, board, grid, why_tree
from dp_lines import filled, plural
from engine import MERGE, case, explain, text


def upto(table, i, c):
    """The table as the reader should see it: everything after box (i, c) is still empty."""
    return [[v if (r, k) <= (i, c) else None for k, v in enumerate(row)] for r, row in enumerate(table)]


def yes(value):
    return "T" if value else "F"


# ═════════════════════════════════════════════════════════════════════════════
# 0/1 Knapsack
# ═════════════════════════════════════════════════════════════════════════════

def bag(v, i, c, tones=None, **extra):
    heads = ["no items", *(f"{w}kg ${x}" for w, x in zip(v.weight, v.value))]
    return board(grid("best", upto(v.best, i, c), "best[i][c]: most value from the first i items with room for c kg",
                      cols=[f"{k}kg" for k in range(v.capacity + 1)], heads=heads, tones=tones), **extra)


def bag_leave(e):
    v = e.a
    if v.w <= v.c:
        return MERGE
    return (f"The {v.w} kg item does not fit into {v.c} kg. There is no choice: copy the value from the row above, {v.best[v.i][v.c]}.",
            bag(v, v.i, v.c, {(v.i, v.c): "now", (v.i - 1, v.c): "a"}, links=[(("best", v.i - 1, v.c), ("best", v.i, v.c), "a")],
                formula=f"best[{v.i}][{v.c}]@now = {v.best[v.i - 1][v.c]}@a (does not fit)"))


def bag_take(e):
    v = e.a
    if v.w > v.c:
        return None
    i, c, w, x = v.i, v.c, v.w, v.v
    without, rest = v.best[i - 1][c], v.best[i - 1][c - w]
    now = v.best[i][c]
    verdict = f"Taking it wins, {rest + x} to {without}." if rest + x > without else (
        f"Leaving it wins, {without} to {rest + x}." if without > rest + x else f"Both give {now}.")
    return (f"Room for {c} kg. Leave the item: {without}, from the row above. Take it: ${x}, plus the best use of the other {c - w} kg, "
            f"which is {rest}. {verdict}",
            bag(v, i, c, {(i, c): "now", (i - 1, c): "a", (i - 1, c - w): "b"}, now=("best", i, c),
                links=[(("best", i - 1, c), ("best", i, c), "a"), (("best", i - 1, c - w), ("best", i, c), "b")],
                formula=f"best[{i}][{c}]@now = max( {without}@a , {rest}@b + {x} ) = {now}@now"),
            ask(f"The item weighs {w} kg and is worth ${x}. With room for {c} kg, what is the best value?", now,
                (x, f"After packing {w} kg there is still room for {c - w} kg. Fill it with the best of the earlier items."),
                (without, "Taking the item gives more here."),
                (without + x, f"That packs the item on top of a bag that may already be full. First make room: look at {c - w} kg."),
                (rest + x, "Leaving the item gives more here."),
                (v.best[i][c - w] + x, "That uses the same item twice. Read the row above, where it is not packed yet."),
                why="Larger of the two: leave it, or make room and take it."))


def bag_done(e):
    v, n = e.b, len(e.b.weight)
    i, c = n, v.capacity
    path, taken = {(i, c): "good"}, []
    steps = [(f"The last box may use every item and all {c} kg: ${e.result}. Which items are in the bag? Walk up from here.",
              bag(v, n, c, dict(path), answer=e.result))]
    while i:
        w, x = v.weight[i - 1], v.value[i - 1]
        if v.best[i][c] == v.best[i - 1][c]:
            step = (i - 1, c)
            said = f"The value above is the same, {v.best[i][c]}. So the {w} kg item was left out. Go straight up."
        else:
            step = (i - 1, c - w)
            taken.append((w, x))
            said = f"The value above is smaller, so the {w} kg item was packed. Go up, and {w} kg to the left: that room is used."
        path[step] = "good"
        steps.append((said, bag(v, n, v.capacity, dict(path), links=[(("best", i, c), ("best", *step), "good")], answer=e.result)))
        i, c = step
    kilos, money = sum(w for w, _ in taken), " + ".join(f"${x}" for _, x in taken)
    steps.append((f"Packed: {money or 'nothing'}{f' = ${e.result}' if len(taken) > 1 else ''}, weighing {kilos} of {v.capacity} kg.",
                  bag(v, n, v.capacity, path, answer=e.result)))
    return steps


explain(
    "0/1 Knapsack", "board", "knapsack",
    plain="You have a bag that carries a limited weight, and items with a weight and a value. Each item exists once. What should you pack to "
          "carry the most value?",
    slow="Taking the item with the best value per kilo first can waste room and lose. Trying every combination of 200 items takes 2^200 tries.",
    idea="Take the items one at a time and ask about each: leave it, or take it? If you take it, less room remains for the earlier items, and "
         "the best use of that smaller room is already in the table.",
    recipe=dict(box="best[i][c] is the most value you can carry using only the first i items, in a bag with room for c kg.",
                choice="Leave item i, or take it and give up its weight in room.",
                start="Row 0 is all zeros: without items there is no value.",
                order="Row by row. Each row reads only the row above it.",
                answer="best[n][capacity]: all items allowed, the whole bag."),
    rule="best[i][c]@now = max( best[i-1][c]@a , best[i-1][c-weight]~+~value@b )",
    time="O(n · capacity)", space="O(n · capacity)",
    smaller="Each row reads only the row above, so one row is enough. Then fill it from right to left, or an item could be packed twice.",
    why=why_tree((3, 3), lambda q: [(q[0] - 1, q[1]), (q[0] - 1, q[1] - 1)] if q[0] else [], lambda q: f"{q[0]},{q[1]}",
                 lambda q: f"\"{plural(q[0], 'item')}, {q[1]} kg\"",
                 "Take 3 items of 1 kg each, and room for 3 kg. The circle 3,3 asks: what is the best with 3 items and 3 kg?",
                 big=((100, 100), "100 items")),
    notes={"cpp": "The largest total is 200 × 10^6 = 2 × 10^8, which fits in int.",
           "java": "The largest total is 200 × 10^6 = 2 × 10^8, which fits in int.",
           "python": "About 2 million boxes for the largest input, well under a second or two."},
    blocks={
        "start": text("The empty table", "One row per number of items, one column per amount of room. Everything starts at 0.",
                      "Row 0 is already right: no items, no value. The other rows are filled in below."),
        "item": text("One more item allowed", "Moves to the next row. Now item i may be used too.",
                     "Allowing the items one by one is what makes each of them usable at most once."),
        "room": text("Every amount of room", "Fills the row for every bag size from 0 to the capacity.",
                     "Later items will ask about smaller bags, so all sizes are needed, not only the full one."),
        "leave": text("Leave the item", "The best without item i is one row up, same room."),
        "take": text("Take it, if it fits", "Its value, plus the best the earlier items can do with the room that is left.",
                     "The smaller bag was solved in the row above, where item i was not yet allowed. So it is packed once at most.",
                     "Reading best[i][c-w] from the same row allows the item many times. That is a different problem."),
        "done": text("Read the last corner", "Returns the best with all items and the whole capacity."),
        "io": text("Read the input", "Reads the capacity and the items, and prints the largest value."),
    },
    frames={
        "start": lambda e: ("Each row allows one more item. Each column is a bag of one more kilo. With no items the value is 0 in every bag.",
                            bag(e.a, 0, e.a.capacity, {(0, c): "base" for c in range(e.a.capacity + 1)})),
        "item": lambda e: MERGE,
        "room": lambda e: MERGE,
        "leave": bag_leave,
        "take": bag_take,
        "done": bag_done,
    },
    cases=[
        case("Example", "The 3 kg item has the best value per kilo, yet it stays at home.", 5, [(1, 10), (3, 40), (4, 45)]),
        case("Too heavy", "One item never fits, so its row is a copy of the row above.", 4, [(2, 30), (6, 900), (2, 25)]),
        case("Only one fits", "Two items that cannot be packed together: the better one wins.", 3, [(2, 20), (3, 35)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Partition Equal Subset Sum
# ═════════════════════════════════════════════════════════════════════════════

def sums(v, i, s, tones=None, **extra):
    return board(grid("can", upto(v.can, i, s), "can[i][s]: can some of the first i numbers add up to s?",
                      cols=range(v.half + 1), heads=["none", *(f"+ {x}" for x in v.nums)], tones=tones), half=v.half, **extra)


def split_half(e):
    v = e.a
    row = grid("nums", v.nums, "nums", cols=range(len(v.nums)))
    if e.returned:
        return [(f"All numbers together make {v.total}. Both groups must have the same sum.", board(row, total=v.total)),
                (f"{v.total} is odd, so two equal whole halves do not exist. The answer is false, without any table.",
                 board(row, total=v.total, answer="false"))]
    return None


def split_start(e):
    v = e.a
    return (f"The numbers add up to {v.total}, so each group must reach {v.half}. If one group does, the rest is the other. With no numbers, only "
            "the sum 0 is possible.", sums(v, 0, v.half, {(0, 0): "base"}))


def split_leave(e):
    v = e.a
    if v.x <= v.s and not v.can[v.i][v.s] and v.can[v.i - 1][v.s - v.x]:
        return MERGE
    if v.x <= v.s and v.can[v.i - 1][v.s - v.x]:
        return MERGE
    i, s, x, up = v.i, v.s, v.x, v.can[v.i - 1][v.s]
    links = [(("can", i - 1, s), ("can", i, s), "a")]
    tones = {(i, s): "now", (i - 1, s): "a"}
    if x > s:
        said = f"{x} is larger than {s}, so it cannot be used here. Copy the row above: {yes(up)}."
    else:
        links.append((("can", i - 1, s - x), ("can", i, s), "b"))
        tones[(i - 1, s - x)] = "b"
        said = (f"Without {x}: {yes(up)} above. With {x}: the others would have to make {s - x}, and that is F. So {s} is "
                + ("possible only without it." if up else "not possible yet."))
    return (said, sums(v, i, s, tones, links=links, now=("can", i, s)))


def split_take(e):
    v = e.a
    if v.x > v.s or not v.can[v.i - 1][v.s - v.x]:
        return None
    i, s, x, up = v.i, v.s, v.x, v.can[v.i - 1][v.s]
    return (f"{s} = {x} + {s - x}, and {s - x} could already be made without {x}: T, one row up. So {s} is possible.",
            sums(v, i, s, {(i, s): "now", (i - 1, s): "a", (i - 1, s - x): "b"}, now=("can", i, s),
                 links=[(("can", i - 1, s), ("can", i, s), "a"), (("can", i - 1, s - x), ("can", i, s), "b")],
                 formula=f"can[{i}][{s}]@now = {yes(up)}@a or T@b = T@now"),
            ask(f"May {x} help to reach the sum {s}? The rest, {s - x}, is T one row up.", "T",
                ("F", f"Use {x} for one part and {s - x} for the rest: together they make {s}.")))


def split_done(e):
    v, n = e.b, len(e.b.nums)
    if not e.result:
        return (f"The last box is F: no choice of numbers adds up to exactly {v.half}. The answer is false.",
                sums(v, n, v.half, {(n, v.half): "bad"}, answer="false"))
    i, s, group, path, links = n, v.half, [], {(n, v.half): "good"}, []
    while i:
        before = (i, s)
        if not v.can[i - 1][s]:
            group.append(v.nums[i - 1])
            s -= v.nums[i - 1]
        i -= 1
        path[(i, s)] = "good"
        links.append((("can", *before), ("can", i, s), "good"))
    rest = list(v.nums)
    for x in group:
        rest.remove(x)
    return [(f"The last box is T: some numbers add up to {v.half}. The answer is true.", sums(v, n, v.half, {(n, v.half): "good"}, answer="true")),
            (f"Walk up to find them. Straight up means not used, a jump to the left means used. One group is {' + '.join(map(str, sorted(group)))}, "
             f"the other {' + '.join(map(str, sorted(rest)))}.", sums(v, n, v.half, path, links=links, answer="true"))]


NEXT_SUM = [2, 1, 3, 1]


def split_kids(q):
    i, s = q
    if i == 0 or s == 0:
        return []
    x = NEXT_SUM[(i - 1) % 4]
    return [(i - 1, s)] + ([(i - 1, s - x)] if s >= x else [])


explain(
    "Partition Equal Subset Sum", "board", "can_split",
    plain="Can you split the numbers into two groups that add up to the same total? Every number must go into one of the groups.",
    slow="Each number has two choices, so 200 numbers give 2^200 ways to split. No computer finishes that.",
    idea="If both groups are equal, each one is exactly half of everything. So forget about two groups: just ask whether some of the numbers add "
         "up to half. Then answer yes or no for every smaller sum on the way.",
    recipe=dict(box="can[i][s] says whether some of the first i numbers add up to exactly s.",
                choice="Leave number i out, or use it and let the others make s minus that number.",
                start="can[0][0] = T: choosing nothing gives the sum 0. Every other sum in row 0 is F.",
                order="Row by row. Each row reads only the row above it.",
                answer="can[n][half]."),
    rule="can[i][s]@now = can[i-1][s]@a or can[i-1][s-number]@b",
    time="O(n · total)", space="O(n · total)",
    smaller="One row is enough if it is filled from right to left. Better still, store the row as the bits of one big number: adding x is then a "
            "single shift.",
    why=why_tree((4, 4), split_kids, lambda q: f"{q[0]},{q[1]}", lambda q: f"\"can {plural(q[0], 'number')} make {q[1]}?\"",
                 "Take the numbers 2, 1, 3, 1. The circle 4,4 asks: can some of the 4 numbers make 4?",
                 big=((100, 100), "100 numbers and the sum 100")),
    notes={"cpp": "vector<char> instead of vector<bool>: it is faster here, and a yes or no fits just as well.",
           "java": "boolean arrays start as false, so only can[0][0] has to be set.",
           "python": "The one-line version: bits |= bits << x for every x, then look at bit number half."},
    blocks={
        "half": text("How much is half?", "Adds everything up. An odd total can never be split evenly.",
                     "This turns a question about two groups into a question about one sum.",
                     "Without the odd check, 1 2 5 would look for the sum 4, and no table can fix the lost remainder."),
        "start": text("Sums without any number", "Only 0 is possible: choose nothing."),
        "item": text("One more number allowed", "Moves to the next row."),
        "sum": text("Every sum up to half", "Fills the row from 0 to half."),
        "leave": text("Without this number", "If the sum was possible before, it still is."),
        "take": text("With this number", "If the rest of the sum was possible without it, adding it makes the full sum.",
                     "Reading the row above guarantees that the number is used at most once."),
        "done": text("Read the last corner", "Returns whether half can be reached with all numbers allowed."),
        "io": text("Read the input", "Reads the numbers and prints true or false."),
    },
    frames={
        "half": split_half,
        "start": split_start,
        "item": lambda e: MERGE,
        "sum": lambda e: MERGE,
        "leave": split_leave,
        "take": split_take,
        "done": split_done,
    },
    cases=[
        case("Example", "Watch the T's spread to the right as more numbers are allowed.", [1, 3, 4, 2, 2]),
        case("Even, but impossible", "The total is even, yet no group reaches half.", [2, 2, 6]),
        case("Odd total", "Decided before the table is even made.", [1, 2, 4]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Target Sum
# ═════════════════════════════════════════════════════════════════════════════

def signs(v, i, s, tones=None, **extra):
    return board(grid("ways", upto(v.ways, i, s), "ways[i][s]: ways to choose the plus numbers so that they add up to s",
                      cols=range(v.goal + 1), heads=["none", *(f"+ {x}" for x in v.nums)], tones=tones), **extra)


def signs_goal(e):
    v = e.a
    row = grid("nums", v.nums, "nums", cols=range(len(v.nums)))
    if e.returned:
        why = (f"The numbers only add up to {v.total}. {v.target} is out of reach." if abs(v.target) > v.total else
               f"total + target = {v.total + v.target} is odd, so the plus numbers would need a sum with a half in it.")
        return [(f"The total is {v.total} and the target is {v.target}.", board(row, total=v.total, target=v.target)),
                (why + " There are 0 ways.", board(row, total=v.total, target=v.target, answer=0))]

    def empty(**extra):
        return board(grid("ways", [[None] * (v.goal + 1) for _ in range(len(v.nums) + 1)],
                          "ways[i][s]: ways to choose the plus numbers so that they add up to s",
                          cols=range(v.goal + 1), heads=["none", *(f"+ {x}" for x in v.nums)]), total=v.total, target=v.target, **extra)

    return [(f"Call the sum of the numbers with a plus P, and with a minus M. Then P + M = {v.total} (all numbers) and P - M = {v.target} (the target).",
             empty()),
            (f"Add the two lines: M disappears, and 2 × P = {v.total + v.target}, so P = {v.goal}. New question: in how many ways can you choose numbers "
             f"that add up to {v.goal}?", empty(goal=v.goal, formula=f"P@now = ( {v.total} + {v.target} ) / 2 = {v.goal}@now"),
             ask(f"P + M = {v.total} and P - M = {v.target}. What is P, the sum of the plus numbers?", v.goal,
                 (v.target, "That would be right only if nothing had a minus."),
                 (v.total + v.target, "That is 2 × P. Divide it by 2.")))]


def signs_minus(e):
    v = e.a
    if v.x <= v.s:
        return MERGE
    i, s = v.i, v.s
    return (f"{v.x} is larger than {s}, so it cannot have a plus here. Only the ways without it remain: {v.ways[i - 1][s]}.",
            signs(v, i, s, {(i, s): "now", (i - 1, s): "a"}, links=[(("ways", i - 1, s), ("ways", i, s), "a")], now=("ways", i, s),
                  formula=f"ways[{i}][{s}]@now = {v.ways[i - 1][s]}@a"))


def signs_plus(e):
    v = e.a
    if v.x > v.s:
        return None
    i, s, x = v.i, v.s, v.x
    a, b, now = v.ways[i - 1][s], v.ways[i - 1][s - x], v.ways[i][s]
    if x == 0:
        said = f"0 changes no sum, so it may have either sign: both ways count. {a} + {b} = {now}, everything doubles."
    else:
        said = f"{x} with a minus: {plural(a, 'way')}, from the row above. {x} with a plus: the others make {s - x}, {plural(b, 'way')}. Together {now}."
    return (said, signs(v, i, s, {(i, s): "now", (i - 1, s): "a", (i - 1, s - x): "b"}, now=("ways", i, s),
                        links=[(("ways", i - 1, s), ("ways", i, s), "a"), *([(("ways", i - 1, s - x), ("ways", i, s), "b")] if x else [])],
                        formula=f"ways[{i}][{s}]@now = {a}@a + {b}@b = {now}@now"),
            ask(f"{x} gets a minus ({a} above) or a plus ({b} for the sum {s - x}). How many ways in total?", now,
                (max(a, b), "Both signs lead to different choices, and all of them count. Add, do not take the larger."),
                (a, f"That leaves out the choices where {x} has a plus."),
                (a + b + 1, "Just add the two boxes. The number itself is not an extra way.")))


def signs_done(e):
    v, n = e.b, len(e.b.nums)
    if not hasattr(v, "ways"):
        return None
    found = []

    def walk(k, total, made):
        if k == n:
            if total == v.target:
                found.append(made)
            return
        walk(k + 1, total + v.nums[k], made + f"+{v.nums[k]}")
        walk(k + 1, total - v.nums[k], made + f"-{v.nums[k]}")

    walk(0, 0, "")
    steps = [(f"The last box says {plural(e.result, 'way')} to give the plus numbers the sum {v.goal}. Each one is a choice of signs with the result "
              f"{v.target}.", signs(v, n, v.goal, {(n, v.goal): "good"}, answer=e.result))]
    if 0 < len(found) <= 6:
        steps.append(("Written out, every choice of signs that works.", signs(v, n, v.goal, {(n, v.goal): "good"}, answer=e.result, out=found)))
    return steps


explain(
    "Target Sum", "board", "count_signs",
    plain="Write a + or a - in front of every number. In how many ways does the result come out as exactly the target?",
    slow="Two signs per number: 30 numbers give a billion combinations. Too many to try one by one.",
    idea="Split the numbers into those with a plus and those with a minus. A little algebra shows that the plus numbers must add up to one fixed "
         "value, (total + target) / 2. So count the ways to choose numbers with that sum: a knapsack that counts.",
    recipe=dict(box="ways[i][s] is the number of ways to choose some of the first i numbers so that they add up to s.",
                choice="Number i gets a minus (not chosen) or a plus (chosen, and the others make s minus it).",
                start="ways[0][0] = 1: choosing nothing gives 0, and that is one way.",
                order="Row by row. Each row reads only the row above it.",
                answer="ways[n][(total + target) / 2]."),
    rule="ways[i][s]@now = ways[i-1][s]@a + ways[i-1][s-number]@b",
    time="O(n · total)", space="O(n · total)",
    smaller="One row is enough if it is filled from right to left, so that every number is still used once.",
    why=why_tree((0, 0), lambda q: [(q[0] + 1, q[1] + 1), (q[0] + 1, q[1] - 1)] if q[0] < 3 else [], lambda q: str(q[1]),
                 lambda q: f"\"sum {q[1]} after {q[0]} numbers\"",
                 "Take 1, 1, 1. Start with the sum 0 and give each number a plus or a minus. Circles show the running sum.",
                 repeated="The sum 1 is reached by +1+1-1, +1-1+1 and -1+1+1. From there on, all three have the same future. Why follow each one?",
                 big=None),
    notes={"cpp": "(total + target) may be negative and odd, so it is compared with != 0. In C++ -3 % 2 is -1, not 1.",
           "java": "(total + target) may be negative and odd, so it is compared with != 0. In Java -3 % 2 is -1, not 1.",
           "python": "In Python -3 % 2 is 1, but != 0 is right in every language."},
    blocks={
        "goal": text("Turn signs into a sum", "Works out what the plus numbers must add up to. If that is impossible, returns 0.",
                     "P + M = total and P - M = target. Adding both gives 2P = total + target.",
                     "Skipping the odd check would round the half away and count for the wrong sum."),
        "start": text("Choosing from nothing", "One way to make 0, no way to make anything else.",
                      None, "Starting with ways[0][0] = 0 makes every box 0."),
        "item": text("One more number", "Moves to the next row."),
        "sum": text("Every sum up to the goal", "Starts at s = 0, not at 1.", "A number 0 doubles the count for the sum 0 as well."),
        "minus": text("The number gets a minus", "It is not part of the plus numbers, so the count from the row above stays."),
        "plus": text("The number gets a plus", "The other plus numbers must make up the rest: add their count.",
                     "The two groups of choices differ in the sign of this number, so nothing is counted twice."),
        "done": text("Read the last corner", "Returns the number of sign choices."),
        "io": text("Read the input", "Reads the numbers and the target, and prints the count."),
    },
    frames={
        "goal": signs_goal,
        "start": lambda e: ("The table counts how many choices give each sum. With no numbers there is one way to make 0, and none for anything else.",
                            signs(e.a, 0, e.a.goal, {(0, 0): "base"})),
        "item": lambda e: MERGE,
        "sum": lambda e: MERGE,
        "minus": signs_minus,
        "plus": signs_plus,
        "done": signs_done,
    },
    cases=[
        case("Example", "Five ones, target 3: exactly one of them gets the minus.", [1, 1, 1, 1, 1], 3),
        case("Different numbers", "Not every sum can be reached now.", [1, 2, 1, 2], 2),
        case("A zero", "+0 and -0 are two different choices, so the count doubles.", [0, 2, 1], 1),
        case("Impossible", "Odd and even do not fit together, so no table is needed.", [2, 4], 3),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Coin Change
# ═════════════════════════════════════════════════════════════════════════════

def purse(v, a, coin=None, tones=None, **extra):
    row = [None if k > a else (float("inf") if x >= v.IMPOSSIBLE else x) for k, x in enumerate(v.fewest)]
    n = len(v.fewest)
    return board(grid("coins", list(v.coins) + [NO] * (n - len(v.coins)), "coins", look="round", tones=coin),
                 grid("fewest", row, "fewest[a]: the fewest coins that pay a", cols=range(n), tones=tones), **extra)


def count(x):
    return "∞" if x >= 10 ** 9 else str(x)


def coin_try(e):
    v, a, coin = e.a, e.a.a, e.a.coin
    which = {v.coins.index(coin): "a"}
    if coin > a:
        return (f"The coin {coin} is worth more than {a}. It cannot be used.", purse(v, a, {v.coins.index(coin): "bad"}, {a: "now"}))
    rest, before, now = v.fewest[a - coin], e.b.fewest[a], v.fewest[a]
    links = [(("fewest", a - coin), ("fewest", a), "a")]
    if rest >= v.IMPOSSIBLE:
        said = f"Pay {a} with a last coin of {coin}: then {a - coin} must be paid first, and that is impossible (∞). No help."
    elif now < before:
        said = f"Last coin {coin}: first pay {a - coin}, which takes {plural(rest, 'coin')}, then add this one. {rest} + 1 = {now}" + (
            f", better than {before}." if before < v.IMPOSSIBLE else ".")
    else:
        said = f"Last coin {coin}: {rest} + 1 = {rest + 1}. That does not beat {before}, so the box stays."
    return (said, purse(v, a, which, {a: "now", a - coin: "a"}, links=links, now=("fewest", a),
                        formula=f"fewest[{a}]@now = min( {count(before)} , {count(rest)}@a + 1 ) = {count(now)}@now"),
            ask(f"Before this coin the box for {a} says {count(before)}. Paying {a - coin} takes {count(rest)}. What does it say after the coin {coin}?",
                count(now), (count(rest), f"That pays only {a - coin}. The coin {coin} itself counts as one more."),
                (str(rest + 1) if rest < v.IMPOSSIBLE else "1", "The box already holds something better. Keep the smaller number."),
                (count(before), f"The coin {coin} gives a cheaper way: {count(rest)} + 1."))
            if rest < v.IMPOSSIBLE else None)


def coin_done(e):
    v, n = e.b, e.b.amount
    if e.result == -1:
        return (f"The box for {n} still says ∞: no combination of these coins pays exactly {n}. Print -1.", purse(v, n, {}, {n: "bad"}, answer=-1))
    if n == 0:
        return ("Paying 0 takes no coins at all.", purse(v, 0, {}, {0: "good"}, answer=0))
    a, used, links, tones = n, [], [], {n: "good"}
    while a:
        coin = next(c for c in v.coins if c <= a and v.fewest[a - c] + 1 == v.fewest[a])
        links.append((("fewest", a), ("fewest", a - coin), "good"))
        used.append(coin)
        a -= coin
        tones[a] = "good"
    return [(f"The box for {n} says {e.result}. That is the answer.", purse(v, n, {}, {n: "good"}, answer=e.result)),
            (f"Which coins? Jump back along the coins that gave the best value: {' + '.join(map(str, used))} = {n}.",
             purse(v, n, {v.coins.index(c): "good" for c in used}, tones, links=links, answer=e.result))]


explain(
    "Coin Change", "board", "fewest_coins",
    plain="You have coins of certain values, as many of each as you like. Pay an exact amount with as few coins as possible.",
    slow="Always taking the largest coin that fits looks right and is wrong: with coins 1, 3, 4 it pays 6 as 4 + 1 + 1. Two coins, 3 + 3, are enough.",
    idea="Think about the last coin you put down. Whatever it is, the amount before it was smaller, and the fewest coins for that smaller amount are "
         "already known. Try every coin as the last one and keep the best.",
    recipe=dict(box="fewest[a] is the smallest number of coins that pay exactly a. ∞ means impossible.",
                choice="Which coin is the last one? The rest, a minus that coin, was solved before.",
                start="fewest[0] = 0: paying nothing takes no coins.",
                order="From small amounts to large ones.",
                answer="fewest[amount], or -1 if it is still ∞."),
    rule="fewest[a]@now = 1 + the smallest fewest[a-coin]@a over all coins",
    time="O(amount · coins)", space="O(amount)",
    why=why_tree(5, lambda a: [a - c for c in (1, 3, 4) if c <= a], str, lambda a: f"\"pay {a}\"",
                 "Coins 1, 3 and 4, and 5 to pay. The last coin was 1, 3 or 4, so ask about 4, 2 and 1.",
                 big=(100, "the amount 100")),
    notes={"cpp": "IMPOSSIBLE is a large number, but not the largest int: adding 1 to INT_MAX would overflow.",
           "java": "IMPOSSIBLE is a large number, but not Integer.MAX_VALUE: adding 1 to that would become negative.",
           "python": "float(\"inf\") would work as well, since infinity plus one is still infinity."},
    blocks={
        "start": text("Nothing to pay, no coins", "All amounts start as impossible, except 0.",
                      "min always prefers a real number, so \"impossible\" must be larger than any real answer.",
                      "Starting with 0 everywhere would make every amount look free."),
        "loop": text("One amount after another", "Works out every amount from 1 up.", "a minus a coin is always smaller than a, so it is already done."),
        "coin": text("Try each coin as the last one", "Goes through all coin values."),
        "try": text("One more coin than the rest", "If the coin is not too large, paying the rest plus this coin is one way to pay a. Keep the smaller count.",
                    "The best way to pay a has some last coin. Taking it away must leave the best way to pay the rest, or it could be improved.",
                    "Always taking the largest coin first fails for coins 1 3 4 and amount 6."),
        "done": text("Read the last box", "Returns the count, or -1 if the amount cannot be paid."),
        "io": text("Read the input", "Reads the coins and the amount."),
    },
    frames={
        "start": lambda e: ("One box per amount. ∞ means \"no way known\". Only 0 is sure: paying nothing takes 0 coins.",
                            purse(e.a, len(e.a.fewest) - 1, {}, {0: "base"})),
        "loop": lambda e: MERGE,
        "coin": lambda e: MERGE,
        "try": coin_try,
        "done": coin_done,
    },
    cases=[
        case("The trap", "Taking the largest coin first would need 3 coins. The table finds 2.", [1, 3, 4], 6),
        case("Impossible", "With coins of 2 and 4, odd amounts stay ∞.", [2, 4], 7),
        case("Nothing to pay", "0 coins, not -1.", [1], 0),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Coin Change II
# ═════════════════════════════════════════════════════════════════════════════

def change(v, i, a, tones=None, **extra):
    return board(grid("ways", upto(v.ways, i, a), "ways[i][a]: ways to pay a with only the first i coins",
                      cols=range(v.amount + 1), heads=["no coins", *(f"+ coin {c}" for c in v.coins)], tones=tones), **extra)


def change_without(e):
    v = e.a
    if v.coin <= v.a:
        return MERGE
    i, a = v.i, v.a
    return (f"The coin {v.coin} is too large for {a}, so nothing changes. Copy the row above: {v.ways[i - 1][a]}.",
            change(v, i, a, {(i, a): "now", (i - 1, a): "a"}, links=[(("ways", i - 1, a), ("ways", i, a), "a")], now=("ways", i, a),
                   formula=f"ways[{i}][{a}]@now = {v.ways[i - 1][a]}@a"))


def change_with(e):
    v = e.a
    if v.coin > v.a:
        return None
    i, a, c = v.i, v.a, v.coin
    x, y, now = v.ways[i - 1][a], v.ways[i][a - c], v.ways[i][a]
    return (f"Pay {a} without the coin {c}: {plural(x, 'way')}, one row up. Or put down one {c} and pay the other {a - c}, still with {c} allowed: "
            f"{plural(y, 'way')}, same row.",
            change(v, i, a, {(i, a): "now", (i - 1, a): "a", (i, a - c): "b"}, now=("ways", i, a),
                   links=[(("ways", i - 1, a), ("ways", i, a), "a"), (("ways", i, a - c), ("ways", i, a), "b")],
                   formula=f"ways[{i}][{a}]@now = {x}@a + {y}@b = {now}@now"),
            ask(f"Without the coin {c}: {x}. With at least one {c}: {y}. What is ways[{i}][{a}]?", now,
                (x, f"Ways that use the coin {c} are missing."), (y, f"Ways without the coin {c} are missing."),
                (x + v.ways[i - 1][a - c], f"That allows only one coin of {c}. Read the same row, where {c} may be used again."),
                (max(x, y), "Counting adds. Taking the larger is for \"best\" questions."),
                why="A way either has no such coin or at least one. The two groups never overlap."))


def change_done(e):
    v, n = e.b, len(e.b.coins)
    found = []

    def pay(k, rest, used):
        if rest == 0:
            found.append("+".join(map(str, used)) or "no coins")
        elif k < n and rest > 0:
            pay(k, rest - v.coins[k], used + [v.coins[k]])
            pay(k + 1, rest, used)

    pay(0, v.amount, [])
    corner = {(n, v.amount): "good" if e.result else "bad"}
    steps = [(f"All coins allowed, the whole amount: {plural(e.result, 'way')}. That is the answer.", change(v, n, v.amount, corner, answer=e.result))]
    if 1 < len(found) <= 6:
        steps.append(("Written out. Each combination appears once, in the order in which the coins were allowed. 1+2 and 2+1 would be the same one.",
                      change(v, n, v.amount, corner, answer=e.result, out=found)))
    return steps


explain(
    "Coin Change II", "board", "combinations",
    plain="You have coins of certain values, as many of each as you like. In how many different ways can you pay the amount? 1+2 and 2+1 are the same way.",
    slow="Counting by \"what is the last coin?\" counts 1+2 and 2+1 separately. The coins have to be taken in a fixed order.",
    idea="Allow the coins one kind at a time. When a new coin comes in, every way to pay either does not use it, and was counted before, or uses it "
         "at least once. Take one such coin away, and a smaller amount remains.",
    recipe=dict(box="ways[i][a] is the number of ways to pay a using only the first i kinds of coins.",
                choice="Do not use coin i at all, or put down one of it and go on, with coin i still allowed.",
                start="ways[0][0] = 1: paying nothing with nothing is one way.",
                order="Row by row, and inside a row from left to right.",
                answer="ways[n][amount]: all coins allowed."),
    rule="ways[i][a]@now = ways[i-1][a]@a + ways[i][a-coin]@b",
    time="O(coins · amount)", space="O(coins · amount)",
    smaller="One row is enough, filled from LEFT to right: ways[a] += ways[a - coin]. In the 0/1 Knapsack it goes from right to left. That direction is the "
            "whole difference between using a thing once and using it as often as you like.",
    why=why_tree((2, 4), lambda q: [(q[0] - 1, q[1])] + ([(q[0], q[1] - q[0])] if q[1] >= q[0] else []) if q[0] and q[1] else [],
                 lambda q: f"{q[0]},{q[1]}", lambda q: f"\"{plural(q[0], 'coin')} allowed, pay {q[1]}\"",
                 "Coins 1 and 2, and 4 to pay. The circle 2,4 asks: with both coins allowed, how many ways to pay 4?",
                 big=((20, 200), "coins 1 to 20 and the amount 200")),
    notes={"cpp": "The answer fits in 32 bits, but boxes that do not lead to it may grow huge. With unsigned numbers that overflow is harmless.",
           "java": "The answer fits in 32 bits, but boxes that do not lead to it may grow huge. If a long overflows there, the answer is not affected.",
           "python": "Python integers grow as needed, so nothing can overflow."},
    blocks={
        "start": text("No coins allowed", "Paying 0 is possible in one way. Everything else is not."),
        "coin": text("Allow one more kind of coin", "Moves to the next row.",
                     "Fixing the order in which kinds come in is what keeps 1+2 and 2+1 from being counted twice.",
                     "Looping over amounts outside and coins inside counts every order separately."),
        "amount": text("Every amount", "Fills the row from 0 to the amount, from left to right."),
        "without": text("Do not use this coin", "The ways that use only the earlier coins: one row up."),
        "with": text("Use it at least once", "Put one down, and count the ways to pay the rest in the same row.",
                     "Same row means the coin is still allowed, so it can be used again and again.",
                     "Reading the row above would allow each coin only once. That is the 0/1 Knapsack."),
        "done": text("Read the last corner", "Returns the count with all coins allowed."),
        "io": text("Read the input", "Reads the amount and the coins."),
    },
    frames={
        "start": lambda e: ("Row by row, one more kind of coin is allowed. Without coins you can pay 0 (one way: do nothing) and nothing else.",
                            change(e.a, 0, e.a.amount, {(0, 0): "base"})),
        "coin": lambda e: MERGE,
        "amount": lambda e: MERGE,
        "without": change_without,
        "with": change_with,
        "done": change_done,
    },
    cases=[
        case("Example", "Every way to pay 5 with coins of 1, 2 and 5.", 5, [1, 2, 5]),
        case("Impossible", "Only even amounts can be paid.", 3, [2]),
        case("Order of the coins", "The coins may come in any order. The result is the same.", 6, [4, 2]),
    ])
