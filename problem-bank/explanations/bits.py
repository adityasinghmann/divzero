"""Numbers as rows of bits."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening


def bits(x, width):
    """The last bits of x, the highest first. A negative number is written as the computer stores it."""
    return [x >> k & 1 for k in range(width - 1, -1, -1)]


def places(width):
    return [2 ** k for k in range(width - 1, -1, -1)]


def word(x, width):
    return "".join(map(str, bits(x, width)))


def rows(name, title, numbers, heads, width, tones=None):
    """One line of bits for each number; None leaves a line empty. A 1 is easy to see, unless tones say otherwise."""
    lines = [bits(x, width) if x is not None else [None] * width for x in numbers]
    return grid(name, lines, title, cols=places(width), heads=heads, tones=tones)


def ones(lines, tone, width, only=None):
    """Tones for all 1s in some lines: {line: number}."""
    return {(r, c): tone for r, x in lines.items() for c, b in enumerate(bits(x, width)) if b and (only is None or c in only)}


def width_of(numbers):
    return max(4 if min(numbers) < 0 else 1, *(abs(x).bit_length() + (x < 0) for x in numbers))


def note(numbers):
    return "in binary" if min(numbers) >= 0 else "the last bits (all others are equal to the first one here)"


# ═════════════════════════════════════════════════════════════════════════════
# Single Number
# ═════════════════════════════════════════════════════════════════════════════

def xor_view(nums, i, before, x, after, tones=None, answer=False, **values):
    w = memory["width"]
    marks = {}
    if x is not None:
        marks = {(2, c): "good" if a else None for c, a in enumerate(bits(after, w))}
        marks.update({(r, c): "a" for r, n in ((0, before), (1, x)) for c, b in enumerate(bits(n, w)) if b})
    row = {k: "out" for k in range(i)}
    if i < len(nums) and x is not None:
        row[i] = "now"
    row.update(tones or {})
    return board(grid("nums", nums, "nums", cols=range(len(nums)), tones=row),
                 rows("bits", note(nums), [before, x, after], ["so far", "XOR", "="], w, marks), **values)


def one_start(e):
    nums = e.a.nums
    memory.update(width=width_of(nums), i=-1)
    return "Begin with 0. Then XOR all numbers into it, one after the other. XOR compares two bits: different gives 1, equal gives 0.", xor_view(nums, 0, 0, None, None)


def one_flip(e):
    v = e.a
    memory["i"] += 1
    i = memory["i"]
    if i >= len(v.nums):
        return MERGE
    old, new = e.b.every, v.every
    w = memory["width"]
    before = v.nums[:i]
    twice = v.x in before
    said = f"{old} XOR {v.x} = {new}. " + (f"This is the second {v.x}: it flips the same bits back, so both of them are gone." if twice else f"Every 1 in {v.x} flips a bit." if v.x else "0 has no 1, so nothing flips.")
    return (said, xor_view(v.nums, i, old, v.x, new, so_far=new),
            ask(f"{word(old, w)} XOR {word(v.x, w)}: what comes out?", word(new, w), (word(old | v.x, w), "Two 1s give 0, because they are equal."), (word(old & v.x, w), "That keeps the bits that are 1 in BOTH.")) if old and v.x and len({new, old | v.x, old & v.x}) > 1 else None)


def one_done(e):
    nums = e.b.nums
    k = nums.index(e.result)
    return f"All pairs have cancelled out. What is left is the number without a partner: {e.result}.", xor_view(nums, len(nums), e.result, None, None, {k: "good"}, answer=e.result)


def lamps(nums, title, tones=None, w=3, **values):
    return board(rows("s", title, nums, ["", "XOR", "="], w, tones), **values)


explain(
    "Single Number", "board", "single",
    plain="Every number occurs twice, only one occurs once. Which one? Without extra memory.",
    slow="Remembering every number in a set works, but takes memory for up to 50,000 of them.",
    idea="XOR two equal numbers and you get 0: they cancel out. The order does not matter. So XOR all numbers together: every pair disappears, and the lonely one is left.",
    recipe=dict(keep="One number: everything seen so far, combined with XOR.", start="0, because 0 XOR x is x.", step="XOR the next number into it.",
                why="XOR may be done in any order. So think of the partners side by side: each pair gives 0, and 0 changes nothing.", answer="What is left at the end."),
    time="O(n)", space="O(1)", legend={"now": "this number", "a": "a 1 that flips", "good": "the result", "out": "done"},
    why=intro("Bits are light switches.",
              ("XOR compares two bits. Different: 1. Equal: 0. So each 1 in the lower number works like a switch: it flips the bit above. 5 XOR 3 = 6.", lamps([5, 3, 6], "bit by bit", {**ones({0: 5, 1: 3}, "a", 3), **ones({2: 6}, "good", 3)})),
              ("Press the same switches again, and all is as before: 6 XOR 3 = 5. So two equal numbers cancel out, even if others stand between them.", lamps([6, 3, 5], "bit by bit", {**ones({0: 6, 1: 3}, "a", 3), **ones({2: 5}, "good", 3)}),
               ask("What is 4 XOR 1 XOR 4?", 1, (4, "4 occurs twice, so it cancels out."), (0, "Only the two 4s cancel out."))),
              ("So 4, 1, 2, 1, 2 is the same as 1, 1, 2, 2, 4. The 1s are gone, the 2s are gone, and 0 XOR 4 is 4.", lamps([0, 4, 4], "bit by bit", {**ones({1: 4}, "a", 3), **ones({2: 4}, "good", 3)})),
              label="The key insight"),
    notes={"cpp": "^ is XOR in C++, not a power. It works for negative numbers, too.", "java": "^ is XOR in Java, not a power. It works for negative numbers, too.", "python": "^ is XOR in Python, not a power (that is **). It works for negative numbers, too."},
    blocks={
        "start": text("Begin with 0", "0 XOR x is x, so 0 does not disturb anything."),
        "flip": text("XOR every number into it", "Partners cancel each other out, wherever they stand."),
        "done": text("The one that is left", "Everything else has disappeared."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"start": opening("every")(one_start), "flip": one_flip, "done": one_done},
    cases=[
        case("Example", "4 has no partner.", [4, 1, 2, 1, 2]),
        case("Partners side by side", "They disappear at once.", [2, 2, 1]),
        case("A negative number", "Its bits work in the same way.", [-3, 5, -3]),
        case("One number", "Nothing to cancel out.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Single Number III
# ═════════════════════════════════════════════════════════════════════════════

def two_view(nums, i, both, bit=None, one=None, other=None, tones=None, **values):
    w = memory["width"]
    marks = ones({0: both}, "a", w) if both is not None else {}
    if bit:
        c = bits(bit, w).index(1)
        marks[0, c] = "now"
        marks.update({(1 + r, c): "b" if b else "c" for r, x in enumerate(nums) if (b := x & bit) or True})
    row = {k: ("b" if x & bit else "c") if bit else "out" for k, x in enumerate(nums) if k < i or bit and i >= len(nums)} if i else {}
    if 0 <= i < len(nums) and memory.get("walking"):
        row[i] = "now"
        marks.update({(1 + i, c): "now" for c in range(w)} if not bit else {})
    row.update(tones or {})
    return board(grid("nums", nums, "nums", cols=range(len(nums)), tones=row),
                 rows("bits", note(nums), [both, *nums], ["both", *map(str, nums)], w, marks), **{k: v for k, v in (("group with a 1", one), ("group with a 0", other)) if v is not None}, **values)


def two_start(e):
    nums = e.a.nums
    memory.update(width=width_of(nums), i=-1, j=-1, walking=False)
    return "First do the same as for a single number: XOR everything together. Below, all numbers are written in binary.", two_view(nums, 0, 0)


def two_flip(e):
    v = e.a
    memory["i"] += 1
    i = memory["i"]
    if i >= len(v.nums):
        return MERGE
    memory["walking"] = True
    return f"{e.b.both} XOR {v.x} = {v.both}." + (" The partner is cancelled out." if v.x in v.nums[:i] else ""), two_view(v.nums, i, v.both)


def two_split(e):
    v = e.a
    w = memory["width"]
    alone = [x for x in v.nums if v.nums.count(x) == 1]
    memory["walking"] = False
    return (f"All pairs are gone, so {v.both} is {alone[0]} XOR {alone[1]}. A 1 in it says: here the two differ. Take the lowest 1, the bit worth {v.bit}. One of the two has a 1 there, the other one a 0.", two_view(v.nums, 0, v.both, v.bit),
            ask(f"The two single numbers give {word(v.both, w)} with XOR. What does a 1 in it mean?", "the two differ in this bit", ("both have a 1 there", "Equal bits give 0."), ("both have a 0 there", "Equal bits give 0.")))


def two_groups(e):
    v, b = e.a, e.b
    memory["j"] += 1
    j = memory["j"]
    if j >= len(v.nums):
        return MERGE
    memory["walking"] = True
    has = bool(v.x & v.bit)
    old, new = (b.one, v.one) if has else (b.other, v.other)
    return (f"{v.x} has a {int(has)} in this bit, so it belongs to the {'purple' if has else 'orange'} group: {old} XOR {v.x} = {new}." + (" Its partner was in the same group, so both cancel out." if v.x in v.nums[:j] else ""), two_view(v.nums, j, v.both, v.bit, v.one, v.other),
            ask(f"Can the two partners {v.x} and {v.x} land in different groups?", "no, their bits are equal", ("yes, if others stand between them", "Only the bit decides, not the place.")) if v.x in v.nums[:j] else None)


def two_done(e):
    v = e.b
    memory["walking"] = False
    return f"In each group the pairs are gone and one number is left. The two single numbers are {names(e.result)}.", two_view(v.nums, len(v.nums), v.both, v.bit, v.one, v.other, {k: "good" for k, x in enumerate(v.nums) if x in e.result}, answer=" ".join(map(str, e.result)))


SIX = [1, 2, 1, 3, 2, 5]


def parted(tones, row, w=3, **values):
    return board(grid("nums", SIX, "nums", cols=range(6), tones=row), rows("bits", "in binary", SIX, list(map(str, SIX)), w, tones), **values)


explain(
    "Single Number III", "board", "two_singles",
    plain="Every number occurs twice, except two that occur once. Which two? Without extra memory.",
    slow="Remembering every number in a set works, but takes memory for up to 50,000 of them.",
    idea="XOR everything: the pairs cancel out, and what is left is the XOR of the two we look for. It shows where they DIFFER. Take one such bit and split all numbers into two groups by it. Partners stay together, but the two single ones are separated. Now each group is the easy problem.",
    recipe=dict(keep="A few numbers: the XOR of all, and the XOR of each group.", start="XOR everything together.", step="Pick a bit in which the two differ. XOR the numbers with a 1 there, and separately those with a 0.",
                why="Two equal numbers have equal bits, so they always land in the same group. The two single ones differ in this bit, so they never do.", answer="What is left in each group."),
    time="O(n)", space="O(1)", legend={"now": "this number, or the chosen bit", "a": "a 1", "b": "group with a 1", "c": "group with a 0", "good": "the two we look for", "out": "done"},
    why=intro("Separate the two, then it is easy.",
              ("3 and 5 are alone, all others have a partner. If they were in different heaps, each heap would be the easy problem: XOR it, and one number is left.", parted({}, {3: "good", 5: "good"})),
              ("How do we separate them without knowing them? By a bit in which they differ. 3 is 011, 5 is 101: the bit worth 2 is different.", parted({(3, 1): "b", (5, 1): "c"}, {3: "good", 5: "good"})),
              ("Split ALL numbers by this bit: 2, 3, 2 have a 1 there, 1, 1, 5 a 0. The partners stay together, for they have the same bits. Now XOR each group: 3 and 5.", parted({(r, 1): "b" if x & 2 else "c" for r, x in enumerate(SIX)}, {k: "b" if x & 2 else "c" for k, x in enumerate(SIX)}),
               ask("Where do we find a bit in which the two differ?", "in the XOR of all numbers", ("in the sum of all numbers", "The sum does not show single bits."), ("in the largest number", "It need not be one of the two."))),
              label="The key insight"),
    notes={"cpp": "both & -both keeps only the lowest 1. A negative number is stored in such a way that exactly this bit is left.", "java": "both & -both keeps only the lowest 1. A negative number is stored in such a way that exactly this bit is left.", "python": "both & -both keeps only the lowest 1. A negative number is treated in such a way that exactly this bit is left."},
    blocks={
        "start": text("Begin with 0", "It will hold the XOR of all numbers."),
        "flip": text("XOR everything", "The pairs cancel out. What is left is the XOR of the two single numbers."),
        "split": text("A bit in which they differ", "The lowest 1 of the XOR. Any other 1 would do as well.", "The two are different, so there is at least one 1."),
        "groups": text("Two groups", "Each number goes into the group its bit says, and is combined with XOR there."),
        "done": text("One from each group", "The smaller one first."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"start": opening("both")(two_start), "flip": two_flip, "split": two_split, "groups": two_groups, "done": two_done},
    cases=[
        case("Example", "3 and 5 are alone.", SIX),
        case("Only the two", "Nothing cancels out.", [-1, 0]),
        case("Differ in a high bit", "The lowest bits are equal.", [4, 7, 12, 7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Counting Bits
# ═════════════════════════════════════════════════════════════════════════════

def tally(n, done, i=None, tones=None, **values):
    line = {**({i: "now", i // 2: "a"} if i is not None else {}), **(tones or {})}
    written = [bin(k)[2:] for k in range(n + 1)]
    return board(grid("ones", [done[k] if k < len(done) else None for k in range(n + 1)], None, cols=range(n + 1), heads=["ones"], tones=line),
                 grid("binary", written, None, heads=["binary"], tones=line),
                 links=[(("ones", i // 2), ("ones", i), "a")] if i is not None else [], **({"now": ("ones", i)} if i is not None else {}), **values)


def count_start(e):
    return "0 has no 1 in it, so its count is 0. All others follow from counts we already know.", tally(e.a.n, [0])


def count_count(e):
    v = e.a
    if not hasattr(v, "i") or memory.get("i") == v.i:
        return MERGE
    memory["i"] = v.i
    i = v.i
    b = bin(i)[2:]
    last = i % 2
    cut = f"Cut off its last digit, and {bin(i // 2)[2:]} is left. That is {i // 2}" if i > 1 else "Cut off its only digit, and nothing is left. That is 0"
    return (f"{i} is {b} in binary. {cut}, with {plural(v.ones[i // 2], 'one')}. The digit cut off is a {last}, so {v.ones[i // 2]} + {last} = {v.ones[i]}.", tally(v.n, v.ones[:i + 1], i),
            ask(f"{i} is {b} in binary, and {i // 2} has {plural(v.ones[i // 2], 'one')}. How many has {i}?", v.ones[i], (v.ones[i // 2] + 1 - last, "The last digit is a " + str(last) + "."), (v.ones[i // 2] + 2, "Only one digit was cut off.")) if i > 2 else None)


def count_done(e):
    n = e.b.n
    return f"All counts from 0 to {n}, each with one addition." if n else "Only the 0 is asked for.", tally(n, e.result, None, {k: "good" for k in range(n + 1)}, answer=" ".join(map(str, e.result)))


explain(
    "Counting Bits", "board", "count_bits",
    plain="How many 1s are there in the binary form of 0, 1, 2, … up to n?",
    slow="Going through all digits of every number: about 17 steps for each number up to 100,000.",
    idea="Cut off the last binary digit of i, and i / 2 is left. That is a smaller number, so its count is known already. Only the digit that was cut off has to be added: 1 if i is odd, 0 if it is even.",
    recipe=dict(keep="The count of every number so far.", start="0 has no ones.", step="ones[i] = ones[i / 2] + the last digit of i.",
                why="i / 2 is always smaller than i. So its count is there before we need it.", answer="The whole list."),
    time="O(n)", space="O(n) for the answer", legend={"now": "counted now", "a": "read again", "good": "finished"},
    why=intro("Every number contains a smaller one.",
              ("13 is 1101 in binary. How many ones? Count: three.", board(rows("s", "in binary", [13, None], ["13", "6"], 4, ones({0: 13}, "a", 4)))),
              ("But look: without its last digit, 1101 is 110. That is 6, and we have counted 6 already: two ones.", board(rows("s", "in binary", [13, 6], ["13", "6"], 4, {**ones({0: 13}, "a", 4, {0, 1, 2}), (0, 3): "now", **ones({1: 6}, "a", 4)}))),
              ("So 13 has two ones, plus the digit that was cut off: 2 + 1 = 3. One look and one addition.", board(rows("s", "in binary", [13, 6], ["13", "6"], 4, {**ones({0: 13}, "good", 4), **ones({1: 6}, "a", 4)})),
               ask("11 is 1011, and 5 has two ones. How many has 11?", 3, (2, "The last digit of 11 is a 1."), (4, "Only one digit is added."))),
              label="The key insight"),
    notes={"cpp": "i / 2 rounds down. That is exactly cutting off the last binary digit.", "java": "i / 2 rounds down. That is exactly cutting off the last binary digit.", "python": "i // 2 rounds down. That is exactly cutting off the last binary digit."},
    blocks={
        "start": text("A list for all counts", "The count of 0 is 0, and it is there from the beginning."),
        "count": text("Half the number, plus one digit", "Reads the count of i / 2 and adds the last digit of i."),
        "done": text("All counts", "From 0 to n."),
        "io": text("Read the input", "Reads n and prints the list."),
    },
    frames={"start": opening("ones")(count_start), "count": count_count, "done": count_done},
    cases=[
        case("Example", "The counts from 0 to 5.", 5),
        case("Up to 12", "Watch which number is read each time.", 12),
        case("Only the 0", "Nothing to calculate.", 0),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Sum of Two Integers Without Plus
# ═════════════════════════════════════════════════════════════════════════════

FULL = 0xFFFFFFFF


def real(x):
    return x - 2 ** 32 if x >> 31 else x


def plus_view(a, b, flat=None, carry=None, tones=None, **values):
    w = memory["width"]
    both = {c for c, (p, q) in enumerate(zip(bits(a, w), bits(b, w))) if p and q}
    marks = {}
    if carry is not None:
        marks.update({(r, c): "now" for c in both for r in (0, 1)})
        marks.update(ones({2: carry}, "c", w))
    if flat is not None:
        marks.update({**ones({0: a, 1: b}, "a", w), **{(r, c): "bad" for c in both for r in (0, 1)}, **ones({3: flat}, "good", w)})
    marks.update(tones or {})
    return board(rows("p", memory["title"], [a, b, carry, flat], ["a", "b", "carry", "a XOR b"], w, marks), **values)


def plus_open(e):
    a, b = real(e.b.a), real(e.b.b)
    memory.clear()
    small = min(a, b) >= 0
    memory.update(width=max(a, b, a + b).bit_length() + 1 if small else 6, title="in binary" if small else "the last 6 of 32 bits", round=0, whole=a + b, first=(a, b))
    p, q, n = a & FULL, b & FULL, 0
    while q:
        p, q, n = p ^ q, (p & q) << 1 & FULL, n + 1
    memory["rounds"] = n


def plus_carry(e):
    if e.b.b == 0 and not hasattr(e.a, "carry"):
        return MERGE
    if not hasattr(e.b, "carry"):
        plus_open(e)
    memory["round"] += 1
    v = e.a
    w = memory["width"]
    n = memory["round"]
    if memory["rounds"] > 6 and n > 3:
        return MERGE
    head = f"{memory['first'][0]} + {memory['first'][1]}. " if n == 1 else ""
    if not v.a & v.b:
        said = "No place has a 1 in both numbers. So nothing is carried any more."
    elif n > 1:
        where = [p for p, k in zip(places(w), bits(v.a & v.b, w)) if k]
        said = f"Both have a 1 in the {'place' if len(where) == 1 else 'places'} worth {names(where)}. So again there is a carry, one place further left."
    else:
        said = "Where both have a 1 (yellow), 1 + 1 gives 0 and carries a 1, just as on paper. The carry (orange) moves one place to the left."
    return (head + said, plus_view(v.a, v.b, None, v.carry, round=n),
            ask("In which places does a carry arise?", "where both have a 1", ("where at least one has a 1", "1 + 0 = 1, without a carry."), ("where the two differ", "1 + 0 = 1, without a carry.")) if n == 1 else None)


def plus_add(e):
    v, b = e.a, e.b
    n = memory["round"]
    if memory["rounds"] > 6 and n > 3:
        if n < memory["rounds"]:
            return MERGE
        return f"The carry has wandered through all the 1s, one place in each round. In round {n} it falls out on the left, and nothing but 0 is left.", plus_view(v.a, v.b, round=n)
    flat = v.a
    said = "Now add without carrying: that is XOR. A 1 where exactly one of the two has a 1. " + ("Then the carry is added in the next round, in the same way." if v.b else "There is no carry left, so this is the sum.")
    if n > 1:
        said = "Add without carrying again. " + ("There is a new carry, so one more round." if v.b else "There is no carry left, so this is the sum.")
    return said, plus_view(b.a, b.b, flat, None, round=n)


def plus_done(e):
    if not memory or "whole" not in memory or real(e.b.a) != memory["whole"] or memory["round"] == 0:
        plus_open(e)
    a, b = memory["first"]
    w = memory["width"]
    none = memory["round"] == 0
    shown = plus_view(e.b.a, 0, None, None, ones({0: e.b.a}, "good", w), answer=e.result)
    if none:
        return [(f"{a} + {b}. The second number is 0, so there is nothing to add and no round is needed.", plus_view(e.b.a, 0)), (f"The sum is {e.result}.", shown)]
    extra = " The first of the 32 bits is a 1, so the number is negative." if e.result < 0 else ""
    return f"The carry is 0, so the sum is finished: {a} + {b} = {e.result}." + extra, shown


def paper(tones, carry=None, flat=None, **values):
    return board(rows("p", "in binary", [5, 7, carry, flat], ["5", "7", "carry", "a XOR b"], 4, tones), **values)


explain(
    "Sum of Two Integers Without Plus", "board", "add",
    plain="Add two numbers, but without using + or -.",
    slow="Counting up by one again and again would take up to a billion steps, and even that needs a +.",
    idea="On paper you add digit by digit and carry. Do both separately, for all places at once. XOR gives the digits without the carry. AND shows where a carry arises, and it moves one place to the left. Then add the carry in the same way, until there is none.",
    recipe=dict(keep="Two numbers whose sum is always the same.", start="a and b.", step="carry = places where both have a 1, moved one to the left. a = a XOR b. b = carry.",
                why="a + b = (a XOR b) + carry. So the sum never changes, but the carry gets one more 0 on its right each round. After 32 rounds at the latest it is gone.", answer="a, when b has become 0."),
    time="O(32)", space="O(1)", legend={"now": "1 + 1", "c": "the carry", "a": "exactly one 1", "bad": "1 + 1 = 0", "good": "the digit"},
    why=intro("Add as on paper, but in two halves.",
              ("5 + 7 in binary. In the last place: 1 + 1 = 10, so write 0 and carry 1. On paper you go from place to place. The computer can do all places at once.", paper({})),
              ("First half: forget the carry. 1 + 0 = 1, 0 + 0 = 0, and 1 + 1 = 0. That is exactly XOR.", paper({(0, 1): "bad", (1, 1): "bad", (0, 3): "bad", (1, 3): "bad", (1, 2): "a", (3, 2): "good"}, None, 2)),
              ("Second half: the carries. They arise where BOTH have a 1, and count one place further left. That is AND, then a shift to the left.", paper({(0, 1): "now", (1, 1): "now", (0, 3): "now", (1, 3): "now", (2, 0): "c", (2, 2): "c"}, 10, 2)),
              ("So 5 + 7 has become 2 + 10. The sum is the same, 12. Do the same with these two, until the carry is 0.", paper({(2, 0): "c", (2, 2): "c", (3, 2): "good"}, 10, 2),
               ask("2 is 0010 and 10 is 1010. Where does the next carry arise?", "in the place worth 2", ("in the place worth 8", "Only 10 has a 1 there."), ("nowhere", "Both have a 1 in the place worth 2."))),
              label="The key insight"),
    notes={"cpp": "unsigned, because moving a 1 out of the sign bit is allowed only there. At the end it becomes an int again.", "java": "int has 32 bits and simply drops what is moved out on the left.", "python": "Python's numbers have no end on the left. & ALL keeps the last 32 bits, and the last line turns them into a signed number."},
    blocks={
        "carry": text("Where does a carry arise?", "Where both have a 1. It counts one place further left."),
        "add": text("Add without carrying", "XOR gives the digits. The carry becomes the next number to be added."),
        "done": text("No carry left", "Then a is the sum."),
        "io": text("Read the input", "Reads both numbers."),
    },
    frames={"carry": plus_carry, "add": plus_add, "done": plus_done},
    cases=[
        case("Example", "The carry causes another carry.", 5, 3),
        case("No carry at all", "One round is enough.", 9, 4),
        case("A negative number", "It works without any change.", -5, 3),
        case("The long way", "The carry wanders through all 32 places.", -1, 1),
        case("Plus 0", "Nothing to do.", 6, 0),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Sum of All Subset XOR Totals
# ═════════════════════════════════════════════════════════════════════════════

def set_view(nums, i, seen, tones=None, fresh=(), **values):
    w = memory["width"]
    marks = {}
    for r in range(min(i + 1, len(nums))):
        marks.update(ones({r: nums[r]}, "now" if r == i else "a", w))
    marks.update({(len(nums), c): "good" for c, b in enumerate(bits(seen, w)) if b})
    marks.update(tones or {})
    return board(rows("p", "in binary", [*nums, seen], [*map(str, nums), "in any"], w, marks), **values)


def set_start(e):
    nums = e.a.nums
    memory.update(width=max(1, *(x.bit_length() for x in nums)), i=-1)
    return "Which bits occur in at least one number? That is all we have to know.", set_view(nums, -1, 0)


def set_collect(e):
    v, b = e.a, e.b
    memory["i"] += 1
    i = memory["i"]
    if i >= len(v.nums):
        return MERGE
    new = [p for p, k in zip(places(memory["width"]), bits(v.seen & ~b.seen, memory["width"])) if k]
    return f"{v.x} is {word(v.x, memory['width'])}. " + (f"New: the bit{'s' if len(new) > 1 else ''} worth {names(new)}." if new else "No bit in it is new."), set_view(v.nums, i, v.seen)


def set_done(e):
    v = e.b
    n = len(v.nums)
    half = 2 ** (n - 1)
    shown = set_view(v.nums, n, v.seen, answer=e.result)
    have = [p for p, k in zip(places(memory["width"]), bits(v.seen, memory["width"])) if k]
    if not have:
        return "No number has a 1 anywhere. So every total is 0, and the sum, too.", shown
    return (f"There are {2 ** n} subsets. Each of these bits is 1 in the totals of exactly half of them, {half}. So the sum is {f"({' + '.join(map(str, have))}) · {half} = " if len(have) > 1 else ""}{v.seen} · {half} = {e.result}.", shown,
            ask(f"The bits together are worth {v.seen}, and there are {2 ** n} subsets. What is the sum of all totals?", e.result, (v.seen * 2 ** n, "Each bit is 1 in only HALF of the totals."), (v.seen, "It counts in many subsets.")))


def subsets(tones, low, **values):
    lines = [["–", "1", "3", "1, 3"], [0, 1, 3, 2]]
    return board(grid("s", lines, "all subsets of 1 and 3, and their totals", heads=["subset", "XOR"], tones=tones), rows("b", "the totals in binary", [0, 1, 3, 2], ["–", "1", "3", "1, 3"], 2, low), **values)


explain(
    "Sum of All Subset XOR Totals", "board", "sum_of_totals",
    plain="For each subset, XOR its numbers. Add up all these totals.",
    slow="Going through all subsets: for 20 numbers more than a million, each with up to 20 numbers.",
    idea="Look at each bit on its own. If at least one number has a 1 there, then exactly half of all subsets have a 1 in their total. So you need not look at any subset: collect the bits that occur, and multiply by half the number of subsets.",
    recipe=dict(keep="Which bits occur in at least one number.", start="None.", step="Add the bits of the next number with OR.",
                why="Take one number with this bit. Pair every subset without it with the same subset plus this number. Within each pair the bit is 1 in exactly one of the two totals.", answer="The collected bits times 2^(n - 1)."),
    time="O(n)", space="O(1)", legend={"now": "this number", "a": "a 1", "good": "occurs in at least one number", "b": "one pair", "c": "the other pair"},
    why=intro("Always exactly half.",
              ("1 and 3 have four subsets. Their totals are 0, 1, 3 and 2. The sum is 6. With 20 numbers there would be a million subsets.", subsets({}, {}, sum=6)),
              ("Look only at the last bit. The number 1 has a 1 there. Pair the subsets: without the 1 and with it. In each pair, exactly ONE total has the last bit set.", subsets({(0, 0): "b", (0, 1): "b", (0, 2): "c", (0, 3): "c", (1, 0): "b", (1, 1): "b", (1, 2): "c", (1, 3): "c"}, {(0, 1): "b", (1, 1): "b", (2, 1): "c", (3, 1): "c"})),
              ("Why? Putting in the 1 flips the last bit. So one of the two has it and the other one has not. This works for every bit that occurs somewhere: half of the totals have it.", subsets({(1, 1): "good", (1, 2): "good", (1, 3): "good"}, {(1, 1): "good", (2, 1): "good", (2, 0): "good", (3, 0): "good"}),
               ask("5 numbers, 32 subsets. A bit occurs in only one of the numbers. In how many totals is it 1?", 16, (1, "Every subset with this number has it."), (32, "The subsets without this number do not have it."))),
              ("Here both bits occur: 2 + 1 = 3. Half of the 4 subsets is 2. So 3 · 2 = 6, without looking at a single subset.", subsets({(1, 1): "good", (1, 2): "good", (1, 3): "good"}, {(1, 1): "good", (2, 1): "good", (2, 0): "good", (3, 0): "good"}, sum="3 · 2 = 6")),
              label="The key insight"),
    notes={"cpp": "Moving n - 1 places to the left is the same as multiplying by 2^(n - 1). The result is below 2^30.", "java": "Moving n - 1 places to the left is the same as multiplying by 2^(n - 1). The result is below 2^30.", "python": "Moving n - 1 places to the left is the same as multiplying by 2^(n - 1)."},
    blocks={
        "start": text("No bit yet", "0 has no 1 in it."),
        "collect": text("Collect the bits", "OR keeps every bit that occurs in at least one number."),
        "done": text("Half of the subsets each", "Every collected bit counts 2^(n - 1) times."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"start": opening("seen")(set_start), "collect": set_collect, "done": set_done},
    cases=[
        case("Example", "Three numbers, eight subsets.", [5, 1, 6]),
        case("Equal numbers", "Both 2s count as different.", [2, 2]),
        case("Only zeros", "Nothing can ever be 1.", [0, 0]),
        case("One number", "Two subsets: with it and without it.", [4]),
    ])
