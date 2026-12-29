"""Windows that grow on the right until they are good (or bad), and then shrink on the left."""
from back_boards import article
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening
from window_draw import begin, sketch, window
from window_sizes import SLIDE, counts


def greens(a, b):
    return {j: "good" for j in range(a, b + 1)}


# ═════════════════════════════════════════════════════════════════════════════
# Minimum Size Subarray Sum
# ═════════════════════════════════════════════════════════════════════════════

def record(best, n):
    return best if best <= n else "none"


def reach_view(v, left, right, total, **more):
    values = more.pop("values", {})
    return board(*window(v.nums, left, right, "nums", **more), sum=total, target=v.target, best=record(v.best, len(v.nums)), **values)


def reach_start(e):
    begin(best=None)
    return f"Look for as few neighbours as possible whose sum is at least {e.a.target}. The window is still empty.", reach_view(e.a, 0, -1, 0)


def reach_enter(e):
    v = e.a
    if v.total == e.b.total:
        return MERGE
    enough = v.total >= v.target
    return f"{v.x} comes in: {e.b.total} + {v.x} = {v.total}. " + (f"That reaches {v.target}!" if enough else f"Less than {v.target}, so the window must grow."), reach_view(v, v.left, v.right, v.total, enter=v.right)


def reach_shrink(e):
    v, b = e.a, e.b
    size = v.right - b.left + 1
    out = v.nums[b.left]
    if v.best < b.best:
        memory["best"] = b.left, v.right
    said = f"The sum {b.total} is reached with {plural(size, 'number')}" + (": a new record. " if v.best < b.best else f", no better than {b.best}. ")
    then = f"Could it be even shorter? Take out {out} on the left: {b.total} - {out} = {v.total}. " + ("Still enough!" if v.total >= v.target else "Too little.")
    return (said + then, reach_view(v, v.left, v.right, v.total, gone=[b.left]),
            ask(f"The window has the sum {b.total}, and {v.target} is enough. What now?", "take out the leftmost number", ("take in the next number", "That only makes the window longer. We want a short one."), ("take out the smallest number", "The window must stay in one piece.")))


def reach_done(e):
    if not e.result:
        return f"Even all numbers together are less than {e.b.target}. So the answer is 0.", board(*window(e.b.nums, None, None, "nums"), answer=0)
    a, b = memory["best"]
    return f"The end is reached. The shortest window has {plural(e.result, 'number')}: {names(e.b.nums[a:b + 1])}.", board(*window(e.b.nums, a, b, "nums", greens(a, b)), answer=e.result)


explain(
    "Minimum Size Subarray Sum", "board", "shortest",
    plain="All numbers are positive. What is the smallest number of neighbours whose sum reaches the target?",
    slow="Testing every beginning and every end: 5 billion windows for 100,000 numbers.",
    idea="Let the window grow on the right until its sum is large enough. Then let it shrink on the left as long as the sum stays large enough. Each time it is large enough, its length is a candidate. Then grow again.",
    recipe=dict(keep="The window, its sum, and the shortest length so far.", start="An empty window with sum 0.", step="Take in the next number. While the sum is enough: note the length, take out the leftmost number.",
                why="Because all numbers are positive, longer means more and shorter means less. So a beginning that has been given up can never be useful again.", answer="The shortest length, or 0 if the target was never reached."),
    time="O(n)", space="O(1)", legend=SLIDE,
    why=intro("Like a caterpillar.",
              ("Target 7. The front goes forward until there is enough: 2 + 3 + 1 + 2 = 8.", board(sketch([2, 3, 1, 2, 4, 3], {0: "a", 1: "a", 2: "a", 3: "now"}, title="nums"), sum=8)),
              ("Now the tail follows, as far as it can. Without the 2, the sum is only 6. Too little, so the front has to go on.", board(sketch([2, 3, 1, 2, 4, 3], {0: "bad", 1: "a", 2: "a", 3: "a"}, title="nums"), sum=6)),
              ("Front and tail only ever move forward. Each number comes in once and goes out at most once. That makes 2 · n steps instead of n · n.", board(sketch([2, 3, 1, 2, 4, 3], {4: "good", 5: "good"}, title="nums"), sum=7),
               ask("Why does this need positive numbers?", "taking one out always lowers the sum", ("negative numbers cannot be added", "They can, but then a longer window might have a smaller sum."), ("the sum would overflow", "That has nothing to do with the sign."))),
              label="The key insight"),
    notes={"cpp": "The largest possible sum is 100,000 · 10,000 = 10^9. That still fits into an int.", "java": "The largest possible sum is 100,000 · 10,000 = 10^9. That still fits into an int.", "python": "best starts one larger than any possible length. If it is still that at the end, nothing was found."},
    blocks={
        "start": text("An empty window", "best begins larger than any possible length."),
        "enter": text("Grow on the right", "The next number comes in."),
        "shrink": text("Shrink on the left", "The sum is enough: note the length, then try without the leftmost number.", None, "Noting the length only once at the end would miss the shortest window."),
        "done": text("The shortest length", "If the target was never reached, the answer is 0."),
        "io": text("Read the input", "Reads the numbers and the target."),
    },
    frames={"start": opening("best")(reach_start), "enter": reach_enter, "shrink": reach_shrink, "done": reach_done},
    cases=[
        case("Example", "4 and 3 are enough.", [2, 3, 1, 2, 4, 3], 7),
        case("Never enough", "Even all together are too little.", [1, 1, 1, 1], 11),
        case("One big number", "A single number reaches the target.", [1, 2, 9, 1], 8),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Minimum Window Substring
# ═════════════════════════════════════════════════════════════════════════════

def cover_view(v, left, right, **more):
    values = more.pop("values", {})
    letters = memory["letters"]
    shade = {(0, k): "good" if v.need.get(c, 0) <= 0 else "bad" for k, c in enumerate(letters)}
    return board(*window(v.s, left, right, "s", **more), counts("need: how many the window still lacks (minus: too many)", letters, [[v.need.get(c, 0) for c in letters]], ["need"], shade), missing=v.missing, best=record(v.best, len(v.s)), **values)


def cover_start(e):
    v = e.a
    begin(letters=sorted(set(v.t)), span=None)
    memory["s"], memory["t"] = v.s, v.t
    return f"The window must contain all letters of {v.t}. Note how many of each are needed. {plural(v.missing, 'letter')} {'is' if v.missing == 1 else 'are'} missing.", cover_view(v, 0, -1)


def cover_enter(e):
    v = e.a
    if v.need == e.b.need:
        return MERGE
    c = v.s[v.right]
    needed = c in memory["letters"]
    if v.missing < e.b.missing:
        said = f"{c} comes in, and it was needed. " + (f"Still missing: {plural(v.missing, 'letter')}." if v.missing else "Now nothing is missing: the window contains everything!")
    elif needed:
        said = f"{c} comes in. We already have enough of it, so now there is one more than needed."
    else:
        said = f"{c} comes in. It is not in {memory['t']}, so it does not help. Go on."
    return said, cover_view(v, v.left, v.right, enter=v.right)


def cover_record(e):
    v = e.a
    if v.best == e.b.best:
        return MERGE
    memory["span"] = v.left, v.right
    return f"{v.s[v.left:v.right + 1]} contains everything and has {plural(v.best, 'letter')}: a new record.", cover_view(v, v.left, v.right, tones=greens(v.left, v.right))


def cover_shrink(e):
    v, b = e.a, e.b
    c = v.s[b.left]
    known = c in memory["letters"]
    if v.missing:
        said = f"Try without the {c} on the left. Now {article(c)} {c} is missing, so the window has to grow again."
    elif known:
        said = f"Take out the {c} on the left. There is another {c} in the window, so nothing is missing."
    else:
        said = f"Take out the {c} on the left. Nobody needs it, so the window still contains everything."
    return (said, cover_view(v, v.left, v.right, gone=[b.left]),
            ask(f"The window {v.s[b.left:v.right + 1]} contains everything. What happens if the {c} on the left goes out?", f"{article(c)} {c} is missing" if v.missing else "nothing is missing", (("nothing is missing", f"There is no other {c} to spare.") if v.missing else (f"{article(c)} {c} is missing", "It is not needed, or there is one more of it."))) if v.right - b.left > 1 else None)


def cover_done(e):
    if e.result == "-1":
        return f"No window contains all letters of {e.b.t}. The answer is -1.", cover_view(e.b, None, None, values=dict(answer="-1"))
    a, b = memory["span"]
    return f"The end is reached. The shortest window is {e.result}.", cover_view(e.b, a, b, tones=greens(a, b), values=dict(answer=e.result))


explain(
    "Minimum Window Substring", "board", "shortest",
    plain="Which is the shortest part of s that contains all letters of t? If a letter is in t twice, it is needed twice.",
    slow="Testing every beginning and every end, and counting the letters each time: trillions of steps for 100,000 letters.",
    idea="Let the window grow on the right until it contains everything. Then let it shrink on the left as long as it still contains everything. A single number tells whether it does: how many letters are still missing.",
    recipe=dict(keep="For each letter: how many the window still needs. And how many letters are missing in total.", start="Everything is missing.", step="Take in a letter. While nothing is missing: note the window if it is the shortest, and take out the leftmost letter.",
                why="For each right border, the window shrinks as far as possible. So the shortest one is among those seen.", answer="The shortest window noted, or -1."),
    time="O(|s| + |t|)", space="O(number of different letters)", legend={**SLIDE, "bad": "goes out, or still needed", "good": "enough, or the shortest window"},
    why=intro("One number instead of a comparison.",
              ("s = ADOBECODEBANC, t = ABC. Read on until A, B and C are all there: ADOBEC. That is one window, but maybe not the shortest.", board(sketch("ADOBECODEBANC", {0: "good", 3: "good", 5: "good", 1: "a", 2: "a", 4: "a"}, title="s"), missing=0)),
              ("Now shorten it on the left. Without the A, an A is missing. So keep reading on the right until there is another A.", board(sketch("ADOBECODEBANC", {0: "bad", 3: "good", 5: "good", **{k: "a" for k in (1, 2, 4, 6, 7, 8, 9)}, 10: "now"}, title="s"), missing=0)),
              ("How do we know at once whether everything is there? Count the missing letters. It goes down when a NEEDED letter comes in, and up when a needed one goes out. Zero means: complete.", board(sketch("ADOBECODEBANC", {9: "good", 10: "good", 11: "a", 12: "good"}, title="s"), missing=0),
               ask("t = AAB, and the window is ABB. How many letters are missing?", 1, (0, "A is needed twice."), (2, "One A and one B are there."))),
              label="The key insight"),
    notes={"cpp": "need goes below 0 for letters the window has too many of. So need > 0 means: really needed.", "java": "need goes below 0 for letters the window has too many of. So need > 0 means: really needed.", "python": "need goes below 0 for letters the window has too many of. So need > 0 means: really needed."},
    blocks={
        "start": text("What is needed", "Counts the letters of t. At first, all of them are missing."),
        "enter": text("A letter comes in", "If it was still needed, one less is missing. Either way, one less is needed.", None, "Counting down missing for every letter of t would be wrong: a third A does not help if two are enough."),
        "record": text("Complete: a new record?", "Notes where the shortest window begins and how long it is."),
        "shrink": text("Take out the leftmost letter", "If it is needed again now, one letter is missing, and the loop ends."),
        "done": text("Cut it out", "Only the beginning and the length were noted, so the text is copied just once."),
        "io": text("Read the input", "Reads both texts."),
    },
    frames={"start": opening("best")(cover_start), "enter": cover_enter, "record": cover_record, "shrink": cover_shrink, "done": cover_done},
    cases=[
        case("Example", "The first window is found early, the best one only at the end.", "ADOBECODEBANC", "ABC"),
        case("A letter twice", "One A is not enough.", "ABBAAC", "AAB"),
        case("Impossible", "There is no second a.", "ab", "aa"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Subarrays with K Different Integers
# ═════════════════════════════════════════════════════════════════════════════

def kinds_view(v, left, right, **more):
    values = more.pop("values", {})
    kinds = memory["kinds"]
    return board(*window(v.nums, left, right, "nums", **more), counts("how often each number is in the window", kinds, [[v.count[x] for x in kinds]], ["count"], {(0, k): "good" for k, x in enumerate(kinds) if v.count[x]}), different=v.different, **{"at most": v.k, "blocks so far": v.pieces}, **values)


def kinds_both(e):
    begin(kinds=sorted(set(e.b.nums)), first=e.b.k, results=[])
    return MERGE


def kinds_start(e):
    v = e.a
    if hasattr(e.b, "pieces"):
        return MERGE
    memory["borders"] = {}
    if v.k == memory["first"]:
        return f"Exactly {v.k} is hard to count directly. So count twice. First: how many blocks have AT MOST {v.k} different {'number' if v.k == 1 else 'numbers'}?", kinds_view(v, 0, -1)
    return f"At most {memory['first']}: {plural(memory['results'][0], 'block')}. Second count, with a fresh window: how many blocks have at most {v.k} different {'number' if v.k == 1 else 'numbers'}?", kinds_view(v, 0, -1)


def kinds_enter(e):
    v = e.a
    if v.count == e.b.count:
        return MERGE
    new = v.different > e.b.different
    return f"{v.x} comes in" + (f", a new number. Now {v.different} different: " if new else f". It is in the window already, so still {v.different} different: ") + (f"more than {v.k}!" if v.different > v.k else "allowed."), kinds_view(v, v.left, v.right, enter=v.right)


def kinds_shrink(e):
    v, b = e.a, e.b
    x = v.nums[b.left]
    return f"Take out the {x} on the left. " + (f"It was the last {x}, so only {v.different} different {'is' if v.different == 1 else 'are'} left: allowed again." if v.different < b.different else f"But there is another {x} in the window, so still {v.different} different."), kinds_view(v, v.left, v.right, gone=[b.left])


def kinds_add(e):
    v = e.a
    size = v.right - v.left + 1
    if not size:
        return MERGE
    ends = [str(v.nums[j:v.right + 1]) for j in range(v.left, v.right + 1)]
    shown = names(ends)
    return (f"Which allowed blocks end here? The window, and everything you get by cutting it on the left: {shown}. That makes {size} more.", kinds_view(v, v.left, v.right, tones=greens(v.left, v.right)),
            ask(f"The window has {plural(size, 'number')}. How many allowed blocks end at its right border?", size, (1, "Shorter ones that end there are allowed, too."), (size * (size + 1) // 2, "That counts also blocks that end earlier. They were counted before.")) if size > 1 else None)


def kinds_total(e):
    memory["results"].append(e.a.pieces)
    return MERGE


def kinds_subtract(e):
    most, fewer = memory["results"]
    k = memory["first"]
    v = e.b
    kinds = memory["kinds"]
    memory["borders"] = {}
    return (f"{most} blocks have at most {k} different, {fewer} have at most {k - 1}. The difference has exactly {k}: {most} - {fewer} = {e.result}.",
            board(*window(v.nums, None, None, "nums"), counts("how often each number is in the window", kinds, [[None] * len(kinds)], ["count"]), answer=e.result),
            ask(f"{most} blocks have at most {k} different numbers, {fewer} have at most {k - 1}. How many have exactly {k}?", most - fewer, (most + fewer, f"Those with at most {k - 1} must be taken away."), (most, f"Among them are blocks with fewer than {k}.")))


def split(tone_a, tone_b, title):
    """All 6 blocks of 1, 2, 1 with the number of different numbers."""
    blocks = ["1", "2", "1", "1 2", "2 1", "1 2 1"]
    kinds = [1, 1, 1, 2, 2, 2]
    return board(grid("p", [blocks, kinds], title, heads=["block", "different"], tones={(r, k): t for k, d in enumerate(kinds) for r in (0, 1) if (t := tone_a if d == 1 else tone_b)}))


explain(
    "Subarrays with K Different Integers", "board", ("exactly", "at_most"),
    plain="How many blocks of neighbours contain exactly k different numbers?",
    slow="Testing every beginning and every end: 5 billion blocks for 100,000 numbers, and each needs counting.",
    idea="Exactly k is awkward for a window: if you make it shorter, it may still have k. But at MOST k is easy, because every shorter block is fine, too. And exactly k is just: at most k, minus at most k - 1.",
    recipe=dict(keep="The longest window ending here with at most k different numbers.", start="Count once with k, once with k - 1.", step="Take in a number. While there are too many different ones: take out on the left. Then add the length of the window.",
                why="If the window from left to right is fine, so is each block that begins later and ends at the same place. There are as many of them as the window is long.", answer="The first count minus the second."),
    time="O(n)", space="O(n)", legend={**SLIDE, "good": "counted"},
    why=intro("Turn a hard question into two easy ones.",
              ("1, 2, 1 has six blocks. How many of them have exactly 2 different numbers?", split(None, None, "all blocks of 1, 2, 1")),
              ("At most 2 different: all six. That is easy to count with a window, because a block inside an allowed block is always allowed.", split("good", "good", "all blocks of 1, 2, 1")),
              ("At most 1 different: three of them. Take them away: 6 - 3 = 3 blocks with exactly 2.", split("bad", "good", "all blocks of 1, 2, 1"),
               ask("40 blocks have at most 3 different numbers, 25 at most 2. How many have exactly 3?", 15, (40, "Some of them have only 1 or 2."), (65, "Subtract, do not add."))),
              label="The key insight"),
    notes={"cpp": "The numbers lie between 1 and n, so a plain vector is enough for counting.", "java": "The numbers lie between 1 and n, so a plain array is enough for counting.", "python": "The numbers lie between 1 and n, so a plain list is enough for counting."},
    blocks={
        "both": text("Two easy questions", "At most k different, and at most k - 1 different."),
        "start": text("An empty window", "A fresh one for each of the two counts."),
        "enter": text("A number comes in", "If it was not in the window, there is one more different number."),
        "shrink": text("Too many different ones", "Take out on the left until it is allowed again."),
        "add": text("Count the blocks that end here", "As many as the window is long.", "Each block has exactly one right end, so none is counted twice."),
        "total": text("This count is done", "Gives the number of blocks back."),
        "subtract": text("Take the difference", "What is left has exactly k different numbers."),
        "io": text("Read the input", "Reads the numbers and k."),
    },
    frames={"both>": kinds_both, "both": lambda e: MERGE, "start": kinds_start, "enter": kinds_enter, "shrink": kinds_shrink, "add": kinds_add, "total": kinds_total, "subtract": kinds_subtract},
    cases=[
        case("Example", "Seven blocks have exactly 2 different numbers.", [1, 2, 1, 2, 3], 2),
        case("Exactly one", "Only blocks of equal numbers count.", [1, 1, 2], 1),
        case("Too many wanted", "There are not that many different numbers.", [1, 2, 2], 3),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Sliding Window Maximum
# ═════════════════════════════════════════════════════════════════════════════

def front(v, i, gone=None, enter=None, line=None, tones=None, **values):
    nums, k = v.nums, v.k
    line = list(v.line) if line is None else line
    left = max(0, i - k + 1)
    shade = {j: "a" if j in line else "base" for j in range(left, i + 1)}
    if enter is not None:
        shade[enter] = "now"
    if gone is not None:
        shade[gone] = "bad"
    shade.update(tones or {})
    pad = [None] * (k - len(line))
    row = [[nums[j] for j in line] + pad, [*line, *pad]]
    colours = {(r, 0): "good" for r in (0, 1) if line and tones}
    out = list(v.out)
    slots = len(nums) - k + 1
    return board(*window(nums, left, i, "nums", shade), grid("line", row, "the line of candidates (front on the left)", heads=["value", "place"], tones=colours), grid("out", [*out, *[None] * (slots - len(out))], "answers"), **values)


def line_start(e):
    v = e.a
    begin()
    return "Beside the window we keep a line of candidates: numbers that can still become the largest one. It is still empty.", front(v, -1, line=[])


def line_expire(e):
    if len(e.a.line) == len(e.b.line):
        return MERGE
    v = e.a
    j = e.b.line[0]
    return f"The window moves on to place {v.i}. The {v.nums[j]} at place {j} is no longer in it, so it leaves the front of the line.", front(v, v.i, gone=j, enter=v.i)


def line_weaker(e):
    v = e.a
    j = e.b.line[-1]
    was = v.nums[j]
    return (f"{v.x} comes in, and {was} is waiting at the back of the line. " + (f"{v.x} is larger" if v.x > was else f"{v.x} is just as large") + f" and stays longer in the window. So the {was} can never be needed again: out!", front(v, v.i, gone=j, enter=v.i),
            ask(f"{v.x} comes in. Before it, a {was} is waiting. Can the {was} still become the largest?", f"no, the {v.x} is there as long as the {was}", (f"yes, when the {v.x} leaves", f"The {was} came earlier, so it leaves earlier."), ("yes, in a later window", f"Each later window with the {was} contains the {v.x}, too."))) if v.x != was else (f"{v.x} comes in, and another {was} is waiting at the back. The new one stays longer, so the old one is not needed: out!", front(v, v.i, gone=j, enter=v.i))


def line_join(e):
    v = e.a
    size = len(v.line)
    if size == 1:
        said = f"The line is empty, so {v.x} is the first in it."
    else:
        said = f"{v.x} is smaller than the {v.nums[v.line[-2]]} before it. But it stays longer, so its time may come: it joins at the back."
    return said, front(v, v.i, enter=v.i)


def line_report(e):
    v = e.a
    if v.i < v.k - 1:
        return MERGE
    j = v.line[0]
    return (f"The front of the line is the largest of the window: {v.nums[j]}." + (" No comparing needed." if v.i == v.k - 1 else ""), front(v, v.i, tones={j: "good"}),
            ask(f"The line holds {names([v.nums[q] for q in v.line])}. What is the largest number in the window?", f"{v.nums[j]}, the front", (f"{v.nums[v.line[-1]]}, the back", "The line falls from front to back.")) if len(v.line) > 1 else None)


def line_done(e):
    v = e.b
    return f"Every window has its answer: {', '.join(map(str, e.result))}.", front(v, len(v.nums) - 1, answer=" ".join(map(str, e.result)))


def queue(line, title="the line of candidates"):
    return grid("q", [*line, *[None] * (3 - len(line))], title)


explain(
    "Sliding Window Maximum", "board", "maxima",
    plain="A window of k numbers slides over a row. What is the largest number in it at each position?",
    slow="Looking through each window anew: up to 2.5 billion comparisons for 100,000 numbers.",
    idea="A number is out of the race as soon as a larger one comes in after it: the larger one stays longer, so the smaller one can never win again. Keep only those still in the race, in a line. They fall in size from front to back, so the front is always the largest.",
    recipe=dict(keep="A line of places. Their numbers get smaller from front to back.", start="An empty line.", step="Remove the front if it has left the window. Remove all at the back that are not larger than the newcomer. The newcomer joins at the back. The front is the answer.",
                why="Each number joins once and leaves once. So all loops together take at most 2 · n steps.", answer="The front of the line, for each full window."),
    time="O(n)", space="O(k)", legend={"now": "comes in", "a": "in the line", "base": "in the window, but out of the race", "bad": "leaves the line", "good": "the largest"},
    why=intro("Older and smaller: no chance.",
              ("The window holds 1, 3 and -1. Can the 1 ever become the largest? No: the 3 came later, so whenever the 1 is there, the 3 is, too.", board(sketch([1, 3, -1, -3, 5], {0: "base", 1: "a", 2: "a"}, title="nums"), queue([3, -1]))),
              ("The -1 is smaller than the 3. But it came later, so it will still be there when the 3 has gone. It stays in the race.", board(sketch([1, 3, -1, -3, 5], {1: "good", 2: "a"}, title="nums"), queue([3, -1])),
               ask("The window holds 4, 2 and 3, in this order. Who is still in the race?", "4 and 3", ("only 4", "When the 4 goes, the 3 may become the largest."), ("4, 2 and 3", "The 3 came after the 2 and is larger."))),
              ("Then a 5 comes in. It is larger than everybody in the line and stays longest. So all others leave, and the 5 is alone. That is why the line always falls from front to back.", board(sketch([1, 3, -1, -3, 5], {2: "base", 3: "base", 4: "good"}, title="nums"), queue([5]))),
              label="The key insight"),
    notes={"cpp": "A deque can remove at both ends in constant time.", "java": "An ArrayDeque can remove at both ends in constant time.", "python": "A deque can remove at both ends in constant time. list.pop(0) would move all others."},
    blocks={
        "start": text("An empty line", "It will hold places, not numbers. Only so can we tell when somebody has left the window."),
        "expire": text("Has the front left the window?", "The window moves by one, so at most one number can leave."),
        "weaker": text("Send the weaker ones away", "Everybody at the back who is not larger than the newcomer."),
        "join": text("Join at the back", "Even a small number: its time may come when the larger ones have gone."),
        "report": text("The front is the largest", "From the first full window on.", None, "For the first k - 1 numbers the window is not full yet, so there is no answer."),
        "done": text("All answers", "One for each position of the window."),
        "io": text("Read the input", "Reads the numbers and k."),
    },
    frames={"start": opening("line")(line_start), "expire": line_expire, "weaker": line_weaker, "join": line_join, "report": line_report, "done": line_done},
    cases=[
        case("Example", "Watch how the 5 empties the line.", [1, 3, -1, -3, 5, 3, 6, 7], 3),
        case("Falling numbers", "Nobody is sent away, everybody gets a turn.", [9, 7, 5, 3], 2),
        case("Window of one", "Each number is the largest of its window.", [4, 2], 1),
    ])
