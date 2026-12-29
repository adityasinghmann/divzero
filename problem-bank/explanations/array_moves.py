"""Moving things around inside an array or a matrix, without a second one."""
from types import SimpleNamespace

from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening
from array_maps import row

# ═════════════════════════════════════════════════════════════════════════════
# First Missing Positive
# ═════════════════════════════════════════════════════════════════════════════

def homes(nums, tones=None, moves=None, wanted=None, **values):
    n = len(nums)
    return board(row(nums, tones, moves=moves), grid("wanted", list(range(1, n + 1)), "who should live there", cols=range(n), tones=wanted), **values)


def at_home(nums):
    return {k: "good" for k, x in enumerate(nums) if x == k + 1}


def home_place(e):
    v = e.a
    nums, n = v.nums, len(v.nums)
    steps = []
    if not hasattr(e.b, "n"):
        memory.clear()
        memory["i"] = 0
        steps = [(f"{plural(n, 'number')}, so the answer lies between 1 and {n + 1}. Each number from 1 to {n} gets a home: number x belongs at place x - 1. We send them home by swapping.", homes(nums, at_home(nums)))]
    i = memory["i"]
    if i >= n:
        return steps or MERGE
    x = nums[i]
    fits = 1 <= x <= n
    if fits and nums[x - 1] != x:
        return steps or MERGE
    memory["i"] += 1
    if x == i + 1:
        said = f"Place {i}: {x} is at home. Go on."
    elif fits:
        said = f"Place {i}: {x} belongs at place {x - 1}, but there is a {x} already. This one is a duplicate. It stays where it is."
    else:
        said = f"Place {i}: {x} {'is not positive' if x < 1 else f'is larger than {n}'}, so it has no home here. It stays, until perhaps somebody needs the place."
    return steps + [(said, homes(nums, {**at_home(nums), i: "good" if x == i + 1 else "out"}))]


def home_swap(e):
    v, i = e.a, memory["i"]
    x, home = e.b.nums[i], v.home
    other = e.b.nums[home]
    return (f"Place {i}: {x} belongs at place {x} - 1 = {home}. There sits {other}. Swap them: {x} is at home now, for good. {other} has come to place {i}, so look at place {i} once more.",
            homes(v.nums, {**at_home(v.nums), i: "now", home: "a"}, {i: home, home: i}, {home: "a"}),
            ask(f"{x} stands at place {i}. Where does it belong?", f"place {home}", (f"place {x}", "Places begin at 0, numbers at 1. So it is one place earlier."), (f"place {i}", f"Place {i} is the home of {i + 1}.")))


def home_search(e):
    if e.alone:
        return MERGE
    v, i = e.a, e.a.i
    x = v.nums[i]
    if e.returned:
        return (f"Place {i} should hold {i + 1}, but there is {x}. If {i + 1} were in the list, it would live here. So the smallest missing number is {i + 1}.",
                homes(v.nums, {**{k: "good" for k in range(i)}, i: "bad"}, wanted={i: "good"}, answer=i + 1),
                ask(f"Place {i} holds {x} instead of {i + 1}. What is the answer?", i + 1, (i, "Numbers begin at 1, places at 0."), (x, f"{x} is in the list. We look for a missing number.")))
    return f"Now look who is missing. Place {i} holds {x}: right." if i == 0 else f"Place {i} holds {x}: right.", homes(v.nums, {k: "good" for k in range(i + 1)}, wanted={i: "a"})


def shelf(cells, tones, wanted=None, moves=None, **values):
    return board(grid("n", cells, "nums", cols=range(4), tones=tones, moves=moves), grid("w", [1, 2, 3, 4], "who should live there", cols=range(4), tones=wanted), **values)


explain(
    "First Missing Positive", "board", "first_missing",
    plain="Which is the smallest positive number (1, 2, 3, ...) that is NOT in the list? Without extra memory.",
    slow="Looking through the whole list for 1, then for 2, and so on: 10 billion looks for 100,000 numbers. A set would be fast, but it needs a second list's worth of memory.",
    idea="n numbers can cover at most 1 to n, so the answer is at most n + 1. That means the list itself has exactly one place for every number that matters. Send each number x home to place x - 1. "
         "Then the first place with a wrong inhabitant tells the answer.",
    recipe=dict(keep="Nothing extra: the list itself becomes the memory.", start="Numbers anywhere.", step="As long as the number here has a home elsewhere, and its home is not taken by an equal one: swap it there.",
                why="Every swap brings one number home for good. So there are at most n swaps in all, even though a while loop stands inside a for loop.",
                answer="The first place i that does not hold i + 1. If there is none: n + 1."),
    time="O(n)", space="O(1)", legend={"now": "came here by the swap", "a": "its home", "good": "at home", "bad": "wrong inhabitant", "out": "no home, or a duplicate"},
    why=intro("Let the list be its own memory.",
              ("Four numbers. Can the answer be 9? No: then 1 to 8 would all have to be in the list, but it has only four places. The answer is at most 5.", shelf([3, 4, -1, 1], {})),
              ("So only 1, 2, 3 and 4 matter, and there are four places. Give each number a home: 1 lives at place 0, 2 at place 1, and so on. -1 has no home.", shelf([3, 4, -1, 1], {2: "out"}, {k: "a" for k in range(4)}),
               ask("Where does the number 4 live?", "place 3", ("place 4", "Places begin at 0."), ("place 0", "That is the home of 1."))),
              ("If everybody goes home, it looks like this. Only place 1 has a stranger: 2 is missing.", shelf([1, -1, 3, 4], {0: "good", 1: "bad", 2: "good", 3: "good"}, {1: "good"}, {0: 3, 1: 2, 2: 0, 3: 1}, answer=2)),
              label="The key insight"),
    notes={"cpp": "home is saved before the swap, because the swap changes nums[i].", "java": "home is saved before the swap, because the swap changes nums[i].",
           "python": "home is saved first. nums[i], nums[nums[i] - 1] = ... in one line would go wrong: nums[i] changes in the middle of it."},
    blocks={
        "place": text("Does this number have a home elsewhere?", "Only numbers from 1 to n have one. And if an equal number lives there already, swapping would change nothing.",
                      None, "Without the test for an equal number, two duplicates would be swapped forever."),
        "swap": text("Send it home", "The number goes to place x - 1. Whoever sat there comes here and is looked at next.", "This is why it is a while and not an if: the newcomer may have a home too."),
        "search": text("Who is missing?", "The first place that does not hold its number gives the answer."),
        "full": text("Nobody is missing", "All places from 1 to n are right, so the next number is n + 1."),
        "io": text("Read the input", "Reads the list and prints the answer."),
    },
    frames={"place": home_place, "swap": home_swap, "search": home_search,
            "full": lambda e: (f"Everybody is at home: 1 to {e.b.n} are all there. The first missing number is {e.result}.", homes(e.b.nums, {k: "good" for k in range(e.b.n)}, answer=e.result))},
    cases=[
        case("Example", "2 is missing.", [3, 4, -1, 1]),
        case("Nobody is missing", "The answer is n + 1.", [2, 3, 1]),
        case("A duplicate", "Two equal numbers want the same home.", [1, 1]),
        case("All too large", "Nobody has a home, so 1 is missing.", [7, 8, 9]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Spiral Matrix
# ═════════════════════════════════════════════════════════════════════════════

def path(e, side=(), **values):
    m, out = e.a.matrix, e.a.out
    rows, cols = len(m), len(m[0])
    side = list(side)
    taken = {spot: "out" for spot in memory["taken"]}
    tones = {**taken, **{spot: "now" for spot in side}}
    memory["taken"] += side
    fresh = {k: "now" for k in range(len(out) - len(side), len(out))}
    per = min(9, rows * cols)
    cells = out + [None] * (rows * cols - len(out))
    lines = [cells[k:k + per] for k in range(0, len(cells), per)]
    lines[-1] += [None] * (per - len(lines[-1]))
    return board(grid("m", m, "matrix", cols=range(cols), heads=range(rows), tones=tones),
                 grid("out", lines, "out: the way so far", tones={(k // per, k % per): "now" for k in fresh}), **values)


def walls(v):
    if v.top > v.bottom or v.left > v.right:
        return {"left to walk": "nothing"}
    span = lambda a, b: str(a) if a == b else f"{a} to {b}"
    return {"rows": span(v.top, v.bottom), "columns": span(v.left, v.right)}


def spiral_start(e):
    memory["taken"] = []
    return "Four walls stand around the matrix. We walk along the inside of a wall, and after each side that wall moves one step inwards.", path(e, **walls(e.a))


def side(name, way, changed, cells, wall, question):
    def frame(e):
        if getattr(e.a, changed) == getattr(e.b, changed):
            return MERGE
        walked = cells(e.b)
        if not walked:
            return MERGE
        m = e.a.matrix
        said = [m[r][c] for r, c in walked]
        text_ = f"{name.format(r=walked[0][0], c=walked[0][1])}: {', '.join(map(str, said))}. " + (f"The {changed} wall moves to {wall} {getattr(e.a, changed)}." if e.a.top <= e.a.bottom and e.a.left <= e.a.right else f"The {changed} wall moves inwards and passes the opposite wall.")
        wrong = question(e.b)
        quiz = ask("Which number comes next?", said[0], *[(m[r][c], why) for (r, c), why in wrong]) if memory["taken"] and wrong else None
        return text_, path(e, walked, walking=way, **walls(e.a)), quiz
    return frame


def spiral_stop(e):
    v = e.a
    if v.top <= v.bottom and v.left <= v.right:
        return MERGE
    gone = "row" if v.top > v.bottom else "column"
    return (f"The walls have met: no {gone} is left. Stop here. Walking back now would take the same numbers a second time.", path(e, **walls(v)))


explain(
    "Spiral Matrix", "board", "spiral",
    plain="Read a matrix in a spiral: along the top row to the right, down the right side, back along the bottom, up the left side, and so on inwards.",
    slow="Marking every visited cell and turning whenever the next one is taken works too, but it needs a second matrix.",
    idea="Four walls are enough: top, bottom, left and right. Walk along one wall, then move it one step inwards. What is left is a smaller matrix, and the same four walks start again.",
    recipe=dict(keep="Four numbers: the first and last row, the first and last column that are still left.", start="The walls are the edges of the matrix.", step="Right along the top, down along the right, left along the bottom, up along the left. After each side, its wall moves inwards.",
                why="Every side is taken once and then lies outside the walls. So no cell is taken twice or forgotten.", answer="The numbers in the order in which they were read."),
    time="O(rows · columns)", space="O(1) besides the answer", legend={"now": "this walk", "out": "taken"},
    why=intro("Peel the matrix like an onion.",
              ("One round along the edge: right, down, left, up. That is the outer skin.", board(grid("g", [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], "matrix", tones={(r, c): "now" for r in range(3) for c in range(4) if r in (0, 2) or c in (0, 3)}))),
              ("Take it off, and what is left is a matrix again, only smaller. The same walk works on it. When nothing is left between the walls, everything has been read.",
               board(grid("g", [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], "matrix", tones={**{(r, c): "out" for r in range(3) for c in range(4)}, (1, 1): "now", (1, 2): "now"}))),
              label="The key insight"),
    notes={"cpp": "out.reserve is not needed: push_back is fast enough.", "java": "The result is a List, because its length is simply rows · columns.", "python": "range(right, left - 1, -1) counts down and includes left."},
    blocks={
        "start": text("Four walls", "They enclose everything that has not been read yet. The loop runs as long as there is something between them."),
        "east": text("Right along the top", "Reads the top row. Then the top wall moves down."),
        "south": text("Down along the right", "Begins below the corner, because the top wall has moved already.", "So no corner is read twice."),
        "stop": text("Is there anything left?", "After right and down, the walls may have met.",
                     None, "Without this test, a single remaining row would be read once to the right and once more back to the left."),
        "west": text("Left along the bottom", "Reads the bottom row backwards. Then the bottom wall moves up."),
        "north": text("Up along the left", "Reads the left column upwards. Then the left wall moves to the right."),
        "done": text("The whole spiral", "Every number has been read exactly once."),
        "io": text("Read the input", "Reads the matrix and prints the spiral."),
    },
    frames={"start": opening("out")(spiral_start),
            "east": side("Right along row {r}", "right", "top", lambda b: [(b.top, c) for c in range(b.left, b.right + 1)], "row",
                         lambda b: [((b.bottom, b.right), "That is at the bottom. After going up we turn right, along the top.")]),
            "south": side("Down column {c}", "down", "right", lambda b: [(r, b.right) for r in range(b.top, b.bottom + 1)], "column",
                          lambda b: [((b.top, b.left), "That is at the other end of the row. A spiral turns, it does not jump back."), ((b.bottom, b.right), "That comes later on this side. We go down step by step.")]),
            "stop": spiral_stop,
            "west": side("Left along row {r}", "left", "bottom", lambda b: [(b.bottom, c) for c in range(b.right, b.left - 1, -1)], "row",
                         lambda b: [((b.bottom, b.left), "That is the far end of the bottom row. We come from the right."), ((b.top, b.right), "We are at the bottom right corner. The next one is beside it, in the bottom row.")]),
            "north": side("Up column {c}", "up", "left", lambda b: [(r, b.left) for r in range(b.bottom, b.top - 1, -1)], "column",
                          lambda b: [((b.top, b.left), "That is the upper end. We come from below."), ((b.bottom, b.left + 1), "First the left side, up along the wall.")] if b.left < b.right else [((b.top, b.left), "That is the upper end. We come from below.")]),
            "done": lambda e: (f"All {len(e.result)} numbers have been read, each one exactly once.", path(e))},
    cases=[
        case("Example", "Three sides and a stop in the middle row.", [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]),
        case("Square", "A single cell is left in the middle.", [[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
        case("One column", "The first number, then straight down.", [[1], [2], [3], [4]]),
        case("One row", "There is no way back.", [[1, 2, 3, 4]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Rotate Image
# ═════════════════════════════════════════════════════════════════════════════

def photo(e, tones=None, moves=None, first=None, **values):
    m = e.a.matrix
    n = len(m)
    return board(grid("old", memory["old"], "before", tones=first), grid("m", m, "matrix", cols=range(n), heads=range(n), tones=tones, moves=moves), **values)


def diagonal(n):
    return {(k, k): "base" for k in range(n)}


def turn_flip(e):
    v = e.a
    m, n = v.matrix, len(v.matrix)
    steps = []
    if not hasattr(e.b, "n"):
        memory.clear()
        memory.update(old=e.b.matrix, row=0, done=[])
        steps = [("First mirror the matrix at its diagonal, from the top left to the bottom right corner. The numbers on the diagonal stay." if n > 1 else "One single number. It lies on the diagonal, so mirroring does not move it.",
                  photo(SimpleNamespace(a=e.b), diagonal(n)))]
    if m == e.b.matrix:
        return steps or MERGE
    r, c = v.r, v.c
    memory["done"] += [(r, c), (c, r)]
    x, y = m[c][r], m[r][c]
    return steps + [(f"{x} from row {r}, column {c} and {y} from row {c}, column {r} change places.",
                     photo(e, {**diagonal(n), (r, c): "now", (c, r): "a"}, {(r, c): (c, r), (c, r): (r, c)}),
                     ask(f"{x} stands in row {r}, column {c}. Where does the diagonal mirror send it?", f"row {c}, column {r}", (f"row {r}, column {n - 1 - c}", "That is the mirror from left to right. It comes later."), (f"row {n - 1 - r}, column {c}", "That is the mirror from top to bottom.")) if c != n - 1 - c else None)]


def turn_row(e):
    v = e.a
    m, n = v.matrix, len(v.matrix)
    if e.returned:
        old = memory["old"]
        return (f"Done. Compare: the first row {' '.join(map(str, old[0]))} is now the last column, read from top to bottom. That is a quarter turn to the right." if n > 1 else "Turning a single number changes nothing.",
                photo(e, {(k, n - 1): "good" for k in range(n)}, None, {(0, k): "good" for k in range(n)}))
    r = memory["row"]
    memory["row"] += 1
    return (f"{'Now mirror every row from left to right. ' if r == 0 else ''}Row {r}: {' '.join(map(str, e.b.matrix[r]))} becomes {' '.join(map(str, m[r]))}.",
            photo(e, {(r, c): "now" for c in range(n)}, {(r, c): (r, n - 1 - c) for c in range(n)}))


LETTERS = [["A", "b", "c"], ["d", "e", "f"], ["g", "h", "i"]]


def mirror(cells, tones=None, moves=None, **values):
    return board(grid("p", cells, "a photo", cols=range(3), heads=range(3), tones=tones, moves=moves), **values)


explain(
    "Rotate Image", "board", "rotate",
    plain="Turn a square matrix by 90 degrees to the right, without a second matrix.",
    slow="Copying every number into a second matrix at its new place is easy, but it needs twice the memory, and it is not allowed here.",
    idea="A quarter turn is the same as two mirrors, one after the other: first at the diagonal, then from left to right. And a mirror is easy to do in place, because it only swaps pairs.",
    recipe=dict(keep="Nothing extra, only pairs that are swapped.", start="The matrix as it is.", step="Swap every pair (r, c) and (c, r). Then turn every row around.",
                why="The diagonal mirror sends (r, c) to (c, r). The second one sends that to (c, n - 1 - r). That is exactly where a quarter turn puts it: row r becomes column n - 1 - r.",
                answer="The matrix itself."),
    time="O(n²)", space="O(1)", legend={"now": "moved", "a": "its partner", "base": "the diagonal stays", "good": "first row, last column"},
    why=intro("One turn is two mirrors.",
              ("Watch the first row: A b c. After a quarter turn to the right it has to stand in the LAST column, from top to bottom.", mirror(LETTERS, {(0, c): "good" for c in range(3)})),
              ("First mirror: at the diagonal. Rows become columns. A b c stands upright now, but in the first column.", mirror([list(line) for line in zip(*LETTERS)], {(r, 0): "good" for r in range(3)}, {(r, c): (c, r) for r in range(3) for c in range(3)}),
               ask("What is missing to bring the first column to the right side?", "mirror left to right", ("mirror top to bottom", "Then A b c would stand on its head."), ("mirror at the diagonal again", "Then everything would be as before."))),
              ("Second mirror: from left to right. A b c is in the last column: a perfect quarter turn. And each mirror only swaps pairs, so no second matrix is needed.",
               mirror([list(line)[::-1] for line in zip(*LETTERS)], {(r, 2): "good" for r in range(3)}, {(r, c): (r, 2 - c) for r in range(3) for c in range(3)})),
              label="The key insight"),
    notes={"cpp": "The matrix is passed by reference (&), so the original itself changes.", "java": "Arrays are passed as references, so the original itself changes.",
           "python": "row.reverse() changes the row in place. row[::-1] would build a new list."},
    blocks={
        "flip": text("Mirror at the diagonal", "Swaps the number in row r, column c with the one in row c, column r.", "c starts at r + 1, so every pair is swapped once.",
                     "Starting c at 0 would swap every pair twice, and everything would be back where it was."),
        "turn": text("Mirror every row", "Turning each row around brings the first column to the right side."),
        "io": text("Read the input", "Reads the matrix, turns it, and prints it."),
    },
    frames={"flip": turn_flip, "turn": turn_row},
    cases=[
        case("Example", "Three swaps, then three rows.", [[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
        case("Four by four", "The same two mirrors, no special case for an even size.", [[5, 1, 9, 11], [2, 4, 8, 10], [13, 3, 6, 7], [15, 14, 12, 16]]),
        case("One number", "Nothing moves.", [[1]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Next Permutation
# ═════════════════════════════════════════════════════════════════════════════

def skyline(nums, tones=None, moves=None, **values):
    return board(grid("nums", nums, "nums, drawn as bars", cols=range(len(nums)), tones=tones, moves=moves, look="bars"), **values)


def tail_tones(i, n):
    return {k: "out" for k in range(i + 1, n)}


def next_dip(e):
    v = e.a
    nums, n = v.nums, len(v.nums)
    steps = []
    if not hasattr(e.b, "i"):
        memory.clear()
        steps = [("The next larger order should change as little as possible. So start at the right end: how far does it only go down, from left to right?", skyline(nums, {n - 1: "out"}))]
        i, further = n - 2, v.i < n - 2
    else:
        i, further = e.b.i, v.i < e.b.i
    if i < 0:
        return steps + [("No dip anywhere: the whole list goes down. This is the very last order, there is no larger one. So it starts again with the smallest.", skyline(nums, tail_tones(-1, n)))]
    x, y = nums[i], nums[i + 1]
    if further:
        return steps + [(f"{x} at place {i} is {'larger than' if x > y else 'equal to'} its right neighbour {y}. So the tail from here on goes down: it is in its LARGEST order already. Nothing to gain there. Go left.",
                         skyline(nums, {**tail_tones(i, n), i: "now"}))]
    return steps + [(f"{x} at place {i} is smaller than its right neighbour {y}: here is the dip. This is the place furthest to the right that can grow.",
                     skyline(nums, {**tail_tones(i, n), i: "bad"}),
                     ask(f"The tail behind {x} only goes down. Which number has to change?", x, (y, "The tail is in its largest order already. Changing only the tail makes the list smaller."), (nums[n - 1], "The last number alone cannot make the list larger.")))]


def next_partner(e):
    v = e.a
    if not hasattr(v, "j"):
        return MERGE
    nums, n, i = v.nums, len(v.nums), v.i
    if not (v.j == n - 1 if not hasattr(e.b, "j") else v.j == e.b.j):
        return MERGE
    j, x = v.j, nums[v.i]
    skipped = nums[j + 1:][::-1]
    return (f"{x} should grow, but as little as possible. The tail goes down, so search from the right for the first number larger than {x}"
            + (f": {names(skipped)} {'is' if len(skipped) == 1 else 'are'} not, " if skipped else ": ") + f"{nums[j]} is. That is the smallest one that is larger.",
            skyline(nums, {**tail_tones(i, n), i: "bad", j: "a"}),
            ask(f"{x} is replaced by a number from the tail {' '.join(map(str, nums[i + 1:]))}. Which one makes the list larger by as little as possible?", nums[j],
                *([(nums[i + 1], f"{nums[i + 1]} is larger than necessary.")] if nums[i + 1] != nums[j] else []), *([(nums[-1], f"{nums[-1]} is not larger than {x}, so the list would not grow.")] if nums[-1] <= x else [])))


def next_swap(e):
    v = e.a
    i, j, n = v.i, v.j, len(v.nums)
    return (f"Swap {v.nums[j]} and {v.nums[i]}. Place {i} has grown from {v.nums[j]} to {v.nums[i]}. The tail still goes down.", skyline(v.nums, {**tail_tones(i, n), i: "good", j: "a"}, {i: j, j: i}))


def next_tail(e):
    v = e.a
    i, n = v.i, len(v.nums)
    old, new = e.b.nums[i + 1:], v.nums[i + 1:]
    tones = {**{k: "good" for k in range(n)}, **{k: "now" for k in range(i + 1, n)}}
    if len(old) == 1:
        said = f"Behind place {i} there is only {old[0]}, so nothing has to be turned around."
    else:
        said = f"{'The tail' if i >= 0 else 'The whole list'} goes down: the largest order. We want the smallest one, going up. No sorting needed, just turn it around: {' '.join(map(str, old))} becomes {' '.join(map(str, new))}."
    return (said + f" The answer: {' '.join(map(str, v.nums))}.", skyline(v.nums, tones, {k: n + i - k for k in range(i + 1, n)}),
            ask(f"The tail is {' '.join(map(str, old))}. In which order is it smallest?", " ".join(map(str, new)), (" ".join(map(str, old)), "That is its largest order.")) if old != new else None)


ORDERS = [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]


def orders(tones, **values):
    return board(grid("o", ORDERS, "all orders of 1, 2, 3, sorted like words in a dictionary", tones=tones), **values)


def line(r, tone):
    return {(r, c): tone for c in range(3)}


explain(
    "Next Permutation", "board", "next_permutation",
    plain="All orders of the numbers are sorted like words in a dictionary. Which one comes right after this one? After the last one, the first one follows.",
    slow="Building all orders, sorting them and looking up the next one: already 20 numbers have more than 2 quintillion orders.",
    idea="To grow as little as possible, leave as much as possible on the left unchanged. From the right, find the first number that is smaller than its neighbour. Replace it by the next larger number from the "
         "tail behind it. Then put the tail into its smallest order.",
    recipe=dict(keep="The place of the dip, and its partner in the tail.", start="At the right end.", step="Find the dip, find its partner, swap them, turn the tail around.",
                why="The tail goes down, so it is in its largest order and cannot grow by itself. The number before it must grow, by as little as possible. Behind it, the smallest order is best.", answer="The list itself."),
    time="O(n)", space="O(1)", legend={"now": "looked at, or turned around", "bad": "the dip: it has to grow", "a": "its partner", "good": "the new beginning", "out": "goes down"},
    why=intro("Like a counter that rolls over.",
              ("The six orders of 1, 2, 3. From each one to the next, the list grows, but by as little as possible.", orders({})),
              ("After 1 3 2 comes 2 1 3. Why does the first number change? Behind the 1 stands 3 2, the largest order these two can have. The tail is used up, like the 99 in 199.", orders({**line(1, "now"), (1, 0): "bad"}),
               ask("What comes after 2 3 1?", "3 1 2", ("3 2 1", "The tail behind the 3 should be as small as possible."), ("2 1 3", "That is smaller than 2 3 1."))),
              ("So the 1 has to grow, to the next larger number, 2. And behind it everything starts small again: 1 3. Like 199, which becomes 200: one digit grows, and the rest goes back to its minimum.",
               orders({**line(1, "out"), (2, 0): "good", (2, 1): "now", (2, 2): "now"})),
              label="The key insight"),
    notes={"cpp": "There is std::next_permutation in the library. This is how it works inside.", "java": "The tail is turned around with two indexes that walk towards each other.",
           "python": "nums[i + 1:] = ... replaces the tail inside the same list."},
    blocks={
        "dip": text("Find the dip", "From the right: skip everything that goes down. The first number that is smaller than its right neighbour is the dip.",
                    None, "The test is >=, not >. Equal neighbours cannot make the list larger either."),
        "partner": text("Find the partner", "The smallest number of the tail that is larger than the dip. The tail goes down, so it is the first one from the right."),
        "swap": text("Swap", "The place of the dip grows by as little as possible.", "The tail still goes down afterwards: the smaller number comes exactly where it fits."),
        "tail": text("Turn the tail around", "From going down to going up: the smallest order. Without a dip, i is -1, and the whole list is turned around.", None,
                     "Forgetting this step would give a larger list, but not the next one."),
        "io": text("Read the input", "Reads the list and prints the next order."),
    },
    frames={"dip": next_dip, "partner": next_partner, "swap": next_swap, "tail": next_tail},
    cases=[
        case("Example", "A tail of three numbers.", [1, 3, 5, 4, 2]),
        case("The last order", "There is no dip, so it starts again.", [3, 2, 1]),
        case("Equal numbers", "The partner must be really larger.", [1, 2, 2, 1]),
        case("Only the end", "The last two change places.", [1, 2, 3]),
    ])
