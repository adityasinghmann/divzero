"""Binary search on a sorted row, and on rows that are sorted in some other sense."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, opening
from search_draw import left_over, row


def ask_half(e, x, target, why_left, why_right, go_right):
    """Which half can go? Asked before the borders move."""
    return ask(f"The middle is {x}, and we look for {target}. Where can {target} still be?", "to the right" if go_right else "to the left",
               ("to the left" if go_right else "to the right", why_left if go_right else why_right))


PLAYERS = [4, 9, 13, 18, 22, 27, 31, 36, 40, 45, 51, 58, 64]

# ═════════════════════════════════════════════════════════════════════════════
# Binary Search
# ═════════════════════════════════════════════════════════════════════════════

def bs_start(e):
    v = e.a
    where = f"can be anywhere from place {v.lo} to place {v.hi}" if v.hi else "can only be at place 0"
    return (f"{v.target} {where}. lo and hi are the borders of what is still possible.", board(*row(v.nums, v.lo, v.hi), looking_for=v.target))


def bs_middle(e):
    v = e.a
    x = v.nums[v.mid]
    if e.returned:
        return (f"Look into the middle: place ({v.lo} + {v.hi}) / 2 = {v.mid} holds {x}. Found! The answer is place {v.mid}.",
                board(*row(v.nums, v.lo, v.hi, v.mid, {v.mid: "good"}), looking_for=v.target, answer=e.result))
    half = "" if (v.lo + v.hi) % 2 == 0 else ", rounded down"
    return (f"Look into the middle: place ({v.lo} + {v.hi}) / 2 = {v.mid}{half}. There is {x}, not {v.target}.", board(*row(v.nums, v.lo, v.hi, v.mid), looking_for=v.target),
            ask(f"lo is {v.lo} and hi is {v.hi}. Which place do we look at?", f"place {v.mid}", (f"place {v.lo}", "That would rule out only one number at a time."), (f"place {v.hi + 1 if v.hi == v.mid else v.hi}", "The middle rules out half, whatever happens.")) if v.lo < v.hi else None)


def bs_cut(e):
    v = e.a
    x, t = v.nums[v.mid], v.target
    right = x < t
    gone = v.mid - e.b.lo + 1 if right else e.b.hi - v.mid + 1
    left = left_over(v.lo, v.hi)
    said = (f"{x} is smaller than {t}. The row is sorted, so everything to its left is smaller too. All of that can go: lo jumps to {v.lo}." if right
            else f"{x} is larger than {t}. The row is sorted, so everything to its right is larger too. All of that can go: hi jumps to {v.hi}.")
    return (f"{said} {plural(gone, 'number')} gone at once, {left} left.", board(*row(v.nums, v.lo, v.hi), looking_for=t),
            ask_half(e, x, t, f"Everything to the left is even smaller than {x}.", f"Everything to the right is even larger than {x}.", right))


explain(
    "Binary Search", "board", "search",
    plain="The numbers are sorted. Where does this one stand?",
    slow="Going from left to right: up to 100,000 looks.",
    idea="Look into the middle. The row is sorted, so one look tells in which half the number must be. The other half can go. After 17 looks, even 100,000 numbers are down to a single one.",
    recipe=dict(keep="Two borders, lo and hi. The number is between them, or nowhere.", start="lo is the first place, hi the last.", step="Look at the middle. Too small: lo goes behind it. Too large: hi goes before it.",
                why="Only places are ruled out that cannot hold the number. So as long as it exists, it is between lo and hi.", answer="The middle, once it is the number. If lo passes hi, the number is not there."),
    time="O(log n)", space="O(1)", legend={"now": "the middle", "out": "ruled out", "good": "found"},
    why=intro("How far a few looks get you.",
              ("13 numbers. Find 45 without looking at each of them. They are sorted: that is a lot of information!", board(*row(PLAYERS, 0, 12, look="cells", title="13 sorted numbers"))),
              ("One look into the middle: 31. Now you know something about ALL numbers to the left of it: they are smaller than 31, so none of them is 45. 7 numbers are gone with one look.",
               board(*row(PLAYERS, 7, 12, 6, title="13 sorted numbers")), ask("The middle one is 31, and you look for 45. How many of the 13 numbers can you forget?", 7, (1, "Everything to the left of 31 is smaller than 45, too."), (6, "31 itself can go as well."))),
              ("The next look: 45 or 51? The middle of 7 to 12 is place 9, and that is 45. Two looks.", board(*row(PLAYERS, 7, 12, 9, {9: "good"}, title="13 sorted numbers"))),
              ("Each look halves what is left: 100,000, 50,000, 25,000 ... after 17 looks one number remains. For a billion numbers it takes 30 looks, for two billion only 31.",
               board(*row(PLAYERS, 9, 9, None, {9: "good"}, title="13 sorted numbers"), one_million="20 looks", one_billion="30 looks")),
              label="The key insight"),
    notes={"cpp": "nums.size() is unsigned. Without (int), an empty list would give a huge number instead of -1.",
           "java": "lo + hi stays far below 2^31 here. For longer arrays, lo + (hi - lo) / 2 avoids an overflow.",
           "python": "// divides and rounds down, so mid is a whole number."},
    blocks={
        "start": text("Everything is possible", "lo and hi enclose the places where the number can still be. The loop runs as long as there is at least one.", None,
                      "With < instead of <=, the last remaining place would never be looked at."),
        "middle": text("Look into the middle", "If it is the number, we are done.", "The middle is the best place to look: whatever it shows, at least half can go."),
        "cut": text("Throw half away", "Too small: the number can only be further right. Too large: only further left.", None,
                    "With lo = mid instead of mid + 1, two remaining places would repeat forever."),
        "done": text("Nothing left", "lo has passed hi. No place is possible any more, so the number is not there."),
        "io": text("Read the input", "Reads the sorted numbers and the number to look for."),
    },
    frames={"start": opening("lo")(bs_start), "middle": bs_middle, "cut": bs_cut,
            "done": lambda e: (f"lo has passed hi: there is no place left where {e.b.target} could be. It is not in the list, so the answer is -1.", board(*row(e.b.nums, e.b.lo, e.b.hi), looking_for=e.b.target, answer=-1))},
    cases=[
        case("Example", "Found with the second look.", [-1, 0, 3, 5, 9, 12], 9),
        case("Not there", "The borders pass each other.", [-1, 0, 3, 5, 9, 12], 2),
        case("13 numbers", "The last possible look finds it.", PLAYERS, 18),
        case("One number", "It is the right one.", [7], 7),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# First and Last Position in a Sorted Array
# ═════════════════════════════════════════════════════════════════════════════

def border_row(nums, lo, hi, mid=None, tones=None):
    """Here hi stands one place behind the last possible one."""
    n = len(nums)
    base = {**{k: "out" for k in range(n) if not lo <= k < hi}, **({mid: "now"} if mid is not None else {}), **(tones or {})}
    cells, under = row(nums, lo, hi, mid, extra=1, lines=("lo", "hi"))
    cells["tones"] = {(0, k): t for k, t in base.items()}
    return [cells, under]


def fl_open(e):
    memory.clear()
    memory.update(nums=e.a.nums, target=e.a.target)
    return (f"Two questions with one tool. First question: at which place does the first number stand that is {e.a.target} or more?", board(*border_row(e.a.nums, 0, len(e.a.nums)), looking_for=e.a.target))


def fl_last(e):
    t = memory["target"]
    return (f"Second question: at which place does the first number stand that is {t + 1} or more? That is the first place BEHIND all {t}s.", board(*border_row(memory["nums"], 0, len(memory["nums"])), looking_for=t + 1, first=e.a.first),
            ask(f"How do we find the end of the {t}s with the same tool?", f"look for {t + 1}, go one back", (f"look for {t} again", f"That finds the first {t} once more."), (f"look for {t - 1}, go one forward", f"That finds where the {t - 1}s begin.")))


def fl_middle(e):
    v = e.a
    x, right = v.nums[v.mid], v.lo != e.b.lo
    said = (f"Place {v.mid}: {x} is smaller than {v.x}. So it is too early, like everything before it. lo goes to {v.lo}." if right
            else f"Place {v.mid}: {x} is {v.x} or more. It could be the first one, or an earlier one is. Keep it: hi goes to {v.mid}.")
    return (said, board(*border_row(v.nums, v.lo, v.hi, None, {v.mid: "now"}), looking_for=v.x),
            ask(f"We look for the first number that is {v.x} or more. The middle is {x}. What happens to place {v.mid}?", "ruled out" if right else "still possible",
                ("still possible", f"{x} is smaller than {v.x}, so it cannot be it.") if right else ("ruled out", f"{x} is large enough. It may be the first one.")))


def fl_border(e):
    v = e.b
    where = f"place {v.lo}, there is {v.nums[v.lo]}" if v.lo < len(v.nums) else f"place {v.lo}, behind the last number"
    return (f"lo and hi meet: {where}. Everything before it is smaller than {v.x}, and from here on everything is {v.x} or more.", board(*border_row(v.nums, v.lo, v.hi, None, {v.lo: "good"} if v.lo < len(v.nums) else {}), looking_for=v.x, border=v.lo))


def fl_missing(e):
    t, nums, first = memory["target"], memory["nums"], e.a.first
    if not e.returned:
        return f"Place {first} really holds {t}, so {t} is in the list. The first question is answered: {first}.", board(*border_row(nums, first, first, None, {first: "good"}), looking_for=t, first=first)
    there = f"There is {nums[first]}, not {t}." if first < len(nums) else f"There is nothing: all numbers are smaller than {t}."
    return f"Would place {first} hold {t}? {there} So {t} is not in the list: -1 -1.", board(*border_row(nums, first, first, None, {first: "bad"} if first < len(nums) else {}), looking_for=t, answer="-1 -1")


def fl_done(e):
    if not e.returned:
        return MERGE
    a, b = e.result
    return (f"The {memory['target'] + 1}s would begin at place {b + 1}. One place before that stands the last {memory['target']}: place {b}. The answer is {a} {b}.",
            board(*border_row(memory["nums"], b + 1, b + 1, None, {k: "good" for k in range(a, b + 1)}), looking_for=memory["target"], answer=f"{a} {b}"))


explain(
    "First and Last Position in a Sorted Array", "board", ("positions", "first_at_least"),
    plain="A sorted list may contain a number several times. At which place does it begin, and at which does it end?",
    slow="Finding one of them and then walking left and right: if all 100,000 numbers are equal, that is 100,000 steps.",
    idea="Do not look for the number, look for a border: the first place where the number is x OR MORE. With x = target you get the beginning. With x = target + 1 you get the place right behind the end.",
    recipe=dict(keep="lo and hi. Everything before lo is too small. From hi on, everything is large enough.", start="lo is the first place, hi one place behind the last.",
                step="Middle too small: lo goes behind it. Otherwise hi goes TO it, because it may be the first one.", why="When lo and hi meet, there is nothing unknown between \"too small\" and \"large enough\".", answer="The border for target, and the border for target + 1, minus 1."),
    time="O(log n)", space="O(1)", legend={"now": "the middle", "out": "known", "good": "the answer", "bad": "not the number", "a": "x or more", "b": "smaller than x"},
    why=intro("A border instead of a number.",
              ("Where does 8 begin? An ordinary binary search finds some 8, but which one? With many equal numbers, that tells almost nothing.", board(grid("n", [5, 7, 7, 8, 8, 8, 10], "nums", cols=range(7), tones={4: "now"}), grid("q", [None] * 7, "large enough?"))),
              ("So ask a different question at every place: is this number large enough, 8 or more? The answers are F F F and then T T T T. Never mixed, because the list is sorted.",
               board(grid("n", [5, 7, 7, 8, 8, 8, 10], "nums", cols=range(7)), grid("q", [False] * 3 + [True] * 4, "large enough?", tones={k: "b" if k < 3 else "a" for k in range(7)}))),
              ("Now there is exactly one interesting place: the border between F and T. A look into the middle tells on which side of the border you are.",
               board(grid("n", [5, 7, 7, 8, 8, 8, 10], "nums", cols=range(7), tones={3: "good"}), grid("q", [False] * 3 + [True] * 4, "large enough?", tones={k: "b" if k < 3 else "a" for k in range(7)}), border=3)),
              ("And the end? Now it means 9 or more. The border is at place 6, right behind the last 8. So the 8s stand from 3 to 5.",
               board(grid("n", [5, 7, 7, 8, 8, 8, 10], "nums", cols=range(7), tones={3: "good", 4: "good", 5: "good"}), grid("q", [False] * 6 + [True], "large enough?", tones={k: "b" if k < 6 else "a" for k in range(7)}), border=6),
               ask("The first number that is 9 or more stands at place 6. Where is the last 8?", "place 5", ("place 6", "There stands a number that is 9 or more."), ("place 7", "It is before the border, not behind it."))),
              label="The key insight"),
    notes={"cpp": "std::lower_bound does the same as firstAtLeast.", "java": "Arrays.binarySearch finds any of several equal numbers, so it does not help here.",
           "python": "bisect_left from the module bisect does the same as first_at_least."},
    blocks={
        "first": text("First question", "Where does the first number stand that is target or more?"),
        "start": text("Everything is possible", "hi stands one place BEHIND the last one, because the border may be there: when all numbers are too small."),
        "middle": text("Which side of the border?", "Too small: the border is behind the middle. Large enough: the border is here or earlier.", "hi goes TO the middle, not before it, because the middle itself may be the answer."),
        "border": text("The border", "lo and hi have met. This is the first place that is large enough."),
        "missing": text("Is it really there?", "The border exists for every number. So check whether the number itself stands there.", None, "Without this check, a missing number would get a wrong position."),
        "last": text("Second question", "The border for target + 1 lies right behind the last target. One step back is the end."),
        "io": text("Read the input", "Reads the sorted numbers and the number to look for."),
    },
    frames={"first>": fl_open, "first": lambda e: MERGE, "start": lambda e: MERGE, "middle": fl_middle, "border": fl_border, "missing": fl_missing, "last>": fl_last, "last": fl_done},
    cases=[
        case("Example", "Two 8s side by side.", [5, 7, 7, 8, 8, 10], 8),
        case("Not there", "The border exists, the number does not.", [5, 7, 7, 8, 8, 10], 6),
        case("All equal", "Both borders are at the ends.", [2, 2, 2, 2], 2),
        case("Too large", "The border lies behind the last number.", [1, 3], 4),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Search in Rotated Sorted Array
# ═════════════════════════════════════════════════════════════════════════════

def rot(v, lo, hi, mid=None, tones=None, **values):
    return board(*row(v.nums, lo, hi, mid, tones, look="bars", title="nums, drawn as bars"), looking_for=v.target, **values)


def rot_middle(e):
    v = e.a
    x = v.nums[v.mid]
    if e.returned:
        return f"The middle of {v.lo} and {v.hi} is place {v.mid}, and there is {x}. Found!", rot(v, v.lo, v.hi, v.mid, {v.mid: "good"}, answer=e.result)
    return f"The middle of {v.lo} and {v.hi} is place {v.mid}. There is {x}, not {v.target}." + (" Which half can go? That is not obvious here, because the row has a break somewhere." if v.lo == 0 and v.hi == len(v.nums) - 1 else ""), rot(v, v.lo, v.hi, v.mid)


def rot_side(e):
    v = e.a
    a, m = v.nums[v.lo], v.nums[v.mid]
    left = a <= m
    part = range(v.lo, v.mid + 1) if left else range(v.mid, v.hi + 1)
    if v.lo == v.mid:
        said = f"lo and mid are the same place. A piece with one number is sorted, so the left side is in order."
    elif left:
        said = f"Compare the ends: {a} at lo is smaller than {m} in the middle. So nothing breaks between them: the left side is sorted."
    else:
        said = f"Compare the ends: {a} at lo is LARGER than {m} in the middle. So the break is on the left, and the right side is sorted."
    return (said, rot(v, v.lo, v.hi, v.mid, {**{k: "a" for k in part}, v.mid: "now"}),
            ask(f"The first number is {a}, the middle one is {m}. Which side is certainly sorted?", "the left one" if left else "the right one",
                ("the right one" if left else "the left one", f"{a} is {'smaller' if left else 'larger'} than {m}. If the row went up all the way from {a} to {m}, that {'would be so' if left else 'could not be'}."), ("both", "One side can still contain the break.")) if v.lo != v.mid else None)


def rot_cut(e):
    v, b = e.a, e.b
    if v.lo == b.lo and v.hi == b.hi:
        return MERGE
    t = v.target
    left = b.nums[b.lo] <= b.nums[b.mid]
    low, high = (b.nums[b.lo], b.nums[b.mid]) if left else (b.nums[b.mid], b.nums[b.hi])
    inside = (v.hi < b.hi) if left else (v.lo > b.lo)
    place = f"between {low} and {high}"
    if low == high:
        said = f"The sorted side is only the {low}, and that is not {t}. So it can go."
    elif inside:
        said = f"The sorted side holds the values {place}. {t} is in this range, so if it exists, it is there. The other side can go."
    else:
        said = f"The sorted side holds the values {place}. {t} is not in this range, so it cannot be there. This side can go."
    return (f"{said} {left_over(v.lo, v.hi)} left.", rot(v, v.lo, v.hi),
            ask(f"The sorted side holds the values {place}. We look for {t}. Which side stays?", "the sorted side" if inside else "the other side",
                ("the other side", f"{t} lies {place}, so it must be in the sorted side.") if inside else ("the sorted side", f"{t} does not lie {place}.")) if low != high else None)


ROT = [30, 40, 50, 60, 70, 10, 20]


def bars(tones=None, nums=ROT, **values):
    return board(grid("b", nums, "a rotated row, drawn as bars", cols=range(len(nums)), tones=tones, look="bars"), **values)


explain(
    "Search in Rotated Sorted Array", "board", "search",
    plain="A sorted row was cut somewhere, and the front part was put behind the back part. Where does a certain number stand?",
    slow="Looking at every number: up to 100,000 looks, although the row is almost sorted.",
    idea="The row has only one break. So wherever the middle is, at least one of its two sides is in perfect order. For that side, its two ends tell at once whether the number can be in it. If yes, go there. If not, go to the other side.",
    recipe=dict(keep="Two borders, lo and hi. The number is between them, or nowhere.", start="lo is the first place, hi the last.", step="Look at the middle. Find the sorted side. Is the number between its ends? Go there, otherwise to the other side.",
                why="A sorted side holds exactly the values between its ends. So one comparison with both ends decides, and half is gone.", answer="The middle, once it is the number. If lo passes hi, -1."),
    time="O(log n)", space="O(1)", legend={"now": "the middle", "a": "the sorted side", "out": "ruled out", "good": "found", "bad": "the break", "b": "the other part"},
    why=intro("One side is always in order.",
              ("A sorted row, 10 to 70, was cut before the 30, and the pieces were swapped. Now there are two rising parts with one break between them.", bars({5: "bad", 6: "b", **{k: "a" for k in range(5)}})),
              ("The usual trick fails: the middle is 60, and we look for 20. \"20 is smaller, go left\" would be wrong here. The 20 is on the right!", bars({3: "now", 6: "good"}, looking_for=20)),
              ("But look at the left side, from 30 to 60. 30 is smaller than 60, so there is no break in between: this side is sorted, and holds only values from 30 to 60.", bars({**{k: "a" for k in range(3)}, 3: "now"}, looking_for=20)),
              ("20 is not between 30 and 60. So it is certainly not on the left. The whole left side can go, although the row is broken.", bars({**{k: "out" for k in range(4)}, 6: "good"}, looking_for=20),
               ask("The sorted side goes from 30 to 60. You look for 40. Which side?", "the sorted side", ("the other side", "40 lies between 30 and 60, so it has to be there."))),
              label="The key insight"),
    notes={"cpp": "nums[lo] <= nums[mid] needs the =, because with two places left, lo and mid are the same.", "java": "nums[lo] <= nums[mid] needs the =, because with two places left, lo and mid are the same.",
           "python": "nums[lo] <= target < nums[mid] is a real chain in Python: both comparisons must hold."},
    blocks={
        "start": text("Everything is possible", "lo and hi enclose the places where the number can still be."),
        "middle": text("Look into the middle", "If it is the number, we are done."),
        "side": text("Which side is sorted?", "If the first number is not larger than the middle one, the left side has no break. Otherwise the break is there, and the right side has none.", "There is only one break, so it cannot be on both sides."),
        "left": text("The left side is sorted", "Is the number between its two ends? Then stay on the left. Otherwise go to the right."),
        "right": text("The right side is sorted", "Is the number between its two ends? Then go to the right. Otherwise stay on the left."),
        "done": text("Nothing left", "No place is possible any more. The number is not there."),
        "io": text("Read the input", "Reads the row and the number to look for."),
    },
    frames={"start": opening("lo")(lambda e: (f"We look for {e.a.target}. The row rises, breaks once, and rises again. We do not know where the break is, and we do not need to.", rot(e.a, e.a.lo, e.a.hi))),
            "middle": rot_middle, "side": rot_side, "left": rot_cut, "right": rot_cut,
            "done": lambda e: (f"lo has passed hi. No place is left, so {e.b.target} is not in the row: -1.", rot(e.b, e.b.lo, e.b.hi, answer=-1))},
    cases=[
        case("Example", "The number is behind the break.", [4, 5, 6, 7, 0, 1, 2], 0),
        case("The right side is sorted", "The middle stands behind the break.", [60, 70, 10, 20, 30, 40, 50], 70),
        case("Not there", "Until nothing is left.", [4, 5, 6, 7, 0, 1, 2], 3),
        case("Two numbers", "lo and mid are the same place.", [3, 1], 1),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Find Minimum in Rotated Sorted Array
# ═════════════════════════════════════════════════════════════════════════════

def low(v, lo, hi, mid=None, tones=None, **values):
    return board(*row(v.nums, lo, hi, mid, tones, look="bars", title="nums, drawn as bars"), **values)


def low_cut(e):
    v = e.a
    m, h = v.nums[v.mid], e.b.nums[e.b.hi]
    right = m > h
    if right:
        said = f"{m} in the middle is larger than {h} at hi. So the row falls somewhere between them, and the smallest number is there. {m} itself is not it: lo goes to {v.lo}."
    else:
        said = f"{m} in the middle is smaller than {h} at hi. So the right side only goes up from {m}, and nothing in it is smaller. {m} itself may be the smallest: hi goes TO {v.mid}."
    return (said, low(v, v.lo, v.hi, None, {v.mid: "now"} if not right else {}),
            ask(f"The middle is {m}, the last possible number is {h}. Where is the smallest number?", "right of the middle" if right else "at the middle or left of it",
                ("at the middle or left of it", f"From {m} to {h} the row goes down, so the break is on the right.") if right else ("right of the middle", f"From {m} to {h} the row only goes up.")))


explain(
    "Find Minimum in Rotated Sorted Array", "board", "smallest",
    plain="A sorted row was cut somewhere, and the front part was put behind the back part. What is the smallest number?",
    slow="Looking at every number: up to 100,000 looks.",
    idea="The smallest number stands right behind the break. Compare the middle with the LAST number: if the middle is larger, the row must fall between them, so the break is on the right. Otherwise it is at the middle or to its left.",
    recipe=dict(keep="Two borders, lo and hi. The smallest number is always between them.", start="lo is the first place, hi the last.", step="Middle larger than the number at hi: lo goes behind the middle. Otherwise hi goes TO the middle.",
                why="Something larger can never be the smallest, so the middle may go then. If it is not larger, it may be the smallest itself and has to stay.", answer="Where lo and hi meet."),
    time="O(log n)", space="O(1)", legend={"now": "the middle", "out": "ruled out", "good": "the smallest", "a": "first part", "b": "second part"},
    why=intro("Which side does the row fall on?",
              ("Two rising parts. The smallest number is the first one of the second part, right behind the break.", bars({**{k: "a" for k in range(5)}, 5: "good", 6: "b"})),
              ("Everything in the first part is larger than everything in the second. The last number, 20, belongs to the second part. So comparing with 20 tells in which part a number stands.",
               bars({**{k: "a" for k in range(5)}, 5: "b", 6: "now"}), ask("50 is larger than the last number, 20. In which part does it stand?", "the first part", ("the second part", "All numbers there are 20 or smaller."))),
              ("The middle 60 is larger than 20: first part. So the smallest number is further right. If the middle were 15, it would be in the second part, and the smallest would be at 15 or further left.", bars({**{k: "out" for k in range(3)}, 3: "now", 5: "good"})),
              ("And why not compare with the FIRST number? In a row that was not rotated at all, the middle is larger than the first number too, but the smallest one is on the left. The last number never misleads.", bars({3: "now", 0: "good"}, [10, 20, 30, 40, 50, 60, 70])),
              label="The key insight"),
    notes={"cpp": "When lo and hi meet, no comparison is needed any more: only one place is possible.", "java": "When lo and hi meet, no comparison is needed any more: only one place is possible.", "python": "When lo and hi meet, no comparison is needed any more: only one place is possible."},
    blocks={
        "start": text("Everything is possible", "The smallest number exists for certain, so the loop runs until exactly one place is left.", None, "With <= instead of <, hi = mid would repeat forever at the last place."),
        "middle": text("Take the middle", "The place halfway between lo and hi, rounded down. So it is never hi itself."),
        "cut": text("Is the fall on the right?", "Middle larger than the last number: yes, the smallest is behind the middle. Otherwise it is at the middle or before it.", None,
                    "With hi = mid - 1, the smallest number itself could be thrown away."),
        "done": text("One place left", "lo and hi have met at the smallest number."),
        "io": text("Read the input", "Reads the row and prints the smallest number."),
    },
    frames={"start": opening("lo")(lambda e: ("The smallest number stands right behind the break. Where is it? Everything is possible." if len(e.a.nums) > 1 else "One number, so lo and hi meet already.", low(e.a, e.a.lo, e.a.hi))),
            "middle": lambda e: (f"The middle of {e.a.lo} and {e.a.hi} is place {e.a.mid}. Compare its {e.a.nums[e.a.mid]} with the {e.a.nums[e.a.hi]} at hi.", low(e.a, e.a.lo, e.a.hi, e.a.mid)), "cut": low_cut,
            "done": lambda e: (f"lo and hi have met. Only place {e.b.lo} is left, so {e.result} is the smallest number.", low(e.b, e.b.lo, e.b.hi, None, {e.b.lo: "good"}, answer=e.result))},
    cases=[
        case("Example", "The break is on the right.", [3, 4, 5, 1, 2]),
        case("Not rotated", "The first number is the smallest.", [11, 13, 15, 17]),
        case("Turned by one", "Only the last number moved to the front.", [70, 10, 20, 30, 40, 50, 60]),
        case("One number", "Nothing to do.", [8]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Peak of a Mountain Array
# ═════════════════════════════════════════════════════════════════════════════

def hill(v, lo, hi, mid=None, tones=None, **values):
    return board(*row(v.nums, lo, hi, mid, tones, look="bars", title="nums, drawn as bars"), **values)


def hill_cut(e):
    v = e.a
    m, after = v.nums[v.mid], v.nums[v.mid + 1]
    up = m < after
    said = (f"From {m} to {after} it goes up. So the peak is still ahead, and {m} is not it: lo goes to {v.lo}." if up
            else f"From {m} to {after} it goes down. So the peak is here at {m}, or already behind us: hi goes TO {v.mid}.")
    return (said, hill(v, v.lo, v.hi, None, {v.mid: "now"} if not up else {}),
            ask(f"Here is {m}, and the next number is {after}. Where is the peak?", "further right" if up else "here or further left",
                ("here or further left", "It still goes up, so the top is ahead.") if up else ("further right", "It goes down already, and it never rises again.")))


def slope(tones, **values):
    return board(grid("b", [1, 3, 6, 8, 5, 4, 2], "a mountain", cols=range(7), tones=tones, look="bars"), **values)


explain(
    "Peak of a Mountain Array", "board", "peak",
    plain="The numbers go up to a peak and then down again. At which place is the peak?",
    slow="Walking up until it goes down: up to 100,000 steps.",
    idea="Stand anywhere on the mountain and look at the next number. If it goes up, the peak is ahead. If it goes down, the peak is here or behind you. So one look at the slope rules out half of the mountain, although the numbers are not sorted.",
    recipe=dict(keep="Two borders, lo and hi. The peak is always between them.", start="lo is the first place, hi the last.", step="Compare the middle with its right neighbour. Up: lo goes behind the middle. Down: hi goes TO the middle.",
                why="There is only one peak. Left of it everything goes up, right of it everything goes down, so the slope tells the side.", answer="Where lo and hi meet."),
    time="O(log n)", space="O(1)", legend={"now": "the middle", "c": "its right neighbour", "out": "ruled out", "good": "the peak", "a": "goes up", "b": "goes down"},
    why=intro("Fog on the mountain.",
              ("You stand on a mountain in thick fog. You see only the ground right in front of your feet. How do you know where the peak is?", slope({1: "now"})),
              ("Take one step to the right in your mind. It goes up, from 3 to 6. So the peak is on the right. You need not see it.", slope({1: "now", 2: "c"}),
               ask("You stand at 5, and the next number is 4. Where is the peak?", "on the left", ("on the right", "It goes down there, and after the peak it never rises again."))),
              ("So every place has one of two answers: up or down. Up, up, up, then down to the end. The peak is the border between them, and a border can be found by halving.",
               slope({0: "a", 1: "a", 2: "a", 3: "good", 4: "b", 5: "b", 6: "b"})),
              label="The key insight"),
    notes={"cpp": "nums[mid + 1] always exists: mid is rounded down, so it is smaller than hi.", "java": "nums[mid + 1] always exists: mid is rounded down, so it is smaller than hi.", "python": "nums[mid + 1] always exists: mid is rounded down, so it is smaller than hi."},
    blocks={
        "start": text("Everything is possible", "There is certainly a peak, so the loop runs until exactly one place is left."),
        "middle": text("Take the middle", "The place halfway between lo and hi, rounded down."),
        "cut": text("Up or down?", "Up: the peak is ahead, and the middle itself is not it. Down: the middle may be the peak, so it stays.", None, "With hi = mid - 1, the peak itself could be thrown away."),
        "done": text("One place left", "lo and hi have met at the peak."),
        "io": text("Read the input", "Reads the numbers and prints the place of the peak."),
    },
    frames={"start": opening("lo")(lambda e: ("The peak can be anywhere between lo and hi, also at one of the ends." if len(e.a.nums) > 1 else "One number, so it is the peak.", hill(e.a, e.a.lo, e.a.hi))),
            "middle": lambda e: (f"The middle is place {e.a.mid}. Compare its {e.a.nums[e.a.mid]} with the next number, {e.a.nums[e.a.mid + 1]}.", hill(e.a, e.a.lo, e.a.hi, e.a.mid, {e.a.mid + 1: "c"})), "cut": hill_cut,
            "done": lambda e: (f"lo and hi have met at place {e.b.lo}. There is the peak, {e.b.nums[e.b.lo]}.", hill(e.b, e.b.lo, e.b.hi, None, {e.b.lo: "good"}, answer=e.result))},
    cases=[
        case("Example", "The peak is in the middle.", [0, 2, 5, 3, 1]),
        case("A longer mountain", "Eight numbers, three looks.", [1, 3, 4, 7, 9, 12, 10, 6]),
        case("Only up", "The peak is the last number.", [1, 2, 3]),
        case("Only down", "The peak is the first number.", [9, 4]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Search a 2D Matrix
# ═════════════════════════════════════════════════════════════════════════════

def sheet(v, lo, hi, mid=None, good=False, **values):
    m = v.matrix
    cols = len(m[0])
    flat = [x for line in m for x in line]
    spot = lambda k: (k // cols, k % cols)
    tones = {**{spot(k): "out" for k in range(len(flat)) if not lo <= k <= hi}, **({spot(mid): "good" if good else "now"} if mid is not None else {})}
    return board(grid("m", m, "matrix", cols=range(cols), heads=range(len(m)), tones=tones),
                 *row(flat, lo, hi, mid, {mid: "good"} if good else {}, title="the same numbers as one row (only in our heads)", name="flat"), looking_for=v.target, **values)


def sheet_middle(e):
    v = e.a
    r, c, cols = v.mid // v.cols, v.mid % v.cols, v.cols
    where = f"The middle is number {v.mid} of the row. {v.mid} = {r} · {cols} + {c}, so it stands in row {r}, column {c}"
    return (f"{where}: {v.value}. {'Found!' if e.returned else f'Not {v.target}.'}", sheet(v, v.lo, v.hi, v.mid, e.returned, **({"answer": "true"} if e.returned else {})),
            ask(f"The matrix has {cols} columns. In which row and column is number {v.mid} of the long row?", f"row {r}, column {c}", (f"row {c}, column {r}", "The division gives the row, the remainder gives the column."),
                (f"row {r}, column {c + 1}" if c + 1 < cols else f"row {r}, column {c - 1}", "We count from 0.")) if cols > 1 and r != c else None)


def sheet_cut(e):
    v, b = e.a, e.b
    x, t = v.value, v.target
    right = x < t
    return (f"{x} is smaller than {t}, and so is everything before it. lo goes to {v.lo}. {left_over(v.lo, v.hi)} left." if right else f"{x} is larger than {t}, and so is everything after it. hi goes to {v.hi}. {left_over(v.lo, v.hi)} left.",
            sheet(v, v.lo, v.hi), ask_half(e, x, t, f"Everything before {x} is even smaller.", f"Everything after {x} is even larger.", right))


GOODS = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]]


def rows_as_line(m_tones=None, f_tones=None, **values):
    flat = [x for line in GOODS for x in line]
    return board(grid("m", GOODS, "matrix", cols=range(4), heads=range(3), tones=m_tones), grid("f", flat, "one long row", cols=range(12), tones=f_tones), **values)


SHADES = {0: "a", 1: "b", 2: "c"}

explain(
    "Search a 2D Matrix", "board", "contains",
    plain="Every row of the table is sorted, and each row goes on where the one above ended. Does a certain number occur?",
    slow="Looking at every cell: up to 90,000 looks.",
    idea="Read the table like a book, line after line: it is one long sorted row. So an ordinary binary search works. A division turns the place in the long row into row and column.",
    recipe=dict(keep="Two borders, lo and hi, in the long row.", start="From 0 to rows · columns - 1.", step="Look at the middle: row = mid / columns, column = the remainder. Then throw half away.",
                why="The first number of a row is larger than the last one of the row above. So the long row has no break.", answer="true, once the middle is the number. false, if lo passes hi."),
    time="O(log(rows · columns))", space="O(1)", legend={"now": "the middle", "out": "ruled out", "good": "found", "a": "row 0", "b": "row 1", "c": "row 2"},
    why=intro("A table is a folded row.",
              ("Every row is sorted. And 10 is larger than 7, and 23 is larger than 20: each row goes on where the last one stopped.", rows_as_line({(0, 3): "a", (1, 0): "b", (1, 3): "b", (2, 0): "c"})),
              ("So put the rows behind each other: 1 3 5 7 10 11 16 20 23 ... one sorted row with 12 numbers. In a sorted row, 4 looks are enough for that.",
               rows_as_line({(r, c): SHADES[r] for r in range(3) for c in range(4)}, {k: SHADES[k // 4] for k in range(12)})),
              ("The long row need not be built. Number 6 of it: 6 divided by 4 columns is 1, remainder 2. So it stands in row 1, column 2.", rows_as_line({(1, 2): "now"}, {6: "now"}),
               ask("4 columns. Where does number 9 of the long row stand?", "row 2, column 1", ("row 1, column 2", "9 / 4 = 2, and the remainder is 1."), ("row 2, column 2", "9 = 2 · 4 + 1."))),
              label="The key insight"),
    notes={"cpp": "mid / cols rounds down by itself, because both are whole numbers.", "java": "mid / cols rounds down by itself, because both are whole numbers.", "python": "divmod(mid, cols) would give both numbers at once."},
    blocks={
        "start": text("One long row", "The borders are places in the long row, from 0 to rows · columns - 1."),
        "middle": text("Look into the middle", "The division tells the row, the remainder tells the column.", None, "Dividing by the number of rows instead of columns is the classic mistake."),
        "cut": text("Throw half away", "Exactly as in an ordinary binary search."),
        "done": text("Nothing left", "The number is not in the table."),
        "io": text("Read the input", "Reads the table and the number."),
    },
    frames={"start": opening("lo")(lambda e: (f"{plural(len(e.a.matrix), 'row')} with {plural(e.a.cols, 'column')} each: that is a row of {e.a.hi + 1} numbers, from place 0 to {e.a.hi}. We look for {e.a.target}.", sheet(e.a, e.a.lo, e.a.hi))),
            "middle": sheet_middle, "cut": sheet_cut, "done": lambda e: (f"lo has passed hi. {e.b.target} is nowhere: false.", sheet(e.b, e.b.lo, e.b.hi, answer="false"))},
    cases=[
        case("Example", "3 stands in the first row.", GOODS, 3),
        case("Not there", "13 would stand between 11 and 16.", GOODS, 13),
        case("One column", "Then every number is a row of its own.", [[2], [5], [9]], 9),
    ])
