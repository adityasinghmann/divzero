"""Sorting that answers more than the order."""
from board import INF, ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names

# ═════════════════════════════════════════════════════════════════════════════
# Count Inversions
# ═════════════════════════════════════════════════════════════════════════════

def halves(v, tones=None, merged=None, **values):
    nums = v.nums
    n = len(nums)
    inside = {k: "a" if k < v.mid else "c" for k in range(v.low, v.high)} if hasattr(v, "mid") else {}
    line = [None] * n
    for j, x in enumerate(merged or []):
        line[v.low + j] = x
    return board(grid("nums", nums, "nums (blue: left half, orange: right half)", cols=range(n), tones={**{k: "out" for k in range(n) if k not in inside}, **inside, **(tones or {})}),
                 grid("merged", line, "merged", tones={k: "good" for k, x in enumerate(line) if x is not None}), inversions=memory["total"], **values)


def inv_open(e):
    v = e.a
    if v.low == 0 and v.high == len(v.nums) and not memory.get("busy") == v.nums:
        memory.clear()
        memory.update(total=0, busy=list(v.nums))
    return MERGE


def inv_small(e):
    v = e.a
    if e.returned and len(v.nums) == 1:
        return [("A single number is in order already, and it forms no pair: 0.", halves(v)), ("The answer is 0.", halves(v, answer=0))]
    return MERGE


def inv_halves(e):
    v = e.a
    m = (v.low + v.high) // 2
    v.mid = m
    left, right = v.nums[v.low:m], v.nums[m:v.high]
    first = "Cut the row in two" if v.high - v.low == len(v.nums) else "Cut this part in two"
    return f"{first}: {', '.join(map(str, left))} and {', '.join(map(str, right))}. " + ("Sort each half on its own, and count the inversions inside it. The rest comes afterwards." if v.high - v.low == len(v.nums) else "First each half on its own."), halves(v)


def inv_merge(e):
    v = e.a
    if hasattr(e.b, "merged"):
        return MERGE
    left, right = v.nums[v.low:v.mid], v.nums[v.mid:v.high]
    both = f"{', '.join(map(str, left))} and {', '.join(map(str, right))}"
    if len(left) == len(right) == 1:
        said = f"{both}: a single number is in order already."
    else:
        said = f"Both halves are in order now: {both}."
    first = not memory.get("merging")
    memory["merging"] = True
    return said + (" Merge them, and count the pairs in which the larger number stands in the left half." if first else " Merge them and count."), halves(v)


def spots(v, i, j):
    tones = {k: "out" for k in range(v.low, i)}
    tones.update({k: "out" for k in range(v.mid, j)})
    return tones


def inv_left(e):
    v, b = e.a, e.b
    if v.i == b.i:
        return MERGE
    x = v.nums[b.i]
    if b.j < v.high:
        said = f"{x} and {v.nums[b.j]}: the left one is " + ("smaller" if x < v.nums[b.j] else "equal, and equal ones are no inversion") + f". Take {x}. " + "It makes no pair with those still waiting on the right."
    else:
        said = f"The right half is used up, so take {x}. Its pairs were counted when the smaller ones moved past it."
    return said, halves(v, {**spots(v, v.i, v.j), b.i: "now"}, v.merged)


def inv_right(e):
    v, b = e.a, e.b
    if v.j == b.j:
        return MERGE
    x = v.nums[b.j]
    wait = v.nums[v.i:v.mid]
    if not wait:
        return f"The left half is used up, so take {x}. Nobody larger stands before it.", halves(v, {**spots(v, v.i, v.j), b.j: "now"}, v.merged)
    memory["total"] += len(wait)
    return (f"{wait[0]} and {x}: the right one is smaller. It stands behind {names(wait)}{', and all of them are larger' if len(wait) > 1 else ''}. " + ("That is 1 inversion." if len(wait) == 1 else f"Those are {len(wait)} inversions at once.") + f" Take {x}.", halves(v, {**spots(v, v.i, v.j), **{k: "bad" for k in range(v.i, v.mid)}, b.j: "now"}, v.merged),
            ask(f"Left: {', '.join(map(str, wait))} are waiting. From the right comes {x}. How many inversions is that?", len(wait), (1, "Behind the first one stand even larger ones."), (0, f"{wait[0]} is larger than {x} and stands before it.")) if len(wait) > 1 else None)


def inv_back(e):
    v = e.a
    whole = v.high - v.low == len(v.nums)
    part = f"The part is in order now: {', '.join(map(str, v.nums[v.low:v.high]))}."
    if whole:
        return f"Everything is in order, and on the way all inversions were counted: {e.result}.", halves(v, {k: "good" for k in range(len(v.nums))}, None, answer=e.result)
    again = memory.get("told")
    memory["told"] = True
    return part + ("" if again else " That does not lose anything: pairs with other parts depend only on who is in this part, not on the order."), halves(v, {k: "good" for k in range(v.low, v.high)})


def pairs(nums, tones, **values):
    return board(grid("s", nums, "nums", cols=range(len(nums)), tones=tones), **values)


explain(
    "Count Inversions", "board", "sort_and_count",
    plain="In how many pairs does the larger number stand before the smaller one?",
    slow="Comparing every pair: 5 billion comparisons for 100,000 numbers.",
    idea="Cut the row in two. The pairs inside each half are the same question again, only smaller. For the pairs across the middle it helps if both halves are sorted: when a number from the right is smaller than one on the left, it is also smaller than everything behind that one. So many pairs are counted with a single comparison.",
    recipe=dict(keep="The number of inversions, while merge sort does its work.", start="A single number has none.", step="Merge both halves. Whenever a number from the right is taken, add as many as are still waiting on the left.",
                why="Each pair lies either in the left half, or in the right half, or across the middle. All three kinds are counted, each exactly once.", answer="The three counts together."),
    time="O(n log n)", space="O(n)", legend={"now": "taken now", "a": "left half", "c": "right half", "bad": "larger, and still waiting", "good": "in order", "out": "not in this part, or taken"},
    why=intro("Count many at once.",
              ("2, 4, 1, 3, 5. The 2 and the 4 stand before the 1, the 4 stands before the 3. Three pairs are in the wrong order.", pairs([2, 4, 1, 3, 5], {0: "a", 1: "a", 2: "c", 3: "c"}, inversions=3)),
              ("Two sorted halves: 3, 6, 9 and 1, 4. The 1 is smaller than the 3. Then it is smaller than 6 and 9 as well! One look, three inversions.", pairs([3, 6, 9, 1, 4], {0: "bad", 1: "bad", 2: "bad", 3: "now"}, inversions="3 at once"),
               ask("Left wait 6 and 9, from the right comes 4. How many inversions?", 2, (1, "9 is larger than 4, too."), (3, "The 3 has been taken already, and it is smaller."))),
              ("And sorting a half does no harm: whether 3 or 6 comes first on the left, both stand before everything on the right.", pairs([6, 3, 9, 1, 4], {0: "a", 1: "a", 2: "a", 3: "c", 4: "c"})),
              label="The key insight"),
    notes={"cpp": "There can be almost 5 billion inversions, so they are counted with long long.", "java": "There can be almost 5 billion inversions, so they are counted with long.", "python": "The part is sorted in place, so the caller sees both halves in order."},
    blocks={
        "small": text("One number", "Nothing to sort, no pair."),
        "halves": text("Each half on its own", "Sorts it and counts the inversions inside."),
        "merge": text("Both halves are sorted", "i stands on the left half, j on the right one."),
        "left": text("The left one is not larger", "Take it. Equal numbers are no inversion, so the left one goes first."),
        "right": text("The right one is smaller", "It is smaller than everything still waiting on the left.", None, "Counting only 1 here would miss all pairs with those behind."),
        "back": text("Put the sorted part back", "The caller needs it in order."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"small>": inv_open, "small": inv_small, "halves>": inv_halves, "halves": lambda e: MERGE, "merge": inv_merge, "left": inv_left, "right": inv_right, "back": inv_back},
    cases=[
        case("Example", "Three pairs are in the wrong order.", [2, 4, 1, 3, 5]),
        case("Turned around", "Every pair is an inversion.", [4, 3, 2, 1]),
        case("Equal numbers", "Equal ones do not count.", [2, 2, 1]),
        case("One number", "There is no pair.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Largest Number
# ═════════════════════════════════════════════════════════════════════════════

def words(row, tones=None, pair=None, marks_=None, moves=None, **values):
    a, b = pair or (None, None)
    both = [[a, b, a + b], [b, a, b + a]] if pair else [[None] * 3, [None] * 3]
    return board(grid("w", row, "the numbers", tones=tones, moves=moves), grid("p", both, "which order is larger?", cols=["first", "second", "together"], tones=marks_), **values)


def big_open(e):
    v = e.a
    memory.clear()
    memory.update(row=list(v.words), done=False)
    return "Sorting by size does not help: 30 is larger than 3, but 330 is larger than 303. So compare two numbers in a different way: write them next to each other in both orders.", words(memory["row"])


def big_compare(e):
    a, b = e.a.a, e.a.b
    first = e.result < 0
    tones = {}
    row = memory["row"]
    for x in dict.fromkeys((a, b)):  # not a set: its order would differ from run to run
        tones[row.index(x)] = "now"
    if a == b:
        tones = {k: "now" for k, x in enumerate(row) if x == a}
        return f"{a} and {b} are equal, so the order does not matter.", words(row, tones, (a, b), {(0, 2): "a", (1, 2): "a"})
    if a + b == b + a:
        return f"{a}{b} and {b}{a} are the same, so the order does not matter.", words(row, tones, (a, b), {(0, 2): "a", (1, 2): "a"})
    win, lose = (a, b) if first else (b, a)
    return (f"{a} before {b} gives {a + b}, the other way round gives {b + a}. {max(a + b, b + a)} is larger, so {win} belongs before {lose}.", words(row, tones, (a, b), {(0 if first else 1, 2): "good", (1 if first else 0, 2): "out"}),
            ask(f"Which one should stand further in front, {a} or {b}?", f"{win}, because of {win}{lose}", (f"{lose}, because of {lose}{win}", f"{lose}{win} is smaller than {win}{lose}."), ("the larger number", "The size alone does not decide, see 3 and 30.")) if int(a) != int(b) else None)


def big_sort(e):
    v, before = e.a, memory["row"]
    after = list(v.words)
    free, moves = list(range(len(before))), {}
    for r, x in enumerate(after):
        k = next(k for k in free if before[k] == x)
        free.remove(k)
        moves[r] = k
    memory["row"] = after
    n = len(after)
    return (f"In this order, each number stands correctly before the next one: {', '.join(after)}." if n > 1 else "There is only one number, so there is nothing to compare."), words(after, {k: "good" for k in range(n)}, None, None, moves)


def big_zero(e):
    if not e.returned:
        return MERGE
    return "The first number is 0, so all of them are. Written next to each other, that would be many zeros, but the number is just 0.", words(memory["row"], {k: "bad" for k in range(len(memory["row"]))}, answer="0")


def big_join(e):
    return f"Write them next to each other: {e.result}.", words(memory["row"], {k: "good" for k in range(len(memory["row"]))}, answer=e.result)


def duel(a, b, tones, **values):
    return board(grid("p", [[a, b, a + b], [b, a, b + a]], None, cols=["first", "second", "together"], tones=tones), **values)


explain(
    "Largest Number", "board", ("largest", "before"),
    plain="Arrange the numbers so that, written next to each other, they form the largest possible number.",
    slow="Trying every order: for 20 numbers there are more than 2 quintillion.",
    idea="Look at only two neighbours, a and b. Which order is better? Simply try both: is ab larger or ba? Use this question to sort. If every pair of neighbours stands correctly, no exchange can make the number any larger.",
    recipe=dict(keep="The numbers as texts.", start="In any order.", step="Sort them with the question: is a followed by b larger than b followed by a?",
                why="The question never contradicts itself: if a belongs before b, and b before c, then a belongs before c. That is what sorting needs.", answer="All of them written next to each other, or 0 if the first one is 0."),
    time="O(n log n) comparisons", space="O(n)", legend={"now": "compared", "good": "larger, or in place", "out": "smaller", "a": "equal", "bad": "only zeros"},
    why=intro("Just try both orders.",
              ("9 before 5: obviously, for 95 is larger than 59. The first digit decides.", duel("9", "5", {(0, 2): "good", (1, 2): "out"})),
              ("But 3 and 30? As numbers, 30 is larger. Written next to each other, 330 beats 303. So the 3 belongs in front!", duel("3", "30", {(0, 2): "good", (1, 2): "out"})),
              ("And 3 and 34? 343 beats 334, so here the longer one goes first. No rule about size or length works. Trying both orders always does.", duel("3", "34", {(0, 2): "out", (1, 2): "good"}),
               ask("Which one belongs in front, 12 or 121?", "12, because of 12121", ("121, because of 12112", "12121 is larger than 12112."), ("it does not matter", "12121 and 12112 are different."))),
              label="The key insight"),
    notes={"cpp": "Both texts have the same length, so comparing them letter by letter is the same as comparing the numbers.", "java": "Both texts have the same length, so comparing them letter by letter is the same as comparing the numbers.", "python": "cmp_to_key turns a comparison of two into something that sort understands."},
    blocks={
        "compare": text("Try both orders", "a + b here means writing the texts one after the other."),
        "sort": text("Sort with this question", "Any sorting algorithm can use it."),
        "zero": text("Only zeros?", "If even the first one is 0, there is nothing larger.", None, "Without it, 0 and 0 would become 00."),
        "join": text("Write them next to each other", "The result can have up to 100,000 digits, so it is a text."),
        "io": text("Read the input", "Reads the numbers as texts."),
    },
    frames={"sort>": big_open, "compare": big_compare, "sort": big_sort, "zero": big_zero, "join": big_join},
    cases=[
        case("Example", "3, 30 and 34 are the difficult ones.", [3, 30, 34, 5, 9]),
        case("Two numbers", "210 is larger than 102.", [10, 2]),
        case("Only zeros", "The answer is a single 0.", [0, 0]),
        case("One number", "It is the answer.", [42]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Maximum Gap
# ═════════════════════════════════════════════════════════════════════════════

def pails(v, i=None, tones=None, on=None, **values):
    nums = v.nums
    count = memory["count"]
    show_ = lambda row, empty: [None if x == empty else x for x in row]
    least = show_(v.least, INF) if hasattr(v, "least") else [None] * count
    most = show_(v.most, -1) if hasattr(v, "most") else [None] * count
    return board(grid("nums", nums, "nums", cols=range(len(nums)), tones={**({k: "out" for k in range(i)} if i is not None else {}), **({i: "now"} if i is not None and i < len(nums) else {}), **(on or {})}),
                 grid("b", [least, most], "the buckets: only the smallest and the largest number of each", cols=memory["cols"], heads=["smallest", "largest"], tones=tones), **values)


def gap_start(e):
    v = e.a
    memory.clear()
    n, low, high = len(v.nums), min(v.nums), max(v.nums)
    width = max(1, (high - low) // (n - 1)) if high > low else 1
    count = (high - low) // width + 1
    cols = [f"{low + b * width}–{low + (b + 1) * width - 1}" if width > 1 else str(low + b * width) for b in range(count)]
    memory.update(count=count, cols=cols, i=-1)
    if e.returned:
        why = "There is only one number, so there are no neighbours." if n == 1 else "All numbers are equal, so there is no gap."
        return [(why, pails(v)), ("The answer is 0.", pails(v, answer=0))]
    return f"The smallest number is {low}, the largest one is {high}. Between them lie {n - 1} gaps, if you sort. Together they are {high - low}.", pails(v, None, None, {k: "a" for k, x in enumerate(v.nums) if x in (low, high)})


def gap_width(e):
    v = e.a
    if not hasattr(v, "count") or hasattr(e.b, "count"):
        return MERGE
    each = (v.high - v.low) / (v.n - 1)
    return (f"{v.high - v.low} shared among {plural(v.n - 1, 'gap')}: the largest gap is at least {each:.4g}. So make buckets that are {v.width} wide. Two numbers in the same bucket are less than {v.width} apart, so the largest gap can never lie INSIDE a bucket." if v.width > 1 else f"{v.high - v.low} shared among {plural(v.n - 1, 'gap')}. The buckets are 1 wide, so each holds a single value. The largest gap lies between two buckets."), pails(v)


def gap_drop(e):
    v = e.a
    memory["i"] += 1
    b = v.b
    x = v.x
    return f"{x} goes into bucket {b}: ({x} - {v.low}) / {v.width}" + (f" = {(x - v.low) / v.width:.3g}, rounded down {b}" if (x - v.low) % v.width else f" = {b}") + ". Remember only the smallest and the largest number there.", pails(v, memory["i"], {(0, b): "now", (1, b): "now"})


def gap_empty(e):
    v = e.a
    if not hasattr(v, "b") or v.most[v.b] >= 0 or memory.get("skip") == v.b:
        return MERGE
    memory["skip"] = v.b
    return f"Bucket {v.b} is empty. So the gap reaches over it.", pails(v, len(v.nums), {(0, v.b): "bad", (1, v.b): "bad"}, gap=v.gap)


def gap_gap(e):
    v, b = e.a, e.b
    k = v.b
    here = v.least[k]
    if k == 0:
        return f"Bucket 0 begins with the smallest number, {here}. Its largest number is {v.most[0]}: from there the first gap begins.", pails(v, len(v.nums), {(0, 0): "a", (1, 0): "now"}, gap=0)
    p = next(q for q in range(k - 1, -1, -1) if v.most[q] >= 0)
    d = here - b.before
    return (f"From the largest number before, {b.before}, to the smallest one here, {here}: {d}. " + ("A new record!" if d > b.gap else f"No larger than {b.gap}."), pails(v, len(v.nums), {(1, p): "a", (0, k): "now"}, gap=v.gap),
            ask(f"The last bucket ended with {b.before}, this one begins with {here} and ends with {v.most[k]}. How large is the gap?", d, (v.most[k] - b.before if v.most[k] != here else d + 1, "In sorted order, the smallest number of this bucket comes next."), (v.width, "That is the width of a bucket.")) if d != v.width else None)


def gap_done(e):
    return f"All buckets have been looked at. The largest gap is {e.result}.", pails(e.b, len(e.b.nums), None, None, answer=e.result)


def line(tones, buckets=None, marks_=None, **values):
    row = [1, 3, 6, 9]
    return board(grid("s", row, "in order", tones=tones), grid("b", buckets or [[None] * 4, [None] * 4], "buckets", heads=["smallest", "largest"], tones=marks_), **values)


explain(
    "Maximum Gap", "board", "maximum_gap",
    plain="If the numbers were sorted: how large is the largest difference between two neighbours?",
    slow="Sorting and then looking works in O(n log n). The question is whether it can be done without sorting.",
    idea="n numbers have n - 1 gaps, so the largest gap is at least the average one. Put the numbers into buckets that are no wider than this average. Then the largest gap never lies inside a bucket, only between two of them. So for each bucket, the smallest and the largest number are all we need.",
    recipe=dict(keep="For each bucket, its smallest and its largest number.", start="Empty buckets, as wide as the average gap.", step="Drop every number into its bucket. Then walk over the buckets: from the largest number of one to the smallest of the next.",
                why="Two numbers in the same bucket are closer together than the average gap. The largest gap is at least the average. So it must reach from one bucket into another.", answer="The largest of these distances."),
    time="O(n)", space="O(n)", legend={"now": "this number", "a": "read", "bad": "empty", "out": "done"},
    why=intro("The average helps.",
              ("1, 3, 6 and 9 in order. The gaps are 2, 3 and 3, together 8. The average is 8 / 3 = 2.67. The largest one can never be smaller than the average.", line({0: "a", 3: "a"}, average="8 / 3 = 2.67")),
              ("So buckets of width 2 are fine enough: 1–2, 3–4, 5–6, 7–8, 9. Two numbers in the same bucket differ by 1 at most. That is never the largest gap.", line({}, [[1, 3, 6, 9], [1, 3, 6, 9]])),
              ("Inside a bucket nobody has to sort. Only its smallest and its largest number can be the border of a large gap.", line({}, [[1, 3, 6, 9], [1, 3, 6, 9]], {(1, 1): "a", (0, 2): "now"}, gap="6 - 3 = 3"),
               ask("11 numbers from 0 to 100. How large is the largest gap at least?", 10, (100, "Only if there were two numbers."), (9, "10 gaps share 100."))),
              label="The key insight"),
    notes={"cpp": "There are at most about 2n buckets, because the width is rounded down.", "java": "There are at most about 2n buckets, because the width is rounded down.", "python": "There are at most about 2n buckets, because the width is rounded down."},
    blocks={
        "start": text("Smallest and largest", "If they are equal, there is no gap at all."),
        "width": text("How wide is a bucket?", "The average gap, rounded down, but at least 1."),
        "drop": text("Into the bucket", "One division tells which one. Only the smallest and the largest number are kept."),
        "empty": text("An empty bucket", "Nobody is in it, so the gap reaches over it."),
        "gap": text("From bucket to bucket", "From the largest number before to the smallest one here."),
        "done": text("The largest gap", "Every pair of neighbours across two buckets has been looked at."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"start": gap_start, "width": gap_width, "drop": gap_drop, "empty": gap_empty, "gap": gap_gap, "done": gap_done},
    cases=[
        case("Example", "Four numbers, and the largest gap is 3.", [3, 6, 9, 1]),
        case("An empty bucket", "The gap reaches over it.", [2, 20, 5, 4, 17, 18]),
        case("Equal numbers", "Nobody is apart from anybody.", [5, 5, 5]),
        case("One number", "There are no neighbours.", [10]),
    ])
