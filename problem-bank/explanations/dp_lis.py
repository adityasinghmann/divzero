"""Longest increasing subsequence, and a problem that hides one."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text


def ladder(tails, size):
    return list(tails) + [None] * (size - len(tails))


def one_longest(nums):
    """The positions of one longest strictly increasing subsequence."""
    best = []
    for i, x in enumerate(nums):
        chain = max((best[j] for j in range(i) if nums[j] < x), key=len, default=[])
        best.append(chain + [i])
    return max(best, key=len)


def place_question(x, tails, spot):
    options = [(f"replaces {t}", f"{t} is smaller than {x}, so {x} can stand behind it." if t < x else
                f"There is an earlier box that is also at least {x}.") for t in tails]
    options.append(("new box", f"{x} is not larger than {tails[-1]}, so it cannot extend the longest one.") if tails else ("new box", ""))
    right = options.pop(spot)[0]
    near = sorted(options, key=lambda o: abs(int(o[0].split()[1]) - x) if o[0] != "new box" else 0)[:2]
    return ask(f"Now comes {x}. What does it do to the boxes {', '.join(map(str, tails))}?", right, *near)


# ═════════════════════════════════════════════════════════════════════════════
# Longest Increasing Subsequence
# ═════════════════════════════════════════════════════════════════════════════

def lis(v, tails, num=None, tones=None, **extra):
    n = len(v.nums)
    return board(grid("nums", v.nums, "nums", cols=range(n), tones=num),
                 grid("tails", ladder(tails, n), "the smallest last number of an increasing pick, by length",
                      cols=range(1, n + 1), tones=tones), **extra)


class Reader:
    """The loop has no index, so the frames count the numbers themselves."""
    index = -1


def lis_start(e):
    Reader.index = -1
    return ("Box k will hold the smallest number that can end an increasing pick of length k. Nothing has been read yet.", lis(e.a, []))


def lis_loop(e):
    Reader.index += 1
    return MERGE


def lis_extend(e):
    v, i = e.a, Reader.index
    if len(v.tails) == len(e.b.tails):
        return MERGE
    k = len(v.tails)
    said = f"{v.x} is the first number: a pick of length 1 ends in {v.x}." if k == 1 else (
        f"{v.x} is larger than every box. Put it behind the pick of length {k - 1} that ends in {v.tails[-2]}: now there is one of length {k}.")
    links = [(("nums", i), ("tails", k - 1), "a")]
    return (said, lis(v, v.tails, {i: "a"}, {k - 1: "now"}, links=links, length=k), place_question(v.x, e.b.tails, k - 1) if k > 1 else None)


def lis_improve(e):
    v, i, k = e.a, Reader.index, e.a.spot
    old = e.b.tails[k]
    if old == v.x:
        said = f"{v.x} is already in box {k + 1}. Equal numbers do not count as increasing, so nothing changes."
    else:
        said = (f"{old} is the first box that is at least {v.x}. A pick of length {k + 1} can now end in {v.x} instead of {old}. No longer, but easier "
                "to continue.")
    return (said, lis(v, v.tails, {i: "a"}, {k: "now"}, links=[(("nums", i), ("tails", k), "a")], length=len(v.tails)),
            place_question(v.x, e.b.tails, k))


def lis_done(e):
    v = e.b
    pick = one_longest(v.nums)
    values = [v.nums[i] for i in pick]
    steps = [(f"{plural(e.result, 'box')[:-1] + 'es' if e.result != 1 else '1 box'} filled, so the longest increasing pick has length {e.result}.",
              lis(v, v.tails, {}, {k: "good" for k in range(e.result)}, answer=e.result))]
    same = values == list(v.tails)
    left = iter(v.nums)
    real = all(x in left for x in v.tails)  # do the boxes happen to be a pick themselves?
    steps.append((f"One such pick, in green: {', '.join(map(str, values))}. "
                  + ("Here the boxes show the same numbers, but that is luck: only their count is the answer."
                     if same else f"The boxes say {', '.join(map(str, v.tails))}: "
                     + ("another pick that works, but that is luck. Only their count is the answer." if real else
                        "in nums they do not even stand in this order. Only their count is the answer.")),
                  lis(v, v.tails, {i: "good" for i in pick}, {}, answer=e.result)))
    return steps


explain(
    "Longest Increasing Subsequence", "board", "longest_increasing",
    plain="Cross out some numbers so that the ones left get larger from left to right. How many can you keep at most?",
    slow="Checking for every number which earlier ones are smaller takes n² steps: 10 billion for 100,000 numbers. There is a faster way.",
    idea="An increasing pick is easier to continue if it ends in a small number. So for every length, remember only the smallest number such a pick can end "
         "in. Those numbers are always sorted, so binary search finds the right place for each new number.",
    recipe=dict(box="tails[k] is the smallest number that can end an increasing pick of length k+1.",
                choice="The new number goes behind the longest pick it fits, or makes an existing length end in something smaller.",
                start="No boxes: nothing has been picked.",
                order="Read nums from left to right, because a pick must keep that order.",
                answer="How many boxes were filled."),
    rule="x@a goes into the first box that is ≥ x@now , or into a new box",
    time="O(n log n)", space="O(n)",
    why=intro("Why a small last number is worth remembering.",
              ("Take 2, 8, 3, 5. After 2 and 8 there is a pick of length 2 that ends in 8.",
               board(grid("nums", [2, 8, 3, 5], "nums", cols=range(4), tones={0: "a", 1: "a"}))),
              ("Now comes 3. The pick 2, 3 has length 2 as well. Same length, but it ends in 3 instead of 8.",
               board(grid("nums", [2, 8, 3, 5], "nums", cols=range(4), tones={0: "b", 2: "b"}))),
              ("Then comes 5. It fits behind 3, but not behind 8. The smaller ending left the door open.",
               board(grid("nums", [2, 8, 3, 5], "nums", cols=range(4), tones={0: "good", 2: "good", 3: "good"}), length=3),
               ask("5 comes next. Behind which pick does it fit?", "2, 3", ("2, 8", "8 is larger than 5, so the numbers would go down."))),
              ("So for each length only one thing matters: the smallest possible last number. That is what the boxes store.",
               board(grid("nums", [2, 8, 3, 5], "nums", cols=range(4), tones={0: "good", 2: "good", 3: "good"}), length_1="2", length_2="3", length_3="5")),
              label="The key insight"),
    notes={"cpp": "lower_bound returns the first position whose value is not smaller than x.",
           "java": "binarySearch returns -(position) - 1 when x is not found, which is turned back into the position.",
           "python": "bisect_left returns the first position whose value is not smaller than x."},
    blocks={
        "start": text("No picks yet", "tails is empty."),
        "loop": text("Read one number", "Goes through nums from left to right."),
        "find": text("Find its box", "Binary search for the first box that holds x or something larger.",
                     "All boxes before it end in something smaller than x, so x may stand behind any of them. The last of those is the longest.",
                     "Searching for the first box larger than x (upper bound) would let equal numbers follow each other."),
        "extend": text("Longer than ever", "Every box is smaller than x, so x extends the longest pick. A new box appears."),
        "improve": text("Same length, better ending", "x replaces the number in that box.",
                        "A pick of that length now ends in x, which is smaller. Any number that fitted behind the old one also fits behind x.",
                        "It looks as if old picks were destroyed. They are not needed: only the length counts."),
        "done": text("Count the boxes", "Returns how many lengths were reached.", None,
                     "The boxes are not an increasing pick themselves. Their numbers may come from different picks."),
        "io": text("Read the input", "Reads the numbers and prints the length."),
    },
    frames={
        "start": lis_start,
        "loop": lis_loop,
        "find": lambda e: MERGE,
        "extend": lis_extend,
        "improve": lis_improve,
        "done": lis_done,
    },
    cases=[
        case("Example", "Watch 3 replace 5: nothing gets longer, but the ending gets better.", [10, 9, 2, 5, 3, 7, 101, 18]),
        case("The boxes are not a pick", "At the end the boxes hold 1, 5, 6, although 1 came last.", [4, 5, 6, 1]),
        case("All equal", "Strictly increasing means equal numbers do not count.", [7, 7, 7]),
        case("Falling", "Every number replaces the one before: length 1.", [5, 4, 2]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Russian Doll Envelopes
# ═════════════════════════════════════════════════════════════════════════════

def dolls(envelopes, tails, tones=None, boxes=None, **extra):
    n = len(envelopes)
    both = {(r, c): t for c, t in (tones or {}).items() for r in (0, 1)}
    return board(grid("env", [[w for w, _ in envelopes], [h for _, h in envelopes]], "envelopes", heads=["width", "height"], tones=both),
                 grid("tails", ladder(tails, n), "the smallest last height, by number of nested envelopes", cols=range(1, n + 1), tones=boxes), **extra)


def dolls_sort(e):
    after = e.a.envelopes
    ties = {c: "b" for c, (w, _) in enumerate(after) if sum(x == w for x, _ in after) > 1}
    steps = [("The envelopes as given. Both width and height must be smaller to fit inside.", dolls(e.b.envelopes, [])),
             ("Sort by width. From left to right the width can now only grow, so only the heights still have to be checked.", dolls(after, []))]
    if ties:
        steps.append(("Look at equal widths (pink): the taller one comes first. They cannot fit into each other, and falling heights make sure they are "
                      "never both picked.", dolls(after, [], ties),
                      ask("Two envelopes have the same width. Which one should come first?", "the taller one",
                          ("the shorter one", "Then its height and the taller height would look like an increasing pair, although equal widths do not nest."))))
    return steps


def dolls_loop(e):
    Reader.index += 1
    return MERGE


def dolls_start(e):
    Reader.index = -1
    return MERGE


def dolls_extend(e):
    v, i = e.a, Reader.index
    if len(v.tails) == len(e.b.tails):
        return MERGE
    k = len(v.tails)
    said = f"The first envelope, height {v.h}: one envelope alone." if k == 1 else (
        f"Height {v.h} is larger than every box, so this envelope goes around the best stack so far. Now {k} are nested.")
    return (said, dolls(v.envelopes, v.tails, {i: "a"}, {k - 1: "now"}, links=[(("env", 1, i), ("tails", k - 1), "a")], nested=k),
            place_question(v.h, e.b.tails, k - 1) if k > 1 else None)


def dolls_improve(e):
    v, i, k = e.a, Reader.index, e.a.spot
    old = e.b.tails[k]
    said = (f"Height {v.h} is already in box {k + 1}. Equal heights do not nest, so nothing changes." if old == v.h else
            f"A stack of {k + 1} can end in height {v.h} instead of {old}. Not larger, but the next envelope has an easier time.")
    return (said, dolls(v.envelopes, v.tails, {i: "a"}, {k: "now"}, links=[(("env", 1, i), ("tails", k), "a")], nested=len(v.tails)),
            place_question(v.h, e.b.tails, k))


def dolls_done(e):
    v = e.b
    pick = one_longest([h for _, h in v.envelopes])
    chain = " inside ".join(f"{w}×{h}" for w, h in (v.envelopes[i] for i in pick))
    return (f"{e.result} box{'es' if e.result != 1 else ''} filled, so at most {plural(e.result, 'envelope')} can be nested: {chain}.",
            dolls(v.envelopes, v.tails, {i: "good" for i in pick}, {k: "good" for k in range(e.result)}, answer=e.result))


explain(
    "Russian Doll Envelopes", "board", "nested",
    plain="Envelopes have a width and a height. One fits into another if it is smaller in both. How many can you put one inside the next, like Russian dolls?",
    slow="Comparing every envelope with every other one takes n² steps: 10 billion for 100,000 envelopes.",
    idea="Two conditions at once are hard, so make one of them disappear. Sort by width, and the widths take care of themselves. What remains is the longest "
         "increasing pick of the heights, a problem you already know.",
    recipe=dict(box="tails[k] is the smallest height that can end a stack of k+1 envelopes.",
                choice="The next envelope goes around the largest stack it fits, or makes a stack of the same size end in a smaller height.",
                start="No stacks.",
                order="By width. For equal widths, the taller envelope first.",
                answer="How many boxes were filled."),
    rule="height@a goes into the first box that is ≥ height@now , or into a new box",
    time="O(n log n)", space="O(n)",
    why=intro("Why equal widths need special care.",
              ("Three envelopes: 5×4, 6×5 and 6×7. The last two have the same width, so they do not fit into each other. The best is 2.",
               board(grid("env", [[5, 6, 6], [4, 5, 7]], "sorted by width, then by height", heads=["width", "height"]))),
              ("But read the heights from left to right: 4, 5, 7. That is an increasing pick of length 3. Wrong!",
               board(grid("env", [[5, 6, 6], [4, 5, 7]], "sorted by width, then by height", heads=["width", "height"],
                          tones={(1, 0): "bad", (1, 1): "bad", (1, 2): "bad"}), heights_say=3, truth=2)),
              ("Turn the equal widths around, tallest first: 4, 7, 5. Now 7 and 5 go down, so at most one of them can be picked. The length is 2.",
               board(grid("env", [[5, 6, 6], [4, 7, 5]], "sorted by width, then by height", heads=["width", "height"],
                          tones={(1, 0): "good", (1, 1): "good"}), heights_say=2, truth=2),
               ask("With the heights 4, 7, 5, how long is the longest increasing pick?", 2, (3, "7 to 5 goes down. Only one of the two can be used."))),
              label="The trick"),
    notes={"cpp": "The comparison sorts by width, and for equal widths by falling height.",
           "java": "Subtracting is safe in this comparison because all sizes are between 1 and 100000.",
           "python": "The key (width, -height) sorts by width and, for equal widths, by falling height."},
    blocks={
        "sort": text("Sort the widths away", "By width, smallest first. For equal widths, the tallest first.",
                     "After sorting, any later envelope is at least as wide. The falling heights rule out pairs with equal widths.",
                     "Sorting equal widths by rising height counts envelopes that do not fit into each other."),
        "start": text("No stacks yet", "tails is empty."),
        "loop": text("One envelope at a time", "Only its height matters now."),
        "find": text("Find its box", "Binary search for the first box that holds this height or something larger.",
                     "Everything before that box is smaller, so the envelope fits around those stacks."),
        "extend": text("A larger stack", "The height beats every box, so the largest stack grows by one."),
        "improve": text("A better ending", "The same number of envelopes, but the outermost one is less tall."),
        "done": text("Count the boxes", "Returns the size of the largest stack."),
        "io": text("Read the input", "Reads the envelopes and prints how many can be nested."),
    },
    frames={
        "sort": dolls_sort,
        "start": dolls_start,
        "loop": dolls_loop,
        "find": lambda e: MERGE,
        "extend": dolls_extend,
        "improve": dolls_improve,
        "done": dolls_done,
    },
    cases=[
        case("Example", "Two envelopes of width 6: at most one of them can be used.", [(5, 4), (6, 4), (6, 7), (2, 3)]),
        case("Equal envelopes", "Equal sizes do not fit into each other.", [(3, 3), (3, 3), (4, 5)]),
        case("Wide but low", "A wider envelope with a smaller height breaks the chain.", [(1, 9), (2, 2), (3, 4), (8, 3), (9, 6)]),
    ])
