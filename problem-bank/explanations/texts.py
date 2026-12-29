"""Finding things in texts without reading them twice."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names

MATCH = {"now": "compared now", "a": "equal so far", "good": "found", "bad": "not equal", "b": "known without looking"}


def rows_of(top, pattern, offset, k, border, tones=None, below=None, **values):
    """The text (or the pattern itself) above, the pattern shifted below it. k: how many letters fit."""
    m = memory
    wide = m["wide"]
    upper = [*top, *[None] * (wide - len(top))]
    lower = [None] * wide
    for j, c in enumerate(pattern):
        if 0 <= offset + j < wide:
            lower[offset + j] = c
    fits = {offset + j: "a" for j in range(k)}
    moves = {}
    if m.get("offset") is not None and m["offset"] != offset and below is None:
        for j in range(len(pattern)):
            if offset + j < wide and m["offset"] + j < wide:
                moves[offset + j] = m["offset"] + j
    m["offset"] = offset
    extra = [grid("out", [*m["out"], *[None] * (m["slots"] - len(m["out"]))], "the places found")] if m["slots"] else []
    return board(grid("top", upper, m["title"], cols=range(wide), tones={**fits, **(tones or {})}), grid("low", lower, "the pattern below it", tones={**fits, **(tones or {})}, moves=moves),
                 grid("border", [list(pattern), [border[j] if j < m["filled"] else None for j in range(len(pattern))]], None, heads=["pattern", "border"], tones=m.get("read")), *extra, **values)


def ready(top, pattern, title, slots):
    memory.clear()
    memory.update(wide=min(13, max(len(top), len(pattern)) + max(0, len(pattern) - 1)), title=title, slots=slots, out=[], filled=1, offset=None, read=None)


def table_start(first, top_of, pattern_of, slots_of, title):
    def frame(e):
        v = e.a
        if hasattr(e.b, "border") or not hasattr(v, "border"):
            return MERGE
        p = pattern_of(v)
        ready(top_of(v), p, title, slots_of(v))
        return first(v), rows_of(p, p, 1 if len(p) > 1 else 0, 0, v.border)
    return frame


def table_shorter(pattern_of):
    def frame(e):
        v, b = e.a, e.b
        if v.k == b.k:
            return MERGE
        p = pattern_of(v)
        i = v.i
        return (f"Place {i} holds {p[i]}, but below stands {p[b.k]}. So a beginning of length {b.k + 1} does not end here. The next shorter one that still fits has the length border[{b.k - 1}] = {v.k}. Slide the pattern there.", rows_of(p, p, i - v.k, v.k, v.border, {i: "bad"}))
    return frame


def table_longer(pattern_of):
    def frame(e):
        v, b = e.a, e.b
        p = pattern_of(v)
        i = v.i
        if not hasattr(v, "i") or memory["filled"] > i:
            return MERGE
        memory["filled"] = i + 1
        if v.k > b.k:
            said = f"Place {i} holds {p[i]}, and below stands {p[b.k]}, too. So the beginning {p[:v.k]} also ends here: border[{i}] = {v.k}."
            return said, rows_of(p, p, i - b.k, b.k, v.border, {i: "now"}), ask(f"{p[:b.k] or 'Nothing'} fitted so far, and now {p[i]} equals {p[b.k]}. What is border[{i}]?", v.k, (b.k, "One more letter fits now."), (i, "It is the length of the beginning, not the place.")) if b.k else None
        return f"Place {i} holds {p[i]}, but the pattern begins with {p[0]}. No beginning ends here: border[{i}] = 0.", rows_of(p, p, i, 0, v.border, {i: "bad"})
    return frame


# ═════════════════════════════════════════════════════════════════════════════
# Find All Occurrences of a Pattern
# ═════════════════════════════════════════════════════════════════════════════

def find_scan(e):
    v = e.a
    if hasattr(e.b, "c"):
        return MERGE
    memory["filled"] = v.m
    memory["offset"] = None
    memory["phase"] = 2
    return f"The table is finished. Now lay the pattern under the text: {v.text}. The place in the text will only ever move forward.", rows_of(v.text, v.pattern, 0, 0, v.border)


def find_slide(e):
    v, b = e.a, e.b
    if v.k == b.k or v.i != b.i and hasattr(b, "i") and v.k == b.k:
        return MERGE
    p = v.pattern
    return (f"The text has {v.c} at place {v.i}, but the pattern needs {p[b.k]}. {p[:b.k]} was right, though, and it ends with its own beginning of length {v.k}" + (f", {p[:v.k]}" if v.k else "") + ". So slide the pattern. " + ("Those letters need not be compared again." if v.k else "It begins anew."), rows_of(v.text, p, v.i - v.k, v.k, v.border, {v.i: "bad", **{v.i - v.k + j: "b" for j in range(v.k)}}),
            ask(f"{p[:b.k]} fitted, then came {v.c} instead of {p[b.k]}. How far can the pattern slide?", f"until {v.k} letters fit", ("only by one place" if b.k - v.k != 1 else "back to the beginning", "The table says how much of it still fits."), ("read the text again from there", "The text is never read twice.")) if b.k > 1 else None)


def find_match(e):
    v, b = e.a, e.b
    if not hasattr(v, "c") or memory.get("seen") == v.i:
        return MERGE
    memory["seen"] = v.i
    p = v.pattern
    k = min(b.k, len(p) - 1)
    if v.k > b.k:
        return f"Place {v.i}: the text has {v.c}, and the pattern has {p[b.k]}, too. Now {plural(v.k, 'letter')} {'fits' if v.k == 1 else 'fit'}.", rows_of(v.text, p, v.i - b.k, b.k, v.border, {v.i: "now"})
    return f"Place {v.i}: the text has {v.c}, but the pattern begins with {p[0]}. Nothing fits, so go on.", rows_of(v.text, p, v.i, 0, v.border, {v.i: "bad"}) if k == 0 else None


def find_found(e):
    v, b = e.a, e.b
    if len(v.out) == len(b.out):
        return MERGE
    memory["out"] = v.out
    p = v.pattern
    at = v.out[-1]
    first = f"All {v.m} letters fit: found at place {at}!" if v.m > 1 else f"Found at place {at}!"
    seen = first, rows_of(v.text, p, at, 0, v.border, {at + j: "good" for j in range(v.m)})
    if v.m == 1 or v.i == len(v.text) - 1:
        return seen
    return [seen, (f"The next one may overlap. {'Its last letter' if v.k == 1 else f'Its last {v.k} letters'}, {p[:v.k]}, {'is' if v.k == 1 else 'are'} the beginning of the pattern as well. So slide it there, and {v.k} {'letter fits' if v.k == 1 else 'letters fit'} already." if v.k else "No end of the pattern is also its beginning, so the next one can only begin behind it.", rows_of(v.text, p, v.i + 1 - v.k, v.k, v.border, {v.i + 1 - v.k + j: "b" for j in range(v.k)}))]


def find_done(e):
    v = e.b
    return ("The text has been read once, from left to right. " + (f"The pattern begins at {names(e.result)}." if e.result else "The pattern does not occur: EMPTY.")), rows_of(v.text, v.pattern, 0, 0, v.border, answer=" ".join(map(str, e.result)) if e.result else "EMPTY")


def compare(upper, lower, offset, tones, low=None, **values):
    wide = 9
    under = [None] * wide
    for j, c in enumerate(lower):
        if offset + j < wide:
            under[offset + j] = c
    return board(grid("t", [*upper, *[None] * (wide - len(upper))], "the text", cols=range(wide), tones=tones), grid("p", under, "the pattern", tones=low if low is not None else tones), **values)


BLOCKS = {
    "shorter": text("It does not fit", "Take the next shorter beginning that ends here as well, until the letter fits or nothing is left."),
    "longer": text("One letter more", "Then the beginning that ends here is one longer. Its length goes into the table."),
}

explain(
    "Find All Occurrences of a Pattern", "board", "occurrences",
    plain="Where does a word occur in a text? All places, also those that overlap.",
    slow="Comparing the word at every place of the text: up to 2.5 billion comparisons for 100,000 letters.",
    idea="If the word fits for a while and then fails, we know what stands in the text: the beginning of the word. So nobody has to read it again. A small table tells for every beginning how much of its end is again a beginning. The word slides by exactly that much. This is the KMP algorithm.",
    recipe=dict(keep="border[i]: how long the longest beginning of the word is that also ends at place i.", start="The table for the word itself.", step="Equal? One letter more fits. Not equal? Slide the word with the help of the table, and compare the same letter of the text again.",
                why="Each sliding step uses up a letter that fitted before. So all of them together cannot be more than the letters of the text.", answer="Every place where the whole word fitted."),
    time="O(text + pattern)", space="O(pattern)", legend=MATCH,
    why=intro("Never read the text twice.",
              ("Look for abaabc. The first five letters fit, then the text has an a, but the word needs a c. The simple way: begin anew at place 1.", compare("abaabaabc", "abaabc", 0, {**{j: "a" for j in range(5)}, 5: "bad"})),
              ("But what we have just read is known: abaab. At its end stands ab, and the word begins with ab! So slide the word until its beginning lies there.", compare("abaabaabc", "abaabc", 3, {3: "b", 4: "b", 5: "now"})),
              ("The two letters need not be compared again. Go on with the same letter of the text, and this time everything fits: found at place 3.", compare("abaabaabc", "abaabc", 3, {j: "good" for j in range(3, 9)}),
               ask("abcab fitted, then came a wrong letter. How many letters fit after sliding?", 2, (0, "ab stands at the end and at the beginning."), (5, "Then the word would not have moved."))),
              label="The key insight"),
    notes={"cpp": "The variable k says how many letters fit at the moment. i only ever grows.", "java": "The variable k says how many letters fit at the moment. i only ever grows.", "python": "The variable k says how many letters fit at the moment. i only ever grows."},
    blocks={
        "start": text("The pattern against itself", "border[0] is 0: a single letter has no shorter beginning at its end."),
        **BLOCKS,
        "scan": text("Now the text", "Again with nothing that fits."),
        "slide": text("It does not fit", "Slide the pattern as little as possible, so that its beginning lies under what has been read."),
        "match": text("It fits", "One letter more."),
        "found": text("The whole pattern", "Note where it began. Then slide it, because the next one may overlap."),
        "done": text("All places", "From left to right."),
        "io": text("Read the input", "Reads the text and the pattern."),
    },
    frames={"start": table_start(lambda v: "First compare the pattern with itself, shifted by one place. For each place we want to know: how long is the longest beginning of the pattern that ends here?" if v.m > 1 else "The pattern is a single letter, so the table is trivial.", lambda v: v.text, lambda v: v.pattern, lambda v: max(1, sum(v.text.startswith(v.pattern, j) for j in range(len(v.text)))), "above: first the pattern itself, then the text"),
            "shorter": table_shorter(lambda v: v.pattern), "longer": table_longer(lambda v: v.pattern), "scan": find_scan, "slide": find_slide, "match": find_match, "found": find_found, "done": find_done},
    cases=[
        case("Example", "Three places, and they overlap.", "abababa", "aba"),
        case("Sliding", "The pattern slides after a find, and after a wrong letter.", "aabaaabaa", "aabaa"),
        case("Not there", "The letters never fit.", "abc", "d"),
        case("Longer than the text", "It cannot fit.", "ab", "abab"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Shortest Palindrome by Prepending
# ═════════════════════════════════════════════════════════════════════════════

def front_turn(e):
    v = e.a
    if not hasattr(v, "back") or hasattr(e.b, "back"):
        return MERGE
    memory.update(filled=v.n, offset=None, i=-1)
    return f"Now write s backwards: {v.back}. Lay s under it and slide. At the end we want to know how much of the beginning of s fits under the END of the backward text.", rows_of(v.back, v.s, 0, 0, v.border)


def front_slide(e):
    v, b = e.a, e.b
    if v.k == b.k:
        return MERGE
    i = memory["i"] + 1
    return f"Place {i} has {v.c}, but s needs {v.s[b.k]}. The part that fitted ends with a beginning of length {v.k}, so slide s until that one lies there.", rows_of(v.back, v.s, i - v.k, v.k, v.border, {i: "bad", **{i - v.k + j: "b" for j in range(v.k)}})


def front_match(e):
    v, b = e.a, e.b
    if not hasattr(v, "c") or memory["i"] >= v.n - 1:
        return MERGE
    memory["i"] += 1
    i = memory["i"]
    if v.k > b.k:
        return f"Place {i} has {v.c}, and s has {v.s[b.k]}, too. {plural(v.k, 'letter')} {'fits' if v.k == 1 else 'fit'}.", rows_of(v.back, v.s, i - b.k, b.k, v.border, {i: "now"})
    return f"Place {i} has {v.c}, but s begins with {v.s[0]}. Nothing fits, go on.", rows_of(v.back, v.s, i, 0, v.border, {i: "bad"})


def front_done(e):
    v = e.b
    k = v.k
    rest = v.back[:v.n - k]
    return (f"At the end {plural(k, 'letter')} of s {'fits' if k == 1 else 'fit'}: {v.s[:k]} reads the same backwards. " + (f"Only the rest, {v.s[k:]}, needs a partner in front: backwards it is {rest}. The result: {e.result}." if rest else f"That is all of s, so nothing has to be added: {e.result}."), rows_of(v.back, v.s, v.n - k, 0, v.border, {v.n - k + j: "good" for j in range(k)}, answer=e.result),
            ask(f"s is {v.s}, and {v.s[:k]} is a palindrome. What has to be put in front?", rest, (v.s[k:], "The mirror image is needed."), (v.back, "That is right, but not the shortest.")) if len(rest) > 1 else None)


def mirror(top, low, tones, **values):
    n = 7
    return board(grid("t", [*top, *[None] * (n - len(top))], "the letters", cols=range(n), tones=tones), grid("m", [*low, *[None] * (n - len(low))], "backwards"), **values)


explain(
    "Shortest Palindrome by Prepending", "board", "shortest",
    plain="Put as few letters as possible in FRONT of a word so that it reads the same forwards and backwards.",
    slow="Testing every beginning of the word whether it is a palindrome: hundreds of millions of comparisons for 50,000 letters.",
    idea="Find the longest beginning that is a palindrome already. Only what comes after it needs a mirror image in front. And a beginning is a palindrome exactly if it also stands at the end of the word written backwards. The search for that is the KMP algorithm.",
    recipe=dict(keep="border: how much of a beginning ends at each place, as in KMP.", start="The table for s.", step="Slide s under the backward text. What fits at the very end is the longest palindrome at the beginning.",
                why="The last k letters of the backward text are the first k letters of s, read backwards. If they equal the first k letters of s, these are a palindrome.", answer="The rest backwards, then s."),
    time="O(n)", space="O(n)", legend=MATCH | {"good": "the palindrome"},
    why=intro("What is a mirror image already?",
              ("abacd. In front must stand the mirror image of whatever is no palindrome yet. dcab in front would always work, but is it the shortest?", mirror("abacd", "dcaba", {})),
              ("aba at the beginning is a palindrome. So only c and d need partners: dc in front, and the result is dcabacd.", mirror("dcabacd", "dcabacd", {0: "b", 1: "b", 2: "good", 3: "good", 4: "good"})),
              ("How do we find aba quickly? Write the word backwards: dcaba. At its end stands aba, and the word begins with aba. The longest such overlap is what we need.", mirror("abacd", "dcaba", {0: "good", 1: "good", 2: "good"}),
               ask("Which beginning of aabba is the longest palindrome?", "aa", ("aabb", "Backwards that is bbaa."), ("a", "aa is longer, and it is a palindrome."))),
              label="The key insight"),
    notes={"cpp": "The table is the same as for searching a pattern.", "java": "The table is the same as for searching a pattern.", "python": "The table is the same as for searching a pattern. s[::-1] is s backwards."},
    blocks={
        "start": text("s against itself", "The table of the KMP algorithm."),
        **BLOCKS,
        "turn": text("Write s backwards", "We are looking for the longest beginning of s at its end."),
        "slide": text("It does not fit", "Slide s with the help of the table."),
        "match": text("It fits", "One letter more."),
        "done": text("Put the rest in front", "The first n - k letters of the backward text are the mirror image of the rest."),
        "io": text("Read the input", "Reads the word."),
    },
    frames={"start": table_start(lambda v: "First the table of the KMP algorithm. For each place: how long is the longest beginning of s that ends here?" if v.n > 1 else "A single letter is a palindrome already.", lambda v: v.s, lambda v: v.s, lambda v: 0, "above: first s itself, then s backwards"),
            "shorter": table_shorter(lambda v: v.s), "longer": table_longer(lambda v: v.s), "turn": front_turn, "slide": front_slide, "match": front_match, "done": front_done},
    cases=[
        case("Example", "Only one letter is missing.", "aacecaaa"),
        case("Hardly anything fits", "Only the first letter is a palindrome.", "abcd"),
        case("A palindrome already", "Nothing has to be added.", "abba"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Longest Duplicate Substring
# ═════════════════════════════════════════════════════════════════════════════

def pieces(s, at, size, tones=None, low=None, high=None, mid=None, **values):
    n = len(s)
    line = {k: "good" if k <= low else "bad" if k >= high else None for k in range(n + 1)} if low is not None else {}
    if mid is not None:
        line[mid] = "now"
    seen = memory["seen"]
    slots = memory["slots"]
    colours = {**({j: "now" for j in range(at, at + size)} if at is not None else {}), **(tones or {})}
    return board(grid("len", list(range(n + 1)), "the length: green is possible, red is not", tones=line), grid("s", list(s), "s", cols=range(n), tones=colours),
                 grid("seen", [[*[w for w, _ in seen], *[None] * (slots - len(seen))], [*[h for _, h in seen], *[None] * (slots - len(seen))]], "seen so far", heads=["piece", "hash"], tones=values.pop("marks", None)), **values)


def dup_start(e):
    v = e.a
    if hasattr(e.b, "high") or not hasattr(v, "high"):
        return MERGE
    n = len(v.s)
    memory.clear()
    memory.update(seen=[], slots=n, low=0, high=n)
    return f"Length 0 always works, length {n} never does: a text cannot occur twice in itself. In between, use binary search: if a length works, every shorter one does, too.", pieces(v.s, None, 0, None, 0, n)


def dup_middle(e):
    v = e.a
    if v.high - v.low < 2:
        return MERGE
    memory.update(low=v.low, high=v.high, mid=v.mid, seen=[])
    return f"Between {v.low} and {v.high} nothing is known. Try {v.mid}: does any piece of length {v.mid} occur twice?", pieces(v.s, None, 0, None, v.low, v.high, v.mid)


def seen_at(v, at, tones=None, marks=None, **values):
    m = memory
    return pieces(v.s, at, v.size, tones, m["low"], m["high"], m["mid"], marks=marks, **values)


def dup_first(e):
    v = e.a
    if hasattr(e.b, "seen") or not hasattr(v, "seen"):
        return MERGE
    piece = v.s[:v.size]
    memory["seen"] = [(piece, v.hash_)]
    parts = [f"{ord(c) - 96}" + (f" · {31 ** (v.size - 1 - j)}" if j < v.size - 1 else "") for j, c in enumerate(piece)]
    return f"Turn each piece into a number, its hash. a counts 1, b counts 2 …, and each place is worth 31 times the one to its right. {piece}: {' + '.join(parts) + ' = ' if v.size > 1 else ''}{v.hash_}." if v.size < 5 else f"Turn each piece into a number, its hash. {piece} has {v.hash_}.", seen_at(v, 0, None, {(0, 0): "now", (1, 0): "now"})


def dup_compare(e):
    v = e.a
    if not e.returned:
        return MERGE
    i = v.i
    j = next(j for j in v.seen[v.hash_] if v.s[j:j + v.size] == v.s[i:i + v.size])
    c = next(k for k, (_, h) in enumerate(memory["seen"]) if h == v.hash_)
    piece = v.s[i:i + v.size]
    return (f"{piece} has the hash {v.hash_}, and that one has been seen before, at place {j}. Compare the letters to be sure: equal! So length {v.size} works.", seen_at(v, i, {**{q: "a" for q in range(j, j + v.size)}, **{q: "good" for q in range(i, i + v.size)}}, {(0, c): "good", (1, c): "good"}),
            ask("Two pieces have the same hash. Are they equal for certain?", "no, compare the letters", ("yes, always", "Different pieces can have the same number by chance, though that is rare."), ("no, never", "Equal pieces always have the same hash.")))


def dup_remember(e):
    v = e.a
    i = v.i
    old, new = v.s[i - 1], v.s[i + v.size - 1]
    piece = v.s[i:i + v.size]
    if len(memory["seen"]) > i:
        return MERGE
    memory["seen"] = [*memory["seen"], (piece, v.hash_)]
    c = len(memory["seen"]) - 1
    how = f"One place further: take away the {old}, times 31, add the {new}. " if v.size > 1 else ""
    return f"{how}{piece} has the hash {v.hash_}. Not seen before, so remember it.", seen_at(v, i, None, {(0, c): "now", (1, c): "now"})


def dup_shift(e):
    v = e.a
    works = v.low == v.mid
    memory.update(seen=[], low=v.low, high=v.high)
    if works:
        return f"Length {v.mid} works, so all shorter ones do as well. Look for a longer one.", pieces(v.s, None, 0, None, v.low, v.high)
    return f"No piece of length {v.mid} occurs twice. Then no longer one can either: it would contain a repeated piece of length {v.mid}.", pieces(v.s, None, 0, None, v.low, v.high)


def dup_done(e):
    s, k = e.b.s, e.result
    if not k:
        return "No letter occurs twice, so the answer is 0.", pieces(s, None, 0, None, 0, 1, answer=0)
    a = next(i for i in range(len(s)) if s.find(s[i:i + k], i + 1) >= 0 and i + k <= len(s))
    b = s.find(s[a:a + k], a + 1)
    return f"The longest one has the length {k}: {s[a:a + k]}, at places {a} and {b}.", pieces(s, None, 0, {**{q: "good" for q in range(a, a + k)}, **{q: "now" if a <= q < a + k else "good" for q in range(b, b + k)}}, k, k + 1, answer=k)


def fruit(tones, line=None, **values):
    return board(grid("s", list("banana"), "s", cols=range(6), tones=tones), grid("n", list(range(7)), "the length: green is possible, red is not", tones=line), **values)


explain(
    "Longest Duplicate Substring", "board", ("longest", "repeated"),
    plain="Which is the longest piece of a text that occurs at least twice? The two may overlap.",
    slow="Comparing every pair of places letter by letter: 450 million pairs for 30,000 letters, and up to thousands of letters each.",
    idea="Two ideas together. First: if a piece of length 5 occurs twice, so does one of length 4. So the length can be found by binary search. Second: to test a length, turn each piece into a number, a hash. The next piece's number follows from the last one with three small calculations, and numbers can be looked up at once.",
    recipe=dict(keep="The longest length that works, the shortest one that does not, and the hashes seen for this length.", start="0 works, n does not.", step="Test the length in the middle: roll the hash over the text and look each one up.",
                why="If a longer piece occurs twice, its beginning does as well. So all lengths that work stand before all that do not.", answer="The largest length that works."),
    time="O(n log n) on average", space="O(n)", legend={"now": "this piece, or this length", "a": "seen before", "good": "found, or possible", "bad": "not possible"},
    why=intro("Binary search over the length.",
              ("In banana, an occurs twice: at places 1 and 3. Is there anything longer?", fruit({1: "good", 2: "good", 3: "a", 4: "a"}, {0: "good", 1: "good", 2: "good"})),
              ("ana occurs at places 1 and 3. They overlap in the a in the middle, and that is allowed. Every beginning of ana, that is a and an, occurs twice as well.", fruit({1: "good", 2: "good", 3: "now", 4: "a", 5: "a"}, {k: "good" for k in range(4)})),
              ("Length 4: bana, anan, nana. All different. Then nothing longer can occur twice. So possible and impossible are neatly separated, and binary search finds the border.", fruit({}, {**{k: "good" for k in range(4)}, **{k: "bad" for k in range(4, 7)}}),
               ask("A piece of length 8 occurs twice. What about length 5?", "certainly", ("only by chance", "The first 5 letters of the piece occur twice, too."), ("never", "The first 5 letters of the piece occur twice, too."))),
              label="The key insight"),
    notes={"cpp": "All values stay below 10^9 + 7, so their products fit into 64 bits.", "java": "All values stay below 10^9 + 7, so their products fit into 64 bits.", "python": "Cutting out every piece would copy 30,000 times up to 30,000 letters. The hash needs no copy."},
    blocks={
        "start": text("What is known", "Length 0 works, the whole length does not."),
        "middle": text("Try the middle", "Half of the possible lengths are gone after each test."),
        "first": text("The hash of the first piece", "top is what the leftmost letter counts. It is needed to take a letter away."),
        "roll": text("Roll on by one place", "Take the left letter away, move everything one place up, add the new letter."),
        "compare": text("Seen before?", "If the hash is known, compare the letters: two different pieces may have the same hash by chance.", None, "Trusting the hash alone would be wrong once in a while."),
        "remember": text("Remember it", "With the place where it begins."),
        "nothing": text("All different", "This length does not work."),
        "shift": text("Move a border", "Works: look for a longer one. Does not work: look for a shorter one."),
        "done": text("The longest", "low is the largest length that works."),
        "io": text("Read the input", "Reads the text."),
    },
    frames={"start": dup_start, "middle": dup_middle, "first": dup_first, "roll": lambda e: MERGE, "compare": dup_compare, "remember": dup_remember, "nothing": lambda e: MERGE, "shift": dup_shift, "done": dup_done},
    cases=[
        case("Example", "ana occurs twice, and the two overlap.", "banana"),
        case("All different", "Not even a single letter comes again.", "abcd"),
        case("Always the same", "The two pieces overlap almost completely.", "aaaa"),
    ])
