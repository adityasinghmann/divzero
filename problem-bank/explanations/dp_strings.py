"""Dynamic programming on two strings, and on the two ends of one string."""
from board import NO, ask, board, grid, intro, why_tree
from dp_knapsack import upto
from dp_lines import plural
from engine import MERGE, case, explain, text

PREFIX = "Row by row, left to right. The boxes above, to the left and diagonal are finished by then."


def letters(n):
    return f"the first {n} letters" if n != 1 else "the first letter"


def table(name, title, v, rows, i, j, a, b, tones=None, **extra):
    """A table with one row per letter of a and one column per letter of b, after an empty one."""
    return board(grid(name, upto(rows, i, j), title, cols=["–", *b], heads=["–", *a], tones=tones), **extra)


def step_links(name, i, j, a=False, b=False, c=False):
    """Arrows and colours for the boxes above (a), to the left (b) and diagonal (c)."""
    from_ = [(k, p) for on, k, p in ((a, "a", (i - 1, j)), (b, "b", (i, j - 1)), (c, "c", (i - 1, j - 1))) if on]
    return dict([((i, j), "now")] + [(p, k) for k, p in from_]), [((name, *p), (name, i, j), k) for k, p in from_]


# ═════════════════════════════════════════════════════════════════════════════
# Longest Common Subsequence
# ═════════════════════════════════════════════════════════════════════════════

def lcs(v, i, j, tones=None, **extra):
    return table("length", "length[i][j]: longest common pick, i letters of a (rows), j of b (columns)", v, v.length, i, j, v.a, v.b, tones, **extra)


def lcs_same(e):
    v, i, j = e.a, e.a.i, e.a.j
    x, y = v.a[i - 1], v.b[j - 1]
    if x != y:
        return None
    d = v.length[i - 1][j - 1]
    tones, links = step_links("length", i, j, c=True)
    return (f"Both parts end in '{x}'. Use it as the last letter of the pick, and take the best of what stands before it in both: {d} + 1 = {d + 1}.",
            lcs(v, i, j, tones, links=links, now=("length", i, j), formula=f"length[{i}][{j}]@now = {d}@c + 1 = {d + 1}@now"),
            ask(f"Row and column both end in '{x}'. The diagonal box says {d}. What goes here?", d + 1,
                (d, f"The letter '{x}' itself counts as well."),
                (max(v.length[i - 1][j], v.length[i][j - 1]) + 1, "The boxes above and left may already have used one of these two letters. Only the diagonal has used neither."),
                (d + 2, f"One '{x}' from each word together make ONE common letter.")))


def lcs_differ(e):
    v, i, j = e.a, e.a.i, e.a.j
    a, b, now = v.length[i - 1][j], v.length[i][j - 1], v.length[i][j]
    tones, links = step_links("length", i, j, a=True, b=True)
    return (f"'{v.a[i - 1]}' and '{v.b[j - 1]}' differ, so they cannot both be last. Drop '{v.a[i - 1]}': {a}, above. Drop '{v.b[j - 1]}': {b}, left. Keep the larger: {now}.",
            lcs(v, i, j, tones, links=links, now=("length", i, j), formula=f"length[{i}][{j}]@now = max( {a}@a , {b}@b ) = {now}@now"),
            ask(f"'{v.a[i - 1]}' and '{v.b[j - 1]}' differ. Above says {a}, left says {b}. What goes here?", now,
                (now + 1, "Different letters add nothing. Only a match adds 1."), (min(a, b), "You may choose which letter to drop, so take the larger."),
                (a + b, "The two boxes overlap: they count many of the same letters.")))


def lcs_done(e):
    v, i, j = e.b, len(e.b.a), len(e.b.b)
    n, m, path, links, used = i, j, {(i, j): "good"}, [], []
    while i and j:
        here = (i, j)
        if v.a[i - 1] == v.b[j - 1]:
            used.insert(0, v.a[i - 1])
            i, j = i - 1, j - 1
        elif v.length[i - 1][j] >= v.length[i][j - 1]:
            i -= 1
        else:
            j -= 1
        path[(i, j)] = "good"
        links.append((("length", *here), ("length", i, j), "good"))
    out = [(f"The last corner compares both whole words. The answer is {e.result}.", lcs(v, n, m, {(n, m): "good"}, answer=e.result))]
    if used:
        out.append((f"To see the letters, walk back. Every diagonal step is a letter both words share: {''.join(used)}.",
                    lcs(v, n, m, path, links=links, answer=e.result)))
    return out


explain(
    "Longest Common Subsequence", "board", "common_length",
    plain="Cross out letters in two words until the same letters remain in both, in the same order. How many letters can you keep?",
    slow="A word of 1000 letters has 2^1000 ways to cross letters out. Comparing them all is hopeless.",
    idea="Look only at the last letters. If they are equal, keep them, and solve the rest without them. If they differ, at least one of them is useless, so "
         "drop one or the other and take the better result.",
    recipe=dict(box="length[i][j] is the best result for the first i letters of a and the first j letters of b.",
                choice="Same last letter: use it. Different: drop the last letter of a, or that of b.",
                start="Row 0 and column 0 are zeros: an empty word shares nothing.",
                order=PREFIX,
                answer="The last corner, both whole words."),
    rule="same: 1 + diagonal@c ; different: max( above@a , left@b )",
    time="O(|a| · |b|)", space="O(|a| · |b|)",
    smaller="Only the row above is read, so two rows are enough. Finding the letters themselves needs the whole table.",
    why=why_tree((2, 3), lambda q: [(q[0] - 1, q[1]), (q[0], q[1] - 1)] if q[0] and q[1] else [], lambda q: f"{q[0]},{q[1]}",
                 lambda q: f"\"{plural(q[0], 'letter')} of a, {q[1]} of b\"",
                 "Two words with no letter in common, 2 and 3 letters long. The last letters differ, so drop one from a or one from b.",
                 big=((20, 20), "two words of 20 letters")),
    notes={"cpp": "a[i - 1] is letter number i: the table counts letters, the string counts from 0.",
           "java": "a.charAt(i - 1) is letter number i: the table counts letters, the string counts from 0.",
           "python": "About a million boxes for two words of 1000 letters: around half a second."},
    blocks={
        "table": text("One box per pair of beginnings", "One extra row and column stand for \"no letters yet\". They stay 0."),
        "cells": text("Every pair of beginnings", "Longer and longer beginnings of a and b.", "Each box needs only shorter beginnings."),
        "same": text("The last letters match", "One more than the diagonal box, which has neither of the two letters.",
                     "Using a matching pair is never worse than leaving it out.",
                     "Reading the box above or left plus 1 could use one letter twice."),
        "differ": text("The last letters differ", "The better of dropping one letter or the other.",
                       "They cannot both be the last letter of the common pick, so one of them can go."),
        "done": text("Read the last corner", "Returns the length for the whole words."),
        "io": text("Read the input", "Reads both words and prints the length."),
    },
    frames={
        "table": lambda e: ("Rows are the letters of a, columns the letters of b. The first row and column mean \"nothing yet\", so they are 0.",
                            lcs(e.a, 0, e.a.m, {**{(0, j): "base" for j in range(e.a.m + 1)}, })),
        "cells": lambda e: MERGE,
        "same": lcs_same,
        "differ": lcs_differ,
        "done": lcs_done,
    },
    cases=[
        case("Example", "All of ace is hidden in abcde.", "abcde", "ace"),
        case("Order matters", "Both words have an a, a b and a c, but in a different order.", "bcab", "abc"),
        case("Nothing in common", "Every box stays 0.", "ab", "xyz"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Edit Distance
# ═════════════════════════════════════════════════════════════════════════════

def edit(v, i, j, tones=None, **extra):
    return table("edits", "edits[i][j]: steps to turn i letters of a (rows) into j letters of b (columns)", v, v.edits, i, j, v.a, v.b, tones, **extra)


def edit_table(e):
    v = e.a
    empty = board(grid("edits", [[j if i == 0 else i if j == 0 else None for j in range(v.m + 1)] for i in range(v.n + 1)],
                       "edits[i][j]: steps to turn i letters of a (rows) into j letters of b (columns)", cols=["–", *v.b], heads=["–", *v.a],
                       tones={**{(0, j): "base" for j in range(v.m + 1)}, **{(i, 0): "base" for i in range(v.n + 1)}}))
    return ("The edges need no thinking. Turning nothing into j letters takes j inserts (top row). Turning i letters into nothing takes i deletes (first column).",
            empty)


def edit_board(v, i, j, tones=None, **extra):
    """Like edit, but the first column is known from the start."""
    b = edit(v, i, j, tones, **extra)
    for k, row in enumerate(b["board"]["grids"][0]["rows"]):
        row[0] = k
    return b


def edit_same(e):
    v, i, j = e.a, e.a.i, e.a.j
    if v.a[i - 1] != v.b[j - 1]:
        return None
    d = v.edits[i - 1][j - 1]
    tones, links = step_links("edits", i, j, c=True)
    return (f"Both end in '{v.a[i - 1]}'. That letter is already right and costs nothing, so copy the diagonal box: {d}.",
            edit_board(v, i, j, tones, links=links, now=("edits", i, j), formula=f"edits[{i}][{j}]@now = {d}@c"),
            ask(f"Both parts end in '{v.a[i - 1]}'. The diagonal box says {d}. What goes here?", d, (d + 1, "Equal letters cost nothing. There is no step to pay for.")))


def edit_differ(e):
    v, i, j = e.a, e.a.i, e.a.j
    x, y, now = v.a[i - 1], v.b[j - 1], v.edits[i][j]
    tones, links = step_links("edits", i, j, True, True, True)
    low = min(v.replace, v.remove, v.insert)
    way = f"replace '{x}' by '{y}'" if low == v.replace else f"delete '{x}'" if low == v.remove else f"insert '{y}'"
    return (f"'{x}' and '{y}' differ, so one step is needed. Replace: {v.replace}, diagonal. Delete '{x}': {v.remove}, above. Insert '{y}': {v.insert}, left. "
            f"Cheapest: {way}, {low} + 1 = {now}.",
            edit_board(v, i, j, tones, links=links, now=("edits", i, j),
                       formula=f"edits[{i}][{j}]@now = 1 + min( {v.replace}@c , {v.remove}@a , {v.insert}@b ) = {now}@now"),
            ask(f"'{x}' and '{y}' differ. Diagonal {v.replace}, above {v.remove}, left {v.insert}. What goes here?", now,
                (low, "The step you make now costs 1 as well."), (max(v.replace, v.remove, v.insert) + 1, "You are free to choose, so take the cheapest."),
                (v.replace + 1, "Replacing is not the cheapest here.")))


def edit_done(e):
    v, i, j = e.b, e.b.n, e.b.m
    path, links, did = {(i, j): "good"}, [], []
    while i or j:
        here, now = (i, j), v.edits[i][j]
        if i and j and v.a[i - 1] == v.b[j - 1]:
            i, j = i - 1, j - 1
        elif i and j and v.edits[i - 1][j - 1] + 1 == now:
            did.insert(0, f"replace {v.a[i - 1]} by {v.b[j - 1]}")
            i, j = i - 1, j - 1
        elif i and v.edits[i - 1][j] + 1 == now:
            did.insert(0, f"delete {v.a[i - 1]}")
            i -= 1
        else:
            did.insert(0, f"insert {v.b[j - 1]}")
            j -= 1
        path[(i, j)] = "good"
        links.append((("edits", *here), ("edits", i, j), "good"))
    n, m = v.n, v.m
    out = [(f"The last corner turns the whole of {v.a} into {v.b}: {plural(e.result, 'step')}.", edit_board(v, n, m, {(n, m): "good"}, answer=e.result))]
    if did:
        out.append(("Which steps? Walk back. Diagonal means keep or replace, up means delete, left means insert.",
                    edit_board(v, n, m, path, links=links, answer=e.result, out=did)))
    return out


explain(
    "Edit Distance", "board", "edit_distance",
    plain="Turn one word into another. In each step you may insert a letter, delete a letter, or replace one by another. What is the smallest number of steps? "
          "Spell checkers use this to find the word you meant.",
    idea="Look at the last letters. If they are equal, they cost nothing. If not, your last step made them fit: you replaced the letter, deleted it, or "
         "inserted the missing one. Each of the three leads to a smaller problem already solved.",
    recipe=dict(box="edits[i][j] is the fewest steps to turn the first i letters of a into the first j letters of b.",
                choice="Letters equal: free. Otherwise replace (diagonal), delete (above) or insert (left), plus 1 step.",
                start="Turning nothing into j letters takes j inserts. Turning i letters into nothing takes i deletes.",
                order=PREFIX,
                answer="The last corner, both whole words."),
    rule="same: diagonal@c ; different: 1 + min( diagonal@c , above@a , left@b )",
    time="O(|a| · |b|)", space="O(|a| · |b|)",
    smaller="Only the row above is read, so two rows are enough.",
    why=why_tree((2, 2), lambda q: [(q[0] - 1, q[1]), (q[0] - 1, q[1] - 1), (q[0], q[1] - 1)] if q[0] and q[1] else [], lambda q: f"{q[0]},{q[1]}",
                 lambda q: f"\"{plural(q[0], 'letter')} into {q[1]}\"",
                 "Two words of 2 letters, all different. The last step was a delete, a replace or an insert. So there are three smaller questions.",
                 big=((15, 15), "two words of 15 letters")),
    notes={"cpp": "The names replace, remove and insert say which step each neighbour stands for.",
           "java": "The names replace, remove and insert say which step each neighbour stands for.",
           "python": "Row 0 is 0, 1, 2, ... and every other row starts with its own number. The rest is 0 until it is filled."},
    blocks={
        "table": text("The edges first", "Row 0 and column 0 count pure inserts and pure deletes.",
                      None, "Leaving the edges at 0 would make missing letters free."),
        "cells": text("Every pair of beginnings", "Longer and longer beginnings of both words."),
        "same": text("Equal letters are free", "The last letters fit already. Copy the diagonal box."),
        "differ": text("Pay one step", "Replace, delete or insert, whichever leaves the cheapest rest.",
                       "Replace deals with both letters, so go diagonal. Delete removes the letter of a, so go up. Insert supplies the letter of b, so go left."),
        "done": text("Read the last corner", "Returns the steps for the whole words."),
        "io": text("Read the input", "Reads both words and prints the number of steps."),
    },
    frames={"table": edit_table, "cells": lambda e: MERGE, "same": edit_same, "differ": edit_differ, "done": edit_done},
    cases=[
        case("Example", "Three steps: one replace and two deletes.", "horse", "ros"),
        case("Only inserts", "a is already hidden in b.", "at", "cart"),
        case("Equal words", "No step needed: follow the diagonal.", "dog", "dog"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Distinct Subsequences
# ═════════════════════════════════════════════════════════════════════════════

def spell(v, i, j, tones=None, **extra):
    b = table("ways", "ways[i][j]: ways to spell j letters of t (columns) with i letters of s (rows)", v, v.ways, i, j, v.s, v.t, tones, **extra)
    for row in b["board"]["grids"][0]["rows"]:
        row[0] = 1
    return b


def spell_skip(e):
    v, i, j = e.a, e.a.i, e.a.j
    if v.s[i - 1] == v.t[j - 1]:
        return MERGE
    a = v.ways[i - 1][j]
    tones, links = step_links("ways", i, j, a=True)
    return (f"'{v.s[i - 1]}' is not the '{v.t[j - 1]}' we need last, so it cannot help. The count stays as in the row above: {a}.",
            spell(v, i, j, tones, links=links, now=("ways", i, j), formula=f"ways[{i}][{j}]@now = {a}@a"))


def spell_use(e):
    v, i, j = e.a, e.a.i, e.a.j
    if v.s[i - 1] != v.t[j - 1]:
        return None
    a, d, now = v.ways[i - 1][j], v.ways[i - 1][j - 1], v.ways[i][j]
    x = v.s[i - 1]
    tones, links = step_links("ways", i, j, a=True, c=True)
    before = f"the letters before it must spell \"{v.t[:j - 1]}\"" if j > 1 else "nothing is needed before it"
    return (f"'{x}' is the letter we need. Do not use this one: {plural(a, 'way')}, above. Use it: {before}, {plural(d, 'way')}, diagonal. Together {now}.",
            spell(v, i, j, tones, links=links, now=("ways", i, j), formula=f"ways[{i}][{j}]@now = {a}@a + {d}@c = {now}@now"),
            ask(f"This '{x}' fits. Without it there are {plural(a, 'way')}, with it {d}. What goes here?", now,
                (d, f"Earlier letters may already spell \"{v.t[:j]}\" without this '{x}'. Those ways still count."),
                (a, f"This '{x}' opens new ways: it may be the last letter."), (a + d + 1, "The diagonal box already counts every new way.")))


def spell_done(e):
    v, n, m = e.b, e.b.n, e.b.m
    found = []

    def walk(i, j, chosen):
        if j == m:
            found.append("".join(c.upper() if k in chosen else c for k, c in enumerate(v.s)))
        elif i < n:
            if v.s[i] == v.t[j]:
                walk(i + 1, j + 1, chosen | {i})
            walk(i + 1, j, chosen)

    walk(0, 0, frozenset())
    corner = {(n, m): "good" if e.result else "bad"}
    out = [(f"The last corner counts for both whole words: {e.result}.", spell(v, n, m, corner, answer=e.result))]
    if 0 < len(found) <= 6:
        out.append(("Here they are, with the chosen letters in capitals.", spell(v, n, m, corner, answer=e.result, out=found)))
    return out


explain(
    "Distinct Subsequences", "board", "count_spellings",
    plain="Cross out letters of s so that exactly t remains. In how many different ways can you do that? Crossing out a different b counts as a different way.",
    slow="s with 1000 letters has 2^1000 choices of what to keep.",
    idea="Go through s letter by letter. A letter that is not the one needed changes nothing. If it is the needed one, there are two possibilities: ignore it, "
         "or use it as the last letter of t. Add up both.",
    recipe=dict(box="ways[i][j] is the number of ways to spell the first j letters of t with the first i letters of s.",
                choice="Ignore letter i of s, or use it as letter j of t, if they are equal.",
                start="Column 0 is all 1: spelling nothing works in one way, by crossing out everything.",
                order="Row by row. Each row reads only the row above.",
                answer="The last corner."),
    rule="ways[i][j]@now = above@a + diagonal@c (diagonal~only~if~the~letters~are~equal)",
    time="O(|s| · |t|)", space="O(|s| · |t|)",
    smaller="One row is enough if it is filled from right to left, so that a letter of s is not used twice.",
    why=why_tree((4, 2), lambda q: [(q[0] - 1, q[1]), (q[0] - 1, q[1] - 1)] if q[1] and q[0] > q[1] else [], lambda q: f"{q[0]},{q[1]}",
                 lambda q: f"\"{plural(q[0], 'letter')} of s, {q[1]} of t\"",
                 "s is aaaa, t is aa. Every letter fits, so each time: ignore the last a of s, or use it?",
                 big=((30, 15), "30 times a, spelling 15")),
    notes={"cpp": "Both numbers are below 10^9 + 7, so their sum is below 2.1 × 10^9 and still fits in int.",
           "java": "Both numbers are below 10^9 + 7, so their sum is below 2.1 × 10^9 and still fits in int.",
           "python": "The modulo keeps the numbers small. Without it they would have hundreds of digits and become slow."},
    blocks={
        "table": text("Spelling nothing", "Column 0 is 1 everywhere: keep no letter at all.",
                      "When a letter becomes the first letter of t, nothing must be spelled before it. That has to count as one way.",
                      "With 0 there, every box would be 0."),
        "cells": text("Every pair of beginnings", "One more letter of s in each row."),
        "skip": text("Ignore this letter", "All ways that worked without it still work."),
        "use": text("Use this letter", "If it is the letter needed, add the ways to spell everything before it.",
                    "The ways that use this letter and the ways that do not are different, so nothing is counted twice.",
                    "Forgetting the modulo overflows for long words."),
        "done": text("Read the last corner", "Returns the count for both whole words."),
        "io": text("Read the input", "Reads s and t and prints the count."),
    },
    frames={
        "table": lambda e: ("Rows add letters of s, columns add letters of t. Column 0 is 1: spelling nothing always works in exactly one way. In row 0 nothing "
                            "else can be spelled.", spell(e.a, 0, e.a.m, {(i, 0): "base" for i in range(e.a.n + 1)})),
        "cells": lambda e: MERGE,
        "skip": spell_skip,
        "use": spell_use,
        "done": spell_done,
    },
    cases=[
        case("Example", "Five ways to find bag inside babgbag.", "babgbag", "bag"),
        case("Repeated letters", "Choose 2 of the 3 b's: three ways.", "abbbc", "abbc"),
        case("Impossible", "The letters are there, but in the wrong order.", "gab", "bag"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Regular Expression Matching
# ═════════════════════════════════════════════════════════════════════════════

def rex(v, i, j, tones=None, **extra):
    rows = upto(v.ok, i, j)
    return board(grid("ok", rows, "ok[i][j]: do i letters of s (rows) fit j signs of the pattern (columns)?", cols=["–", *v.pattern], heads=["–", *v.s],
                      tones=tones), **extra)


def tf(x):
    return "T" if x else "F"


def rex_single(e):
    v, i, j = e.a, e.a.i, e.a.j
    if v.p == "*":
        return None
    now = v.ok[i][j]
    here = {(i, j): "now"}
    if i == 0:
        return (f"No letters, but the pattern still wants {'some letter' if v.p == '.' else repr(v.p)} at the end. That cannot fit: F.",
                rex(v, i, j, here, now=("ok", i, j)))
    c, fits = v.s[i - 1], v.p in (".", v.s[i - 1])
    if not fits:
        return (f"The pattern ends in '{v.p}', the text in '{c}'. They differ: F.", rex(v, i, j, here, now=("ok", i, j)),
                ask(f"The text part ends in '{c}', the pattern part in '{v.p}'. Can they fit?", "F", ("T", "The last signs must agree, and they do not.")))
    d = v.ok[i - 1][j - 1]
    tones, links = step_links("ok", i, j, c=True)
    said = f"The dot accepts '{c}'." if v.p == "." else f"Both end in '{c}'."
    return (f"{said} So everything depends on the rest without these two: the diagonal box, {tf(d)}.", rex(v, i, j, tones, links=links, now=("ok", i, j)),
            ask(f"'{v.p}' accepts '{c}'. The diagonal box says {tf(d)}. What goes here?", tf(now),
                (tf(not now), "The last signs fit, but the parts before them must fit as well." if not now else "The last signs fit and the rest fits: that is all it takes.")))


def rex_star(e):
    v, i, j = e.a, e.a.i, e.a.j
    if v.p != "*":
        return MERGE
    now, none, x = v.ok[i][j], v.ok[i][j - 2], v.x
    name = "any letter" if x == "." else f"'{x}'"
    tones, links = {(i, j): "now", (i, j - 2): "b"}, [(("ok", i, j - 2), ("ok", i, j), "b")]
    said = f"{x}* means {name}, zero or more times. Zero times: forget {x}*, look 2 to the left: {tf(none)}. "
    if i == 0:
        said += "With no letters, zero times is the only possibility." + (" T." if now else " F.")
    elif x in (".", v.s[i - 1]):
        up = v.ok[i - 1][j]
        tones[(i - 1, j)] = "a"
        links.append((("ok", i - 1, j), ("ok", i, j), "a"))
        said += f"Once more: it takes '{v.s[i - 1]}' and stays, look above: {tf(up)}. Together {tf(now)}."
    else:
        said += f"It cannot take '{v.s[i - 1]}', so that is all: {tf(now)}."
    return (said, rex(v, i, j, tones, links=links, now=("ok", i, j),
                      formula=f"ok[{i}][{j}]@now = {tf(none)}@b" + (f" or {tf(v.ok[i - 1][j])}@a" if (i - 1, j) in tones else "") + f" = {tf(now)}@now"),
            ask(f"{x}* may take nothing (2 to the left: {tf(none)})" + (f" or take '{v.s[i - 1]}' (above: {tf(v.ok[i - 1][j])})" if (i - 1, j) in tones else "")
                + ". What goes here?", tf(now), (tf(not now), "One T is enough: either possibility may be used." if now else "Neither possibility works."))
            if i else None)


def rex_done(e):
    v, n, m = e.b, e.b.n, e.b.m
    return (f"The last corner compares the whole text with the whole pattern: {tf(e.result)}, so the answer is {'true' if e.result else 'false'}.",
            rex(v, n, m, {(n, m): "good" if e.result else "bad"}, answer="true" if e.result else "false"))


explain(
    "Regular Expression Matching", "board", "matches",
    plain="A pattern describes texts. A letter stands for itself, a dot for any letter, and a star says: the sign before me may appear any number of times, even "
          "zero. Does the pattern fit the whole text?",
    slow="The star makes it hard: nobody knows how many letters it should take. Trying every number for every star explodes.",
    idea="Compare from the end. A letter or a dot must fit the last letter. A star has just two possibilities: it takes nothing, and vanishes together with "
         "the sign before it, or it takes one more letter and stays. Never decide how many: one letter at a time is enough.",
    recipe=dict(box="ok[i][j] says whether the first i letters of s fit the first j signs of the pattern.",
                choice="For a star: take nothing (2 boxes to the left) or take one letter and stay (the box above).",
                start="ok[0][0] = T: an empty text fits an empty pattern.",
                order=PREFIX,
                answer="The last corner."),
    rule="letter~or~dot: diagonal@c if it fits ; star: two~left@b or above@a (if~it~fits)",
    time="O(|s| · |pattern|)", space="O(|s| · |pattern|)",
    smaller="Only the row above is read, so two rows are enough.",
    why=intro("What a star really means.",
              ("The pattern a* and the text aaa. How many a's should the star take? Do not decide. Take one, and ask again.",
               board(grid("s", list("aaa"), "text"), grid("p", ["a", "*", NO], "pattern", tones={0: "a", 1: "a"}))),
              ("The star takes the last a and stays. What is left: aa and still a*.",
               board(grid("s", list("aaa"), "text", tones={2: "good"}), grid("p", ["a", "*", NO], "pattern", tones={0: "a", 1: "a"}))),
              ("Again, and again. Now the text is empty and a* is still there.",
               board(grid("s", list("aaa"), "text", tones={0: "good", 1: "good", 2: "good"}), grid("p", ["a", "*", NO], "pattern", tones={0: "a", 1: "a"}))),
              ("Now the star takes nothing. a* disappears, and both sides are empty: it fits. Two simple moves cover every possible number of a's.",
               board(grid("s", list("aaa"), "text", tones={0: "good", 1: "good", 2: "good"}), grid("p", ["a", "*", NO], "pattern", tones={0: "out", 1: "out"})),
               ask("The text is used up, but a* remains. Does it still fit?", "yes", ("no", "A star may take zero letters, so a* can simply vanish."))),
              label="The star"),
    notes={"cpp": "A star never comes first in a pattern, so pattern[j - 2] always exists.",
           "java": "A star never comes first in a pattern, so charAt(j - 2) always exists.",
           "python": "x in (\".\", s[i - 1]) asks both questions at once: is it a dot, or the same letter?"},
    blocks={
        "table": text("Nothing fits nothing", "All boxes start as F, except the first."),
        "cells": text("Every pair of beginnings", "Row 0 is included: an empty text can fit a pattern such as a*b*.",
                      None, "Starting the rows at 1 forgets that stars may take nothing."),
        "star": text("A star: nothing, or one more", "Either the star and its sign vanish, or they take the last letter and stay for more.",
                     "Staying in the same column is what allows the star to take many letters, one row at a time.",
                     "The star belongs to the sign before it. Alone it means nothing."),
        "single": text("A letter or a dot", "It must fit the last letter, and everything before must fit too."),
        "done": text("Read the last corner", "Returns whether the whole text fits the whole pattern."),
        "io": text("Read the input", "Reads the text and the pattern."),
    },
    frames={
        "table": lambda e: ("Rows add letters of the text, columns add signs of the pattern. An empty text fits an empty pattern: T.", rex(e.a, 0, 0, {(0, 0): "base"})),
        "cells": lambda e: MERGE,
        "star": rex_star,
        "single": rex_single,
        "done": rex_done,
    },
    cases=[
        case("Example", "c* takes nothing, a* takes both a's.", "aab", "c*a*b"),
        case("Dot and star", ".* can swallow anything, as long as the end fits.", "abc", ".*c"),
        case("Not the whole text", "The pattern has to cover every letter.", "aa", "a"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Longest Palindromic Substring
# ═════════════════════════════════════════════════════════════════════════════

def mirror(v, tones, **extra):
    n = len(v.s)
    best = v.s[v.best_start:v.best_start + v.best_length]
    return board(grid("s", list(v.s), "s", cols=range(n), tones=tones), best=best or "none yet", **extra)


def mirror_centre(e):
    v = e.a
    if not hasattr(v, "right") or getattr(e.b, "centre", None) == v.centre:
        return MERGE
    if v.left == v.right:
        return MERGE if v.n == 1 else (f"New centre: the letter '{v.s[v.left]}' at index {v.left}. A single letter always mirrors itself.", mirror(v, {v.left: "now"}))
    return (f"New centre: the gap between index {v.left} and {v.right}. Palindromes of even length have their middle between two letters.",
            mirror(v, {v.left: "now", v.right: "now"}))


def mirror_grow(e):
    b, a = e.b, e.a
    l, r = b.left, b.right
    if l == r and a.left != l:
        return MERGE
    if a.left != l:
        inside = {k: "good" for k in range(l + 1, r)}
        return (f"'{b.s[l]}' on the left, '{b.s[r]}' on the right: equal. The palindrome grows to {b.s[l:r + 1]}. Look one step further out.",
                mirror(b, {**inside, l: "a", r: "a"}), ask(f"Compare index {l} and index {r}: '{b.s[l]}' and '{b.s[r]}'. Does the palindrome grow?", "yes",
                                                            ("no", "The letters are equal, and everything between them is a palindrome already.")))
    inside = {k: "good" for k in range(l + 1, r)}
    if l < 0 or r >= b.n:
        return ("The end of the string is reached, so it cannot grow further.", mirror(b, inside)) if r - l - 1 > 1 else MERGE
    return (f"'{b.s[l]}' and '{b.s[r]}' differ. Stop: whatever lies further out, these two would still be inside.", mirror(b, {**inside, l: "bad", r: "bad"}))


def mirror_keep(e):
    if e.a.best_length == e.b.best_length:
        return MERGE
    v = e.a
    found = v.s[v.best_start:v.best_start + v.best_length]
    if v.best_length == 1:
        return (f"The first palindrome is a single letter: {found}. Remember it.", mirror(v, {v.best_start: "good"}))
    return (f"{found} has length {v.best_length}. That beats {e.b.best_length}, so remember it.", mirror(v, {k: "good" for k in range(v.best_start, v.best_start + v.best_length)}))


explain(
    "Longest Palindromic Substring", "board", "longest_palindrome",
    plain="A palindrome reads the same in both directions, like noon. Find the longest piece of the text that is one. The letters must stand next to each other.",
    slow="A text of 1000 letters has about 500,000 pieces. Checking each from the outside in takes over 100 million comparisons, and compares the same middles again and again.",
    idea="A palindrome grows from its middle. If a piece is a palindrome and the two letters around it are equal, the larger piece is one too. So start at every "
         "possible middle and grow outwards as long as the letters match.",
    recipe=dict(box="One yes or no per piece: does s[left..right] read the same both ways?",
                choice="No choice, but a rule: the ends must be equal, and the inside must be a palindrome.",
                start="A single letter is a palindrome. So is the empty gap between two letters.",
                order="From the inside out. That is why no table is needed: the smaller piece was checked one step ago.",
                answer="The longest piece that got a yes. The first one, if several are equally long."),
    rule="palindrome(left,~right)@now = ends~are~equal@a and palindrome(left+1,~right-1)@good",
    time="O(n²)", space="O(1)",
    smaller="The usual table keeps a yes or no for all 500,000 pieces. Growing from the middle asks the same questions in an order that needs only the last answer.",
    why=intro("Why growing beats checking.",
              ("Is racecar a palindrome? Checking from outside compares r and r, a and a, c and c.",
               board(grid("s", list("racecar"), "s", cols=range(7), tones={0: "a", 6: "a", 1: "b", 5: "b", 2: "c", 4: "c"}))),
              ("Then you check aceca, and compare a with a and c with c again. Then cec: c with c a third time. The middle is checked over and over.",
               board(grid("s", list("racecar"), "s", cols=range(7), tones={1: "bad", 5: "bad", 2: "bad", 4: "bad"}))),
              ("Start in the middle instead. e is fine. c = c, so cec is fine. a = a, so aceca is fine. r = r, done. Three comparisons for all four pieces.",
               board(grid("s", list("racecar"), "s", cols=range(7), tones={3: "now", 2: "good", 4: "good", 1: "good", 5: "good", 0: "good", 6: "good"})),
               ask("You know that aceca is a palindrome. What do you still have to compare to check racecar?", "only r and r",
                   ("all letters", "The inside is known already. That is the whole trick."))),
              label="The key insight"),
    notes={"cpp": "There are 2n - 1 middles: n letters and n - 1 gaps. Even numbers are letters, odd ones are gaps.",
           "java": "There are 2n - 1 middles: n letters and n - 1 gaps. Even numbers are letters, odd ones are gaps.",
           "python": "There are 2n - 1 middles: n letters and n - 1 gaps. Even numbers are letters, odd ones are gaps."},
    blocks={
        "start": text("Nothing found yet", "Remembers where the best piece starts and how long it is."),
        "centre": text("Every possible middle", "n letters and the n - 1 gaps between them.",
                       "Every palindrome has exactly one middle, so none can be missed.",
                       "Using only the letters as middles misses every palindrome of even length, such as noon."),
        "grow": text("Grow while the ends match", "Moves left and right one step outwards as long as both exist and are equal.",
                     "The inside is known to be a palindrome, so only the two new letters need a look."),
        "keep": text("A new record?", "When the loop stops, left and right stand just outside the palindrome.",
                     "Going from left to right and replacing only on a strictly larger length keeps the leftmost of equally long ones.",
                     "The length is right - left - 1, not right - left + 1, because both pointers have moved one step too far."),
        "done": text("Cut it out", "Returns the best piece."),
        "io": text("Read the input", "Reads the text and prints the palindrome."),
    },
    frames={
        "start": lambda e: ("Every letter and every gap between two letters can be the middle of a palindrome. Try them all.", mirror(e.a, {})),
        "centre": mirror_centre,
        "grow": mirror_grow,
        "keep": mirror_keep,
        "done": lambda e: (f"Every middle has been tried. The longest palindrome is {e.result}.",
                           mirror(e.b, {k: "good" for k in range(e.b.best_start, e.b.best_start + e.b.best_length)}, answer=e.result)),
    },
    cases=[
        case("Example", "bab and aba are equally long. The one further left is printed.", "babad"),
        case("Even length", "The middle of noon lies between the two o's.", "snoon"),
        case("One letter", "A single letter is a palindrome.", "z"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Longest Palindromic Subsequence
# ═════════════════════════════════════════════════════════════════════════════

def triangle(v, l, r, tones=None, **extra):
    n = len(v.s)
    rows = [[NO if j < i else 1 if i == j else (v.keep[i][j] if i > l or (i == l and j <= r) else None) for j in range(n)] for i in range(n)]
    return board(grid("keep", rows, "keep[l][r]: how many letters of s[l..r] can stay", cols=[f"{c}{i}" for i, c in enumerate(v.s)],
                      heads=[f"{c}{i}" for i, c in enumerate(v.s)], tones=tones), **extra)


def triangle_same(e):
    v, l, r = e.a, e.a.l, e.a.r
    if v.s[l] != v.s[r]:
        return None
    inside = v.keep[l + 1][r - 1]
    near = r == l + 1
    tones = {(l, r): "now", **({} if near else {(l + 1, r - 1): "c"})}
    return (f"s[{l}..{r}] is \"{v.s[l:r + 1]}\". Both ends are '{v.s[l]}', so keep both, " + ("with nothing between them: 2." if near else
            f"around the best of the inside \"{v.s[l + 1:r]}\": {inside} + 2 = {inside + 2}."),
            triangle(v, l, r, tones, links=[] if near else [(("keep", l + 1, r - 1), ("keep", l, r), "c")], now=("keep", l, r),
                     formula=f"keep[{l}][{r}]@now = {inside}@c + 2 = {inside + 2}@now"),
            ask(f"\"{v.s[l:r + 1]}\" begins and ends with '{v.s[l]}'. The inside keeps {inside}. What goes here?", inside + 2,
                (inside + 1, "Both ends stay, so two letters are added."), (r - l + 1, "Not everything inside can stay.")))


def triangle_differ(e):
    v, l, r = e.a, e.a.l, e.a.r
    a, b, now = v.keep[l + 1][r], v.keep[l][r - 1], v.keep[l][r]
    return (f"s[{l}..{r}] is \"{v.s[l:r + 1]}\". The ends '{v.s[l]}' and '{v.s[r]}' differ, so one must go. Without the first: {a}, below. Without the last: {b}, left. "
            f"Keep the larger: {now}.",
            triangle(v, l, r, {(l, r): "now", (l + 1, r): "a", (l, r - 1): "b"}, now=("keep", l, r),
                     links=[(("keep", l + 1, r), ("keep", l, r), "a"), (("keep", l, r - 1), ("keep", l, r), "b")],
                     formula=f"keep[{l}][{r}]@now = max( {a}@a , {b}@b ) = {now}@now"),
            ask(f"\"{v.s[l:r + 1]}\": the ends differ. Below says {a}, left says {b}. What goes here?", now,
                (now + 1, "Nothing is added when the ends differ."), (min(a, b), "You choose which end to drop, so take the better one."),
                (a + b, "Both boxes describe overlapping pieces. They cannot be added.")))


def triangle_done(e):
    v, n = e.b, len(e.b.s)
    l, r, path, links, left, right = 0, n - 1, {(0, n - 1): "good"}, [], "", ""
    while l < r:
        here = (l, r)
        if v.s[l] == v.s[r]:
            left, right = left + v.s[l], v.s[r] + right
            l, r = l + 1, r - 1
        elif v.keep[l + 1][r] >= v.keep[l][r - 1]:
            l += 1
        else:
            r -= 1
        if l <= r:
            path[(l, r)] = "good"
            links.append((("keep", *here), ("keep", l, r), "good"))
    word = left + (v.s[l] if l == r else "") + right
    out = [(f"The top right corner covers the whole word: {e.result}.", triangle(v, 0, n - 1, {(0, n - 1): "good"}, answer=e.result))]
    if n > 1:
        out.append((f"Walk back. Every diagonal step keeps a pair of equal letters. What remains is {word}." if len(word) > 1 else
                    f"Walk back. The two ends never match, so a single letter remains: {word}.", triangle(v, 0, n - 1, path, links=links, answer=e.result)))
    return out


explain(
    "Longest Palindromic Subsequence", "board", "longest_palindrome",
    plain="Cross out letters until the rest reads the same in both directions. How many letters can stay? They need not be neighbours in the original word.",
    slow="1000 letters give 2^1000 ways to cross letters out.",
    idea="Look at both ends of the word. If they are equal, both can stay, as the outermost pair. If not, one of them has to go. Either way a shorter piece "
         "remains.",
    recipe=dict(box="keep[l][r] is the most letters that can stay in the piece from index l to index r.",
                choice="Ends equal: keep both. Different: drop the first or drop the last.",
                start="keep[i][i] = 1: a single letter is a palindrome.",
                order="From the bottom row up, each row from left to right. So the shorter pieces inside come first.",
                answer="keep[0][n-1], the top right corner: the whole word."),
    rule="same: 2 + inside@c ; different: max( below@a , left@b )",
    time="O(n²)", space="O(n²)",
    smaller="Only the row below is read, so two rows are enough. A surprising shortcut: the answer is also the longest common subsequence of the word and its reverse.",
    why=why_tree((0, 3), lambda q: [(q[0] + 1, q[1]), (q[0], q[1] - 1)] if q[0] < q[1] else [], lambda q: "abcd"[q[0]:q[1] + 1] if q[1] < 4 else f"{q}",
                 lambda q: f"\"{'abcd'[q[0]:q[1] + 1]}\"",
                 "Take abcd. The ends differ, so one of them must go: ask about bcd and about abc.",
                 big=((0, 29), "30 different letters")),
    notes={"cpp": "When l + 1 > r - 1 the piece inside is empty. That box was never filled and holds 0, which is right.",
           "java": "When l + 1 > r - 1 the piece inside is empty. That box was never filled and holds 0, which is right.",
           "python": "When l + 1 > r - 1 the piece inside is empty. That box was never filled and holds 0, which is right."},
    blocks={
        "table": text("Single letters", "The diagonal is 1. The part below it stays empty, because a piece cannot end before it begins."),
        "cells": text("Short pieces before long ones", "l goes from the end to the beginning, r from l + 1 to the end.",
                      "A piece needs the piece without its first letter (row below) and without its last letter (box to the left).",
                      "Going through l from the front reads rows that are not filled yet."),
        "same": text("Equal ends stay", "Two more than the piece inside."),
        "differ": text("Drop one end", "The better of dropping the first or the last letter.",
                       "Two different letters cannot be the outermost pair, so at least one is useless."),
        "done": text("Read the top right corner", "Returns the result for the whole word."),
        "io": text("Read the input", "Reads the word and prints the length."),
    },
    frames={
        "table": lambda e: ("A box stands for a piece of the word: the row says where it begins, the column where it ends. Single letters are on the diagonal: 1 each.",
                            triangle(e.a, e.a.n, 0, {(i, i): "base" for i in range(e.a.n)})),
        "cells": lambda e: MERGE,
        "same": triangle_same,
        "differ": triangle_differ,
        "done": triangle_done,
    },
    cases=[
        case("Example", "Four letters can stay.", "bbbab"),
        case("Far apart", "The matching letters are not next to each other.", "agbda"),
        case("All different", "Only one letter can stay.", "abc"),
        case("One letter", "Nothing to do.", "z"),
    ])
