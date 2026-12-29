"""Windows that slide over a row: of a fixed size, as long as possible, or as short as possible."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening
from window_draw import begin, sketch, window

SLIDE = {"now": "comes in", "a": "in the window", "bad": "goes out", "good": "the best window"}


def counts(title, letters, rows, heads, tones=None, name="count"):
    """A small table with one column for each letter."""
    return grid(name, rows, title, cols=letters, heads=heads, tones=tones)


# ═════════════════════════════════════════════════════════════════════════════
# Maximum Sum of K Consecutive Elements
# ═════════════════════════════════════════════════════════════════════════════

def sum_first(e):
    v = e.a
    begin(best=(0, v.k - 1))
    parts = " + ".join(str(x) if x >= 0 else f"({x})" for x in v.nums[:v.k])
    return f"Add up the first {v.k}: {parts} = {v.total}. That is the first window, and the best one so far." if v.k > 1 else f"A window of size 1: the first number, {v.total}.", board(*window(v.nums, 0, v.k - 1, "nums"), sum=v.total, best=v.best)


def sum_slide(e):
    v = e.a
    i, k = v.i, v.k
    new, old = v.nums[i], v.nums[i - k]
    before = e.b.total
    return (f"Slide by one place: {new} comes in, {old} goes out. {before} {'+' if new >= 0 else '-'} {abs(new)} {'-' if old >= 0 else '+'} {abs(old)} = {v.total}." + ((" The number in between stays, so nobody has to add it again." if k == 2 else f" The {k - 1} in between stay, so nobody has to add them again.") if k > 1 and i == k else ""),
            board(*window(v.nums, i - k + 1, i, "nums", enter=i, gone=[i - k]), sum=v.total, best=v.best),
            ask(f"The window has the sum {before}. {new} comes in, {old} goes out. What is the new sum?", v.total, (before + new, f"{old} has to be taken off."), (before - old, f"{new} has to be added.")))


def sum_record(e):
    v = e.a
    if v.total > e.b.best:
        memory["best"] = v.i - v.k + 1, v.i
        return f"{v.total} is more than {e.b.best}: a new record.", board(*window(v.nums, v.i - v.k + 1, v.i, "nums", {j: "good" for j in range(v.i - v.k + 1, v.i + 1)}), sum=v.total, best=v.best)
    return MERGE


def sum_done(e):
    a, b = memory["best"]
    return f"The window has reached the end. The best sum is {e.result}, from place {a} to place {b}.", board(*window(e.b.nums, a, b, "nums", {j: "good" for j in range(a, b + 1)}), answer=e.result)


explain(
    "Maximum Sum of K Consecutive Elements", "board", "largest_sum",
    plain="k neighbours in a row of numbers: which group of k has the largest sum?",
    slow="Adding up every group anew: up to 2.5 billion additions for 100,000 numbers.",
    idea="Two neighbouring groups are almost the same: one number leaves on the left, one comes in on the right. So the new sum is the old sum, plus the newcomer, minus the leaver. Two calculations per step, no matter how large k is.",
    recipe=dict(keep="The sum of the current window, and the best sum.", start="Add up the first k numbers.", step="Add the number that comes in, subtract the one that goes out.", why="All other numbers in the window stay the same, so their sum does too.", answer="The best sum seen."),
    time="O(n)", space="O(1)", legend=SLIDE,
    why=intro("Do not count again what has not changed.",
              ("Which 4 neighbours have the largest sum? The first group: 1 + 12 - 5 - 6 = 2.", board(sketch([1, 12, -5, -6, 50, 3], {k: "a" for k in range(4)}), sum=2)),
              ("The next group begins one place further. 12, -5 and -6 are in it again! Only the 1 has gone, and the 50 is new.", board(sketch([1, 12, -5, -6, 50, 3], {0: "bad", 1: "a", 2: "a", 3: "a", 4: "now"}), sum="2 + 50 - 1 = 51"),
               ask("The window has the sum 51. Now 3 comes in and 12 goes out. What is the new sum?", 42, (54, "The 12 has to be subtracted, too."), (39, "Only 12 goes out, not 15."))),
              ("Think of a window that slides over the row. One look at the right edge, one at the left edge. With k = 50,000 it is still only two numbers per step.", board(sketch([1, 12, -5, -6, 50, 3], {k: "good" for k in range(1, 5)}), best=51)),
              label="The key insight"),
    notes={"cpp": "100,000 · 10^6 does not fit into an int, so the sum is a long long.", "java": "100,000 · 10^6 does not fit into an int, so the sum is a long.", "python": "sum(nums[:k]) is needed only once, for the first window."},
    blocks={
        "first": text("The first window", "Adds up the first k numbers. That is also the best sum so far.", None, "Beginning with best = 0 would be wrong if all sums are negative."),
        "slide": text("Slide by one", "The newcomer is added, the one that leaves is subtracted."),
        "record": text("A new record?", "Compares the sum with the best one."),
        "done": text("The best sum", "Every window has been seen once."),
        "io": text("Read the input", "Reads the numbers and k."),
    },
    frames={"first": opening("best")(sum_first), "slide": sum_slide, "record": sum_record, "done": sum_done},
    cases=[
        case("Example", "The 50 makes the difference.", [1, 12, -5, -6, 50, 3], 4),
        case("All negative", "The best sum is negative, too.", [-4, -1, -3, -2], 2),
        case("The whole row", "Only one window.", [3, 5], 2),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Permutation in String
# ═════════════════════════════════════════════════════════════════════════════

def tally(v):
    pick = lambda table: {c: table[ord(c) - 97] for c in memory["letters"]}
    return pick(v.need), pick(v.have)


def perm_view(v, left, right, **more):
    need, have = tally(v)
    letters = memory["letters"]
    same = {(1, k): "good" if need[c] == have[c] else "bad" for k, c in enumerate(letters)}
    values = more.pop("values", {})
    return board(*window(v.text, left, right, "text", **more), counts("how often each letter occurs", letters, [[need[c] for c in letters], [have[c] for c in letters]], ["pattern", "window"], same), **values)


def perm_start(e):
    v = e.a
    begin(letters=sorted(set(v.pattern + v.text)))
    return f"Count the letters of {v.pattern}. A rearrangement has the same letters equally often, only in another order. So we look for {plural(len(v.pattern), 'neighbour')} in the text with exactly these counts.", perm_view(v, None, None)


def perm_leave(e):
    v = e.a
    i, k = v.i, v.size
    if i < k:
        if i == k - 1:
            return f"{v.c} comes in. Now the window has {plural(k, 'letter')} for the first time.", perm_view(v, 0, i, enter=i)
        return f"{v.c} comes in. The window has {plural(i + 1, 'letter')}, it is still growing.", perm_view(v, 0, i, enter=i)
    old = v.text[i - k]
    return (f"{v.c} comes in, {old} goes out." + (" The same letter, so no count changes." if old == v.c else ""), perm_view(v, i - k + 1, i, enter=i, gone=[i - k]),
            ask(f"The window has {k} letters. {v.c} comes in. Which letter goes out?", old, (v.text[i - 1], "The window loses the letter at its left edge."), (v.text[i - k + 1], "One place further left.")))


def perm_compare(e):
    v = e.a
    if not e.returned:
        return MERGE
    i, k = v.i, v.size
    return f"All counts are equal. So {v.text[i - k + 1:i + 1]} is a rearrangement of {v.pattern}: true.", perm_view(v, i - k + 1, i, tones={j: "good" for j in range(i - k + 1, i + 1)}, values=dict(answer="true"))


explain(
    "Permutation in String", "board", "contains_permutation",
    plain="Does the text contain a block that has exactly the letters of the pattern, in any order?",
    slow="Building every order of the pattern and searching for each: already 20 different letters have more than 2 quintillion orders.",
    idea="The order does not matter, only HOW OFTEN each letter occurs. So slide a window with the length of the pattern over the text and keep a tally of its letters. One letter comes in, one goes out. If the tally equals that of the pattern, you have found it.",
    recipe=dict(keep="Two tallies: the pattern's, and the window's.", start="Count the pattern. The window is empty.", step="Count the newcomer. If the window is too long, uncount the letter on the left. Compare.",
                why="Two words are rearrangements of each other exactly if their tallies are equal.", answer="true, as soon as the tallies are equal."),
    time="O(26 · n)", space="O(26)", legend={**SLIDE, "good": "equal, or found", "bad": "goes out, or not equal"},
    why=intro("Forget the order, count.",
              ("Look for ab in eidbaooo. ab and ba both count. For a longer pattern there are far too many orders to try.", board(sketch("eidbaooo", title="text"))),
              ("But all of them have something in common: one a and one b. So do not compare words, compare tallies.", board(sketch("eidbaooo", {3: "good", 4: "good"}, title="text"), a="1 time", b="1 time"),
               ask("Which of these is a rearrangement of aab?", "aba", ("abb", "Two b, but only one is needed."), ("ab", "One a is missing."))),
              ("And the tally of the next window is almost the same as this one. One letter in, one letter out: two changes, however long the pattern is.", board(sketch("eidbaooo", {2: "bad", 3: "a", 4: "now"}, title="text"))),
              label="The key insight"),
    notes={"cpp": "== compares two vectors element by element: 26 comparisons.", "java": "Arrays.equals compares the contents. == would only compare the references.", "python": "== compares two lists element by element: 26 comparisons."},
    blocks={
        "start": text("Count the pattern", "Two tallies with a place for each letter from a to z."),
        "enter": text("A letter comes in", "Counts it for the window."),
        "leave": text("A letter goes out", "As soon as the window would be longer than the pattern, its first letter leaves."),
        "compare": text("Equal?", "If all 26 counts are equal, the window is a rearrangement of the pattern.", "A window that is still too short can never have equal counts, so no extra test is needed."),
        "done": text("Not found", "No window had the right counts."),
        "io": text("Read the input", "Reads the pattern and the text."),
    },
    frames={"start": opening("have")(perm_start), "enter": lambda e: MERGE, "leave": perm_leave, "compare": perm_compare,
            "done": lambda e: ("The end of the text is reached, and the tallies were never equal: false.", perm_view(e.b, None, None, values=dict(answer="false")))},
    cases=[
        case("Example", "The letters stand in the other order.", "ab", "eidbaooo"),
        case("Close, but apart", "a and b are never neighbours.", "ab", "aocbo"),
        case("The same letter twice", "The counts matter, not only which letters occur.", "aab", "abbaba"),
        case("The text is too short", "The window never gets long enough.", "abc", "ab"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Longest Substring Without Repeating Characters
# ═════════════════════════════════════════════════════════════════════════════

def uniq_view(v, right, enter=None, gone=(), tones=None, **values):
    last = v.last
    return board(*window(v.s, v.left, right, "s", tones, enter=enter, gone=gone), counts("last: where each character stood last", memory["chars"], [[last.get(c) for c in memory["chars"]]], ["place"], name="last"), best=v.best, **values)


def uniq_start(e):
    begin(chars=list(dict.fromkeys(e.a.s)), best=None)
    return "The window will always hold different characters. We also note for each character where it stood last.", uniq_view(e.a, -1)


def uniq_jump(e):
    v, b = e.a, e.b
    if v.left == b.left:
        return MERGE
    old = v.last[v.c]
    gone = v.s[b.left:v.left]
    return (f"{v.c} is in the window already, at place {old}. Both cannot stay. So left jumps right behind it, to place {v.left}, and {gone} {'goes' if len(gone) == 1 else 'go'} out.", uniq_view(v, v.right - 1, enter=v.right, gone=range(b.left, v.left)),
            ask(f"The window is {v.s[b.left:v.right]}, and {v.c} comes in. Where does the window have to begin?", f"at place {v.left}", (f"at place {b.left}", f"Then {v.c} would be in it twice."), (f"at place {v.right}", "That throws out more than necessary.")) if v.right != v.left else None)


def uniq_enter(e):
    v, b = e.a, e.b
    new = v.s[v.left:v.right + 1]
    outside = b.last.get(v.c)
    note = f" It stood at place {outside} before, but that is outside the window, so it does not matter." if outside is not None and outside < b.left and outside != v.left - 1 else ""
    if v.best > b.best:
        memory["best"] = v.left, v.right
    return f"{v.c} comes in.{note} The window is {new}, {plural(len(new), 'character')}." + (" A new record." if v.best > b.best else f" The record stays {v.best}."), uniq_view(v, v.right, enter=v.right)


def uniq_done(e):
    a, b = memory["best"]
    return f"The end is reached. The longest part without a repetition has {plural(e.result, 'character')}: {e.b.s[a:b + 1]}.", board(*window(e.b.s, a, b, "s", {j: "good" for j in range(a, b + 1)}), counts("last: where each character stood last", memory["chars"], [[e.b.last.get(c) for c in memory["chars"]]], ["place"], name="last"), answer=e.result)


explain(
    "Longest Substring Without Repeating Characters", "board", "longest",
    plain="How long is the longest part of a text in which no character appears twice?",
    slow="Testing every beginning and every end: 5 billion parts for 100,000 characters.",
    idea="Push a window along the text that never holds a character twice. The right border always takes one step. If the new character is in the window already, the left border jumps right behind its old place. Neither border ever goes back.",
    recipe=dict(keep="The left border, and for each character the place where it stood last.", start="An empty window.", step="Did the new character stand inside the window? Then left jumps behind that place. Take the new one in, compare the length with the record.",
                why="For each right border, the window begins as far left as possible. So the longest part is among these windows.", answer="The longest window seen."),
    time="O(n)", space="O(number of different characters)", legend=SLIDE,
    why=intro("One bad letter spoils many beginnings.",
              ("abcabcbb. Begin at a: a, ab, abc are fine. Then a comes again. The simple way: begin anew at place 1 and read bc once more.", board(sketch("abcabcbb", {0: "bad", 1: "a", 2: "a", 3: "now"}, title="s"))),
              ("But we know bc already: it has no repetition. Only the old a is in the way. So just move the left border behind it, and go on.", board(sketch("abcabcbb", {1: "a", 2: "a", 3: "now"}, title="s"), window="bca")),
              ("If the old one stands in the middle of the window, everything before it has to go as well, because the window must stay in one piece.", board(sketch("abcdcxyz", {0: "bad", 1: "bad", 2: "bad", 3: "a", 4: "now"}, title="s"), window="dc"),
               ask("The window is p q r s, and a q comes in. What is the new window?", "r s q", ("p r s q", "The window must be one piece. The p before the old q goes, too."), ("q", "r and s can stay."))),
              label="The key insight"),
    notes={"cpp": "seen->second >= left matters: an old place outside the window must not pull left back.", "java": "seen >= left matters: an old place outside the window must not pull left back.", "python": "last.get(c, -1) >= left matters: an old place outside the window must not pull left back."},
    blocks={
        "start": text("An empty window", "No character has been seen yet."),
        "jump": text("Is it in the window already?", "Then the window must begin right behind its old place.", None, "Without comparing with left, the window could grow backwards and hold repetitions again."),
        "enter": text("Take it in", "Notes its new place, and compares the length with the record."),
        "done": text("The record", "Both borders have only ever moved to the right."),
        "io": text("Read the input", "Reads the text and prints the length."),
    },
    frames={"start": opening("last")(uniq_start), "jump": uniq_jump, "enter": uniq_enter, "done": uniq_done},
    cases=[
        case("Example", "abc, and never more than that.", "abcabcbb"),
        case("An old place outside", "The last p stood before the window.", "pwwkep"),
        case("Always the same", "The window never holds more than one.", "bbb"),
        case("All different", "The whole text.", "xyz"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Longest Repeating Character Replacement
# ═════════════════════════════════════════════════════════════════════════════

def swap_view(v, right, enter=None, gone=(), tones=None, **values):
    letters = memory["letters"]
    most = max(v.count.values())
    size = right - v.left + 1
    marks_ = {(0, k): "good" for k, c in enumerate(letters) if most and v.count[c] == most}
    return board(*window(v.s, v.left, right, "s", tones, enter=enter, gone=gone), counts("how often each letter is in the window (green: most often)", letters, [[v.count[c] for c in letters]], ["count"], marks_), best=v.best, **{"to change": size - most if size > 0 else 0, "allowed": v.k}, **values)


def swap_start(e):
    begin(letters=sorted(set(e.a.s)), best=None)
    return f"A window can be turned into one single letter by keeping the most frequent letter and changing all others. {plural(e.a.k, 'change')} {'is' if e.a.k == 1 else 'are'} allowed.", swap_view(e.a, -1)


def swap_enter(e):
    v = e.a
    size = v.right - v.left + 1
    most = max(v.count.values())
    top = max(sorted(v.count), key=v.count.get)
    if hasattr(e.b, "c") and e.b.right == v.right and e.b.count == v.count:
        return MERGE
    if v.count == e.b.count:
        return MERGE
    fits = size - most <= v.k
    return (f"{v.c} comes in: {plural(size, 'letter')}. The most frequent one is {top}, {plural(most, 'time')}. So {size} - {most} = {size - most} would have to be changed. " + ("That is allowed." if fits else f"Too many, only {v.k} {'is' if v.k == 1 else 'are'} allowed."), swap_view(v, v.right, enter=v.right),
            ask(f"The window is {v.s[v.left:v.right + 1]}. How many letters must be changed to make all of them equal?", size - most, (most, "That is how many can stay."), (size - most + 1, "Keep the most frequent letter, change all others.")) if size > 2 else None)


def swap_shrink(e):
    v, b = e.a, e.b
    size = v.right - v.left + 1
    most = max(v.count.values())
    return f"So the window must get shorter: {v.s[b.left]} goes out on the left. Now {size} - {most} = {size - most} to change" + (", and that is allowed again." if size - most <= v.k else ", still too many."), swap_view(v, v.right, gone=[b.left])


def swap_record(e):
    v, b = e.a, e.b
    if v.best == b.best:
        return MERGE
    memory["best"] = v.left, v.right
    return MERGE if v.right < 2 else (f"{plural(v.best, 'letter')}: a new record.", swap_view(v, v.right, tones={j: "good" for j in range(v.left, v.right + 1)}))


def swap_done(e):
    a, b = memory["best"]
    part = e.b.s[a:b + 1]
    top = max(sorted(set(part)), key=part.count)
    return f"The longest window has {plural(e.result, 'letter')}: {part}. {f"With {plural(len(part) - part.count(top), 'change')} it becomes {top * len(part)}" if part.count(top) < len(part) else "It is one single letter already"}.", board(*window(e.b.s, a, b, "s", {j: "good" for j in range(a, b + 1)}), counts("how often each letter is in the window (green: most often)", memory["letters"], [[part.count(c) for c in memory["letters"]]], ["count"]), answer=e.result)


explain(
    "Longest Repeating Character Replacement", "board", "longest",
    plain="You may change k letters of a text. How long can a block of one single letter get?",
    slow="Testing every beginning and every end and counting each time: billions of steps for 100,000 letters.",
    idea="For any window, the cheapest way to make all letters equal is to keep the most frequent one and change the rest. So a window is fine if length - (count of the most frequent letter) is at most k. Push the right border on, and let the left border follow whenever that gets too much.",
    recipe=dict(keep="The window, and how often each letter is in it.", start="An empty window.", step="Take a letter in. As long as more than k letters would have to be changed: let the leftmost one out. Compare the length with the record.",
                why="If a window needs too many changes, any longer window around it does too. So the left border never has to go back.", answer="The longest window that was fine."),
    time="O(26 · n)", space="O(26)", legend={**SLIDE, "good": "most frequent, or the best window"},
    why=intro("Keep the majority, change the rest.",
              ("AABABBA, and one change. Take the window AABA. How many changes make all four equal?", board(sketch("AABABBA", {k: "a" for k in range(4)}, title="s"))),
              ("There are three A and one B. Keep the A, change the B: one change. In general: length minus the count of the most frequent letter, 4 - 3 = 1.", board(sketch("AABABBA", {0: "good", 1: "good", 2: "bad", 3: "good"}, title="s"), to_change="4 - 3 = 1"),
               ask("The window is ABBAB. How many changes does it need?", 2, (3, "Keep the three B, change the two A."), (1, "There are two A."))),
              ("One letter more: AABAB needs 5 - 3 = 2 changes, too many. So the left border moves on until it fits again.", board(sketch("AABABBA", {0: "bad", 1: "a", 2: "a", 3: "a", 4: "now"}, title="s"), to_change="5 - 3 = 2")),
              label="The key insight"),
    notes={"cpp": "max_element looks through 26 counts. That is constant, however long the text is.", "java": "The maximum of 26 counts takes constant time, however long the text is.", "python": "count holds only letters that occur in the text, so max never looks at more than 26."},
    blocks={
        "start": text("An empty window", "All counts are 0."),
        "enter": text("A letter comes in", "Counts it. Then the loop checks how many letters would have to be changed."),
        "shrink": text("Too many changes", "The leftmost letter leaves the window."),
        "record": text("A new record?", "Here the window is fine, so its length counts."),
        "done": text("The record", "The longest window that needs at most k changes."),
        "io": text("Read the input", "Reads the text and k."),
    },
    frames={"start": opening("count")(swap_start), "enter": swap_enter, "shrink": swap_shrink, "record": swap_record, "done": swap_done},
    cases=[
        case("Example", "One change turns AABA into AAAA.", "AABABBA", 1),
        case("Two changes", "The whole text becomes one letter.", "ABAB", 2),
        case("No change allowed", "Then it is the longest block that exists already.", "ABBB", 0),
    ])
