"""Arrays with a set or a dictionary: one look instead of a search."""
from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import forget, memory, names, opening


def row(nums, tones=None, title="nums", name="nums", **more):
    return grid(name, nums, title, cols=range(len(nums)), tones=tones, **more)


def seen_tones(i, now="now"):
    """Everything before place i is done, place i is looked at."""
    return {**{k: "out" for k in range(i)}, i: now}


def pairs(name, title, items, size, heads, tones=None):
    """A dictionary as two rows. items: [(key, value)]. tones: {column: tone}."""
    items = list(items)
    rows = [[k for k, _ in items] + [None] * (size - len(items)), [v for _, v in items] + [None] * (size - len(items))]
    return grid(name, rows, title, heads=heads, tones={(r, c): t for c, t in (tones or {}).items() for r in (0, 1)})


def drawers(held, looked=None, tones=None, **values):
    """Ten drawers: a number goes into the one of its last digit."""
    cells = [None] * 10
    for x in held:
        cells[x % 10] = x
    return board(grid("d", cells, "ten drawers: a number belongs in the one of its last digit", cols=range(10), tones={**(tones or {}), **({looked: "now"} if looked is not None else {})}), **values)


HASH = intro("How can a set know at once whether a number is in it?",
             ("The simple way: compare each number with every other one. For 100,000 numbers that is 5 billion comparisons. What we need is a list where one look is enough.", drawers([], to_store="47, 12, 85, 30")),
             ("Take ten drawers. Every number goes into the drawer of its last digit: 47 into drawer 7, 12 into drawer 2, and so on.", drawers([47, 12, 85, 30], tones={7: "a", 2: "a", 5: "a", 0: "a"})),
             ("Is 85 there? No searching: its last digit is 5, so if it is anywhere, it is in drawer 5. One look, and there it is.", drawers([47, 12, 85, 30], 5, looking_for=85)),
             ("Is 63 there? Drawer 3 is empty. So the answer is no, after one look, no matter how many numbers the other drawers hold.", drawers([47, 12, 85, 30], 3, looking_for=63),
              ask("Is 52 in the drawers? Where do you have to look?", "only in drawer 2", ("in all drawers", "52 ends in 2, so it could only be there."), ("only in drawer 5", "The LAST digit counts, and that is 2."))),
             ("That is a hash set. Real ones use many more drawers and a better rule than the last digit, so that hardly any drawer holds two numbers. Adding and finding take one step.",
              drawers([47, 12, 85, 30], tones={7: "good", 2: "good", 5: "good", 0: "good"})),
             label="The key insight")

# ═════════════════════════════════════════════════════════════════════════════
# Contains Duplicate
# ═════════════════════════════════════════════════════════════════════════════

def guests(e, i, tones=None, now=None, **values):
    seen = memory["seen"]
    n = len(e.a.nums)
    return board(row(e.a.nums, tones if tones is not None else seen_tones(i)), line_up("seen", "seen: the numbers so far", seen, n, {k: "c" if x == now else "a" for k, x in enumerate(seen)}), **values)


def dup_start(e):
    memory.update(seen=[], i=-1)
    return "seen is an empty set. Go through the numbers, and ask for each one: have I seen you before?", guests(e, 0, {})


def dup_check(e):
    memory["i"] += 1
    x, i = e.a.x, memory["i"]
    if not e.returned:
        return MERGE
    first = e.a.nums.index(x)
    return (f"{x}: is it in the set? Yes! It was there before, at place {first}. A duplicate, so stop: true.", guests(e, i, {**seen_tones(i), first: "c"}, x, answer="true"),
            ask(f"The set holds {names(memory['seen'])}. Now comes {x}. What happens?", "duplicate found", ("it is added", f"{x} is in the set already.")))


def dup_add(e):
    x, i = e.a.x, memory["i"]
    was = list(memory["seen"])
    memory["seen"].append(x)
    return (f"{x}: is it in the set? No. So add it" + (", and go on." if i + 1 < len(e.a.nums) else "."), guests(e, i),
            ask(f"The set holds {names(was)}. Now comes {x}. What happens?", "it is added", ("duplicate found", f"{x} is not in the set.")) if was else None)


explain(
    "Contains Duplicate", "board", "has_duplicate",
    plain="Is any number in the list more than once?",
    slow="Comparing every number with every other one: 5 billion comparisons for 100,000 numbers.",
    idea="Go through the list once and keep a set of all numbers so far. A set tells with a single look whether a number is in it. If one is, it is a duplicate.",
    recipe=dict(keep="A set with every number seen so far.", start="The set is empty.", step="Is the number in the set? Then we are done: true. Otherwise add it.",
                why="Of two equal numbers, one comes first. When the second one comes, the first is in the set.", answer="True at the first number that is in the set already. False if the list ends."),
    time="O(n)", space="O(n)", legend={"now": "this number", "a": "in the set", "c": "found again", "out": "done", "good": "stored"}, why=HASH,
    notes={"cpp": "unordered_set is a hash set. A plain set is sorted and needs about 17 steps for each look instead of one.",
           "java": "HashSet.add returns false if the number was there already, so check and add could be one line.",
           "python": "len(set(nums)) < len(nums) is even shorter, but it always reads the whole list."},
    blocks={
        "start": text("Nothing seen yet", "An empty set, and a loop over all numbers."),
        "check": text("Seen before?", "If the number is in the set, it occurs twice. The rest of the list does not matter any more.",
                      None, "Adding first and asking afterwards would find every number itself."),
        "add": text("Remember it", "The number is new so far."),
        "done": text("No duplicate", "The list is over, and every number was new."),
        "io": text("Read the input", "Reads the list and prints true or false."),
    },
    frames={"start": opening("seen")(dup_start), "check": dup_check, "add": dup_add,
            "done": lambda e: (f"The end of the list. All {len(e.b.nums)} numbers were new: false.", guests(e, len(e.b.nums) - 1, {k: "out" for k in range(len(e.b.nums))}, answer="false"))},
    cases=[
        case("Example", "The first and the last number are equal.", [1, 2, 3, 1]),
        case("All different", "The whole list has to be read.", [4, 1, 3, 2]),
        case("Side by side", "The shortest list with a duplicate.", [5, 5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Two Sum
# ═════════════════════════════════════════════════════════════════════════════

def notes_of(e, j, tones=None, hit=None, links=(), **values):
    place = memory["place"]
    n = len(e.a.nums)
    return board(row(e.a.nums, tones if tones is not None else seen_tones(j)), pairs("place", "place: which number stood where", place, n, ["number", "place"], {k: "c" if x == hit else "a" for k, (x, _) in enumerate(place)}),
                 links=links, target=e.a.target, **values)


def two_start(e):
    memory["place"] = []
    return f"Two numbers have to add up to {e.a.target}. The dictionary place will tell for every number so far where it stood. It is empty.", notes_of(e, 0, {})


def minus(a, b):
    return f"{a} - {b}" if b >= 0 else f"{a} + {-b}"


def two_check(e):
    v = e.a
    if not e.returned:
        return MERGE
    x, partner = v.x, v.target - v.x
    i, j = e.result
    return (f"{x} at place {j} needs the partner {minus(v.target, x)} = {partner}. It is in the dictionary, at place {i}! The answer is {i} {j}.",
            notes_of(e, j, {**{k: "out" for k in range(j)}, i: "good", j: "good"}, partner, [(("nums", i), ("nums", j), "good")], answer=f"{i} {j}"),
            ask(f"The target is {v.target}, and now comes {x}. Which partner do we look for?", partner, (v.target + x, f"Partner plus {x} has to give {v.target}."), (v.target, f"{x} is a part of the sum already.")))


def two_add(e):
    v = e.a
    x, partner = v.x, v.target - v.x
    memory["place"] = list(v.place.items())
    said = f"{x} at place {v.j} needs the partner {minus(v.target, x)} = {partner}. "
    said += "The dictionary is still empty. " if v.j == 0 else "It is not in the dictionary. "
    return (said + f"So write down: {x} stood at place {v.j}. Perhaps {x} is the partner of a later number.", notes_of(e, v.j),
            ask(f"The target is {v.target}, and now comes {x}. Which partner do we look for?", partner, (v.target + x, f"Partner plus {x} has to give {v.target}."), (v.target, f"{x} is a part of the sum already.")))


def shop(price, seen, tones, hit=None, **values):
    return board(grid("n", [3, 8, 5, 6], "nums", cols=range(4), tones=tones), pairs("p", "written down so far", seen, 4, ["number", "place"], {k: "c" if x == hit else "a" for k, (x, _) in enumerate(seen)}), **values)


explain(
    "Two Sum", "board", "two_sum",
    plain="Which two numbers of the list add up to the target? Give their places.",
    slow="Trying every pair: 5 billion pairs for 100,000 numbers.",
    idea="For each number you know exactly which partner it needs: target minus the number. So do not try all others. Keep a dictionary of the numbers so far with their places, and look the partner up.",
    recipe=dict(keep="A dictionary: every number so far, and where it stood.", start="It is empty.", step="Compute the partner: target - number. Is it in the dictionary? Then both places are known. Otherwise write this number down.",
                why="Of the two numbers, one comes first. When the second one comes, the first is in the dictionary.", answer="The stored place of the partner, and the place of the current number."),
    time="O(n)", space="O(n)", legend={"now": "this number", "a": "written down", "c": "the partner", "good": "the answer", "out": "done"},
    why=intro("Do not search. Know what you are looking for.",
              ("Which two numbers add up to 11? Trying every pair works, but there is a better question.", shop(11, [], {}, target=11)),
              ("Take 8. Its partner cannot be just anything: it must be 11 - 8 = 3. There is only ONE number that fits.", shop(11, [], {1: "now"}, target=11, partner=3),
               ask("The target is 11. Which partner does 5 need?", 6, (16, "The two have to give 11 together."), (5, "5 + 5 is only 10."))),
              ("So the question is: was there a 3 before? And if so, where? Write down each number with its place as you go. A dictionary finds it with one look.",
               shop(11, [(3, 0)], {0: "good", 1: "good"}, 3, target=11, answer="0 1")),
              label="The key insight"),
    notes={"cpp": "find looks without adding. place[key] would add the key if it is missing.",
           "java": "get returns null if the number is not there. That is why i is an Integer and not an int.",
           "python": "enumerate gives the place together with the number."},
    blocks={
        "start": text("Nothing written down", "An empty dictionary from number to place, and a loop over all places."),
        "check": text("Is the partner there?", "The only number that fits is target minus this one. If it was seen before, its place is known.",
                      None, "Writing the number down first would let it be its own partner: with target 6, a single 3 would count twice."),
        "add": text("Write it down", "The partner may still come. Then it will look for this number."),
        "never": text("Never reached", "The task promises that exactly one pair exists. The line is only there because the compiler wants a result.", unreached=True),
        "io": text("Read the input", "Reads the list and the target, and prints the two places."),
    },
    frames={"start": opening("place")(two_start), "check": two_check, "add": two_add},
    cases=[
        case("Example", "The pair stands further back, with a negative number.", [5, 2, 8, -4, 3], 4),
        case("Not twice the same", "3 + 3 would be 6, but there is only one 3.", [3, 2, 4], 6),
        case("Equal numbers", "Two different places may hold the same number.", [3, 3], 6),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Longest Consecutive Sequence
# ═════════════════════════════════════════════════════════════════════════════

def chain(e, tones=None, **values):
    ordered = memory["ordered"]
    done = {ordered.index(x): "out" for x in memory["done"]}
    return board(row(e.a.nums, {}), grid("set", ordered, "the set (drawn in order here, so that you can see the runs)", tones={**done, **{ordered.index(x): t for x, t in (tones or {}).items() if x in ordered}}), **values)


def run_start(e):
    memory.update(ordered=sorted(e.a.numbers), done=[])
    extra = len(e.a.nums) - len(e.a.numbers)
    return "Put all numbers into a set. " + (f"{'One duplicate disappears' if extra == 1 else str(extra) + ' duplicates disappear'}. " if extra else "") + "Now it takes one look to know whether a number is there.", chain(e, best=0)


def run_skip(e):
    x = e.a.x
    if e.a.x - 1 not in e.a.numbers:
        return MERGE
    shown = chain(e, {x: "bad", x - 1: "c"}, best=e.a.best)
    memory["done"].append(x)
    return (f"{x}: is {x - 1} in the set? Yes. So the run with {x} begins further to the left. Whoever starts there will count {x} too. Skip it.", shown,
            ask(f"Should we start counting at {x}? {x - 1} is in the set.", "no", ("yes", f"The run begins earlier. Counting from here would only give a part of it.")))


def run_best(e):
    v = e.a
    run = list(range(v.x, v.end))
    shown = chain(e, {**{x: "good" for x in run}, v.x: "now"}, best=v.best)
    memory["done"].append(v.x)
    if len(run) == 1:
        said = f"{v.x}: {v.x - 1} is not in the set, so a run begins here. But {v.end} is missing too. Length 1."
    else:
        said = f"{v.x}: {v.x - 1} is not in the set, so a run begins here. Then ask for {names(run[1:])}: {'it is there' if len(run) == 2 else 'all there'}. {v.end} is missing. Length {len(run)}."
    return (said + (" A new record." if v.best > e.b.best else ""), shown,
            ask(f"A run begins at {v.x}. How long is it?", len(run), (len(run) + 1, f"{v.end} is not in the set."), (len(run) - 1, f"Count {v.x} itself too.")))


def runs(tones, **values):
    return board(grid("s", [1, 2, 3, 4, 8, 9], "a set of numbers", tones=tones), **values)


explain(
    "Longest Consecutive Sequence", "board", "longest_run",
    plain="Which run of neighbours like 5, 6, 7, 8 is the longest one in the list? The numbers may stand anywhere, in any order.",
    slow="Sorting first works and takes O(n log n). Counting from every number takes up to 5 billion steps if the list is one long run.",
    idea="Put all numbers into a set. A run begins at a number whose left neighbour is missing. Count only from there: is the next one in the set, and the next? All other numbers are skipped at once.",
    recipe=dict(keep="A set of all numbers, and the longest run so far.", start="All numbers are in the set.", step="Is the number before it in the set? Then skip it. Otherwise count to the right until a number is missing.",
                why="Every run has exactly one beginning, so each number is counted only once.", answer="The longest run found."),
    time="O(n)", space="O(n)", legend={"now": "a beginning", "good": "the run", "bad": "not a beginning", "c": "its left neighbour", "out": "done"},
    why=intro("Where to start counting, and where not.",
              ("Two runs: 1 2 3 4 and 8 9. From each number we could count to the right: from 1 we get 4, from 2 we get 3, from 3 we get 2, from 4 we get 1.", runs({0: "good", 1: "good", 2: "good", 3: "good"})),
              ("Counting from 2, 3 and 4 is wasted: these runs are only parts of the one from 1. In a list with one long run, that waste is enormous.", runs({0: "now", 1: "bad", 2: "bad", 3: "bad"})),
              ("How do you recognize a beginning? Its left neighbour is missing. 1 is one, because there is no 0. 8 is one, because there is no 7.", runs({0: "now", 4: "now"}),
               ask("Is 3 the beginning of a run here?", "no", ("yes", "2 is in the set, so the run begins earlier."))),
              ("So count only from 1 and from 8. That makes 4 + 2 looks to the right: each number is counted once. No sorting needed.", runs({0: "now", 1: "good", 2: "good", 3: "good", 4: "now", 5: "good"}, best=4)),
              label="The key insight"),
    notes={"cpp": "The loop goes over the set, not over the list. Otherwise a number that occurs often would be counted from again and again.",
           "java": "The loop goes over the set, not over the list. Otherwise a number that occurs often would be counted from again and again.",
           "python": "The loop goes over the set, not over the list. Otherwise a number that occurs often would be counted from again and again."},
    blocks={
        "start": text("All numbers into a set", "Duplicates disappear, and asking for a number takes one step."),
        "skip": text("Is this a beginning?", "If the number before it is there, the run begins further left. Skip it.",
                     None, "Without this test the answer is still right, but a long run is counted again from each of its numbers."),
        "count": text("Count to the right", "Asks for the next number until one is missing."),
        "best": text("A new record?", "end is the first missing number, so the run has end - x numbers."),
        "done": text("The longest run", "Every beginning has been tried."),
        "io": text("Read the input", "Reads the list and prints the length."),
    },
    frames={"start": opening("best")(run_start), "skip": run_skip, "count": lambda e: MERGE, "best": run_best,
            "done": lambda e: (f"All numbers are done. The longest run has {plural(e.result, 'number')}.", chain(e, answer=e.result))},
    cases=[
        case("Example", "1, 2, 3, 4 stand anywhere in the list.", [100, 4, 200, 1, 3, 2]),
        case("Two runs", "With a gap at 5, and with duplicates.", [7, 3, 4, 7, 6, 2, 8, 3]),
        case("One number", "The shortest list.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Valid Anagram
# ═════════════════════════════════════════════════════════════════════════════

def tally(e, s_tones=None, t_tones=None, now=None, bad=False, **values):
    letters = memory["letters"]
    count = getattr(e.a, "count", {}) or {}
    return board(grid("s", list(e.a.s), "s", tones=s_tones), grid("t", list(e.a.t), "t", tones=t_tones),
                 grid("count", [count.get(c, 0) for c in letters], "count: letters of s that are still unmatched", cols=letters, tones={letters.index(now): "bad" if bad else "now"} if now else {}), **values)


def ana_length(e):
    v = e.a
    memory.update(letters=sorted(set(v.s + v.t)), k=0, m=0)
    if e.returned:
        return [("Two words are anagrams if they use the same letters equally often.", tally(e)),
                (f"{v.s} has {plural(len(v.s), 'letter')}, {v.t} has {len(v.t)}. Different lengths can never match: false.", tally(e, {k: "bad" for k in range(len(v.s))}, {k: "bad" for k in range(len(v.t))}, answer="false"))]
    return f"Both words have {plural(len(v.s), 'letter')}, so they might match. For each letter there is a counter, at 0.", tally(e)


def ana_up(e):
    if e.alone or not hasattr(e.a, "c"):
        return MERGE
    k = memory["k"]
    memory["k"] += 1
    c = e.a.c
    return f"The letter {c} of the first word: its counter goes up to {e.a.count[c]}.", tally(e, seen_tones(k), None, c)


def ana_down(e):
    if e.alone:
        return MERGE
    m = memory["m"]
    memory["m"] += 1
    c, v = e.a.c, e.a
    before = v.count[c] + 1
    full = {k: "out" for k in range(len(v.s))}
    q = ask(f"Now {c} comes in the second word. Its counter is at {before}. What does that mean?", "it finds a partner" if before else "one too many", ("one too many" if before else "it finds a partner", f"{plural(before, 'letter')} {c} of the first word {'is' if before == 1 else 'are'} still free." if before else f"No {c} of the first word is left."))
    if e.returned:
        return f"The letter {c} of the second word: its counter would go below 0. The second word has more {c} than the first. No anagram: false.", tally(e, full, seen_tones(m, "bad"), c, True, answer="false"), q
    return f"The letter {c} of the second word finds a partner: its counter goes down to {v.count[c]}.", tally(e, full, seen_tones(m), c), q


explain(
    "Valid Anagram", "board", "anagrams",
    plain="Can you build the second word from the letters of the first one, using every letter exactly once?",
    slow="Trying all orders of the letters is hopeless: 20 letters have over 10^18 orders. Sorting both words and comparing them works, in O(n log n).",
    idea="The order of the letters does not matter, only how often each one occurs. Count up for every letter of the first word, count down for the second. If a counter drops below 0, that letter is missing.",
    recipe=dict(keep="One counter for each letter of the alphabet.", start="Different lengths: false at once. Otherwise all counters are 0.", step="First word: count each letter up. Second word: count each letter down.",
                why="Both words have the same length. So if no letter is one too many, none can be missing either.", answer="False as soon as a counter drops below 0, otherwise true."),
    time="O(n)", space="O(1)", legend={"now": "this letter", "bad": "does not match", "out": "done", "good": "matched", "a": "tiles we have"},
    why=intro("Think of letter tiles, as in a word game.",
              ("Lay down the word tea with letter tiles. Can you form eat from exactly these tiles? The order plays no role, only which tiles you have.",
               board(grid("s", list("tea"), "tiles on the table"), grid("t", list("eat"), "the word to form"), grid("c", [1, 1, 1], "tiles left", cols=list("aet"), tones={0: "a", 1: "a", 2: "a"}))),
              ("Take e: one tile less. Take a, take t. In the end no tile is left, and none was missing. So it is an anagram.",
               board(grid("s", list("tea"), "tiles on the table", tones={k: "out" for k in range(3)}), grid("t", list("eat"), "the word to form", tones={k: "good" for k in range(3)}), grid("c", [0, 0, 0], "tiles left", cols=list("aet"), tones={0: "good", 1: "good", 2: "good"}))),
              ("Now try tee. The first e is there. For the second e no tile is left: the counter would drop below 0. Not an anagram.",
               board(grid("s", list("tea"), "tiles on the table"), grid("t", list("tee"), "the word to form", tones={0: "good", 1: "good", 2: "bad"}), grid("c", [1, -1, 0], "tiles left", cols=list("aet"), tones={1: "bad"})),
               ask("From the tiles t, e, a you have taken t and e. Can you take another e?", "no", ("yes", "There was only one e."))),
              label="The key insight"),
    notes={"cpp": "c - 'a' turns a letter into a number: a is 0, b is 1, z is 25.",
           "java": "c - 'a' turns a letter into a number: a is 0, b is 1, z is 25.",
           "python": "Counter(s) == Counter(t) says the same in one line, but always counts both words to the end."},
    blocks={
        "length": text("The same length?", "If not, one word has a letter that the other one lacks.",
                       None, "Without this test, ab and a would pass: no counter drops below 0, but one b is left over."),
        "up": text("Count the first word", "Every letter raises its counter."),
        "down": text("Pay with the second word", "Every letter lowers its counter. Below 0 means: this letter occurs too often.",
                     "The check happens at once, so a wrong word is often recognized after a few letters."),
        "done": text("Everything matches", "Nothing was missing, and since both words are equally long, nothing is left over."),
        "io": text("Read the input", "Reads both words and prints true or false."),
    },
    frames={"length": forget(ana_length), "up": ana_up, "down": ana_down,
            "done": lambda e: ("Every letter found a partner, and all counters are back at 0: true.", tally(e, {k: "out" for k in range(len(e.b.s))}, {k: "good" for k in range(len(e.b.t))}, answer="true"))},
    cases=[
        case("Example", "Six letters: a three times, n twice.", "banana", "nabana"),
        case("One wrong letter", "The counter for c drops below 0.", "rat", "car"),
        case("Same letters, other counts", "Both words use only a and c.", "aacc", "ccac"),
        case("Different lengths", "No counting needed.", "ab", "a"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Group Anagrams
# ═════════════════════════════════════════════════════════════════════════════

def boxes(e, k=None, now=None, order=False, **values):
    shelf = memory["shelf"]
    wide = memory["wide"]
    rows, tones = [], {}
    for r in range(memory["tall"]):
        key, words = shelf[r] if r < len(shelf) else (None, [])
        rows.append([key] + words + [None] * (wide - len(words)))
        if key is not None:
            tones[r, 0] = "c"
        if key == now and now is not None:
            tones[r, 0], tones[r, len(words)] = "now", "now"
        if order:
            tones.update({(r, c): "good" for c in range(1, len(words) + 1)})
    return board(grid("words", e.a.words, "words", tones=seen_tones(k) if k is not None else {i: "out" for i in range(len(e.a.words))} if order else {}),
                 grid("boxes", rows, "one box for each key", cols=["key"] + ["word"] * wide, tones=tones), **values)


def box_start(e):
    keys = ["".join(sorted(w)) for w in e.a.words]
    memory.update(shelf=[], k=-1, tall=len(set(keys)), wide=max(keys.count(k) for k in keys))
    return "Every box will hold one group. The label on the box is the key: the letters of the word in alphabetical order.", boxes(e)


def box_add(e):
    v = e.a
    memory["k"] += 1
    old = [k for k, _ in memory["shelf"]]
    memory["shelf"] = [(k, list(g)) for k, g in v.boxes.items()]
    new = v.key not in old
    return (f"{v.word}: its letters in order are {v.key}. " + ("There is no box with this label yet, so open one." if new else f"The box {v.key} exists already. {v.word} joins {names(memory['shelf'][old.index(v.key)][1][:-1])}."),
            boxes(e, memory["k"], v.key, formula=f"{v.word} → {v.key}@now"),
            ask(f"Which key does {v.word} get?", v.key, (v.key[::-1], "Alphabetical order, not reversed."), (v.word, "The letters have to be put in order first.") if v.word != v.key else (v.word[1:] + v.word[0], "The letters have to be put in order.")))


def box_order(e):
    if not e.returned:
        return MERGE
    memory["shelf"] = [("".join(sorted(g[0])), g) for g in e.result]
    return [("All words are in their boxes. For a unique answer, sort the words inside each box, and then the boxes by their first word.", boxes(e, order=True, out=[" ".join(g) for g in e.result]))]


explain(
    "Group Anagrams", "board", "group_anagrams",
    plain="Put words that consist of the same letters into one group: eat, tea and ate belong together.",
    slow="Comparing every word with every other one: 50 million comparisons for 10,000 words, each of them letter by letter.",
    idea="Give every word a label that is equal exactly for anagrams: its letters in alphabetical order. eat, tea and ate all get the label aet. A dictionary collects the words with the same label in one box.",
    recipe=dict(keep="A dictionary: for each label, the list of its words.", start="No boxes yet.", step="Sort the letters of the word. That is the label. Put the word into the box with this label.",
                why="Two words have the same sorted letters exactly when they are anagrams.", answer="The boxes, sorted as the task demands."),
    time="O(all letters · log word length)", space="O(all letters)", legend={"now": "this word and its box", "c": "labels", "good": "finished groups", "out": "done"},
    why=intro("A name that all anagrams share.",
              ("Do eat, tea and tan belong together? You could compare each pair letter by letter. With many words that takes forever.", board(grid("w", ["eat", "tea", "tan"], "words"), grid("k", [None] * 3, "letters in order"))),
              ("Better: give each word a label. Put its letters in alphabetical order. eat becomes aet, and so does tea. tan becomes ant.",
               board(grid("w", ["eat", "tea", "tan"], "words"), grid("k", ["aet", "aet", "ant"], "letters in order", tones={0: "good", 1: "good", 2: "c"})),
               ask("Which label does ate get?", "aet", ("ate", "Alphabetical order: a, e, t."), ("ant", "ate has no n."))),
              ("Equal labels, same group. Now no word has to be compared with another one: a dictionary leads from the label straight to the right box.",
               board(grid("w", ["eat", "tea", "tan"], "words", tones={0: "good", 1: "good", 2: "c"}), grid("k", ["aet", "aet", "ant"], "letters in order", tones={0: "good", 1: "good", 2: "c"}))),
              label="The key insight"),
    notes={"cpp": "boxes[key] creates an empty list if the key is new, so push_back always works.",
           "java": "computeIfAbsent creates an empty list if the key is new. A char[] would not work as a key, so it is turned into a String.",
           "python": "defaultdict(list) creates an empty list for a new key. sorted returns a list, and join makes a string of it."},
    blocks={
        "start": text("No boxes yet", "A dictionary from label to list of words."),
        "key": text("The label", "The letters of the word in alphabetical order.", "All anagrams have the same letters, so sorting gives the same result for all of them.",
                    "Using the set of letters instead would mix up aab and abb."),
        "add": text("Into the right box", "A new label opens a new box."),
        "order": text("Put everything in order", "The words in each box, then the boxes by their first word. Only the task asks for this."),
        "io": text("Read the input", "Reads the words and prints one line for each group."),
    },
    frames={"start": opening("boxes")(box_start), "key": lambda e: MERGE, "add": box_add, "order": box_order},
    cases=[
        case("Example", "Three groups.", ["eat", "tea", "tan", "ate", "nat", "bat"]),
        case("Same letters, other counts", "aab and abb use the same letters, but not equally often.", ["aab", "abb", "aba", "aab"]),
        case("One word", "One group with one word.", ["a"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Top K Frequent Elements
# ═════════════════════════════════════════════════════════════════════════════

def scores(e, i=None, now=None, tones=None, order=None, moves=None, **values):
    order = order or memory["order"]
    count = memory["count"]
    marks = tones or ({order.index(now): "now"} if now is not None else {})
    return board(row(e.a.nums, seen_tones(i) if i is not None else {k: "out" for k in range(len(e.a.nums))} if memory["count"] else {}),
                 grid("count", [order + [None] * (memory["size"] - len(order)), [count[x] for x in order] + [None] * (memory["size"] - len(order))], "count: how often each value occurs", heads=["value", "times"],
                      tones={(r, c): t for c, t in marks.items() for r in (0, 1)}, moves=moves), **values)


def top_count(e):
    v = e.a
    if e.alone or not hasattr(v, "x"):
        return MERGE
    if "size" not in memory:
        memory.update(size=len(set(v.nums)), i=-1, order=[], count={})
    memory["i"] += 1
    memory["count"] = dict(v.count)
    memory["order"] = list(v.count)
    t = v.count[v.x]
    return f"{v.x}: " + ("new, so its count is 1." if t == 1 else f"seen before. Its count goes up to {t}."), scores(e, memory["i"], v.x)


def top_rank(e):
    old, new = memory["order"], e.a.ranking
    ties = [x for x, y in zip(new, new[1:]) if memory["count"][x] == memory["count"][y]]
    memory["order"] = list(new)
    said = "Sort the values by their count, the most frequent one first."
    if ties:
        x = ties[0]
        y = new[new.index(x) + 1]
        said += f" {x} and {y} occur equally often. Then the smaller value goes first."
    return (said, scores(e, moves={(r, c): (r, old.index(x)) for c, x in enumerate(new) for r in (0, 1)}),
            ask(f"The counts are {', '.join(f'{x}: {memory['count'][x]}' for x in old)}. Which value ranks first?", new[0], *[(x, "It occurs less often." if memory["count"][x] < memory["count"][new[0]] else "Equally often, but then the smaller value goes first.") for x in new[1:3]]))


def top_take(e):
    k = len(e.result)
    return (f"Take the first {k if k > 1 else 'one'}: {names(e.result)}." if k < memory["size"] else f"k is the number of different values, so all of them are taken, in this order: {names(e.result)}.",
            scores(e, tones={c: "good" for c in range(k)}, answer=" ".join(map(str, e.result))))


explain(
    "Top K Frequent Elements", "board", "top_k",
    plain="Which k values occur most often in the list? On a tie, the smaller value goes first.",
    slow="For each value, running through the whole list to count it: up to 10 billion steps for 100,000 different values.",
    idea="Count everything in one pass with a dictionary. Then only the different values have to be sorted: by their count, and on a tie by the value itself. The first k are the answer.",
    recipe=dict(keep="A dictionary: how often each value occurs.", start="All counts are 0.", step="Raise the count of each number. Then sort the values: higher count first, smaller value first on a tie.",
                why="The counts say everything about the ranking. Where the numbers stood in the list does not matter.", answer="The first k values of the ranking."),
    time="O(n + d · log d), d = different values", space="O(d)", legend={"now": "counted now", "good": "the answer", "out": "done", "a": "the tally"},
    why=intro("Two simple steps instead of one difficult one.",
              ("An election: 9 people have voted for party 1, 2 or 3. Who has the most votes? Nobody would sort the ballots or compare them with each other.",
               board(grid("b", [2, 1, 2, 3, 2, 1, 1, 2, 3], "ballots"), grid("t", [[1, 2, 3], [0, 0, 0]], "tally", heads=["party", "votes"]))),
              ("Keep a tally: one stroke for each ballot, in the row of its party. One pass, and all the numbers are there.",
               board(grid("b", [2, 1, 2, 3, 2, 1, 1, 2, 3], "ballots", tones={k: "out" for k in range(9)}), grid("t", [[1, 2, 3], [3, 4, 2]], "tally", heads=["party", "votes"], tones={(1, c): "a" for c in range(3)})),
               ask("Party 1 has 3 votes, party 2 has 4, party 3 has 2. Which are the top two, in order?", "2, 1", ("1, 2", "The one with more votes goes first."), ("2, 3", "Party 1 has more votes than party 3."))),
              ("Then sort the parties by their votes. There are far fewer parties than ballots, so that is quick.",
               board(grid("b", [2, 1, 2, 3, 2, 1, 1, 2, 3], "ballots", tones={k: "out" for k in range(9)}),
                     grid("t", [[2, 1, 3], [4, 3, 2]], "tally", heads=["party", "votes"], tones={(r, c): "good" for r in (0, 1) for c in (0, 1)}, moves={(0, 0): (0, 1), (1, 0): (1, 1), (0, 1): (0, 0), (1, 1): (1, 0)}))),
              label="The key insight"),
    notes={"cpp": "The count is stored as a negative number. Then normal sorting puts the highest count first and the smaller value first on a tie.",
           "java": "The comparator compares the counts the other way round (b before a), and the values only on a tie.",
           "python": "The key (-count, value) sorts by the highest count first, and by the smaller value on a tie."},
    blocks={
        "count": text("Count everything", "One pass: each number raises the count of its value."),
        "rank": text("Sort the values", "The highest count first. On a tie, the smaller value first.",
                     "Only different values are sorted, each of them once.",
                     "Without the rule for ties, the order of values with the same count would be a matter of luck."),
        "take": text("The first k", "The top of the ranking is the answer.", "If k is very small, a heap of size k would save some of the sorting."),
        "io": text("Read the input", "Reads the list and k, and prints the values."),
    },
    frames={"count": lambda e: (memory.clear() if not hasattr(e.b, "count") else None) or top_count(e), "rank": top_rank, "take": top_take},
    cases=[
        case("Example", "2 occurs most often, although it comes last.", [1, 3, 1, 2, 2, 2], 2),
        case("A tie", "4 and 9 both occur twice.", [9, 4, 9, 4, 7], 2),
        case("All of them", "k is the number of different values.", [5, 5, 3], 2),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Subarray Sum Equals K
# ═════════════════════════════════════════════════════════════════════════════

def meter(e, i=None, hits=(), **values):
    sums, n = memory["sums"], len(e.a.nums)
    tones = {k: "out" for k in range(i or 0)}
    if i is not None:
        tones[i] = "now"
        if hits:
            tones.update({k: "c" for k in range(hits[0], i + 1)})
    return board(row(e.a.nums, tones), grid("sums", sums + [None] * (n + 1 - len(sums)), "seen: the sum before the first number, after it, after the second ...", cols=range(n + 1),
                                            tones={**{k: "a" for k in range(len(sums))}, **{k: "good" for k in hits}, **({len(sums) - 1: "now"} if i is not None else {})}),
                 found=e.a.total, **values)


def sum_start(e):
    memory.update(sums=[0], i=-1)
    return f"We look for pieces with the sum {e.a.k}. Before the first number the sum is 0. Write that down: it stands for pieces that begin at the start.", meter(e)


def sum_look(e):
    v = e.a
    memory["i"] += 1
    i = memory["i"]
    sums = memory["sums"]
    want = v.now - v.k
    hits = [j for j, s in enumerate(sums) if s == want]
    memory["sums"] = sums + [v.now]
    said = f"Add {v.x}: the sum is {v.now} now. A piece that ends here has the sum {v.k} if the sum before it was {minus(v.now, v.k)} = {want}. "
    if hits:
        pieces = " and ".join("+".join(map(str, v.nums[j:i + 1])).replace("+-", "-") for j in hits)
        said += (f"Seen once: {pieces}." if len(hits) == 1 else f"Seen {len(hits)} times: {pieces}.")
    else:
        said += "Never seen."
    return (said, meter(e, i, hits),
            ask(f"The sum is {v.now}, and we want pieces with the sum {v.k}. Seen so far: {names(sums)}. How many pieces end here?", len(hits), (len(hits) + 1, f"Look for {want} among the sums."),
                *([(len(hits) - 1, f"{want} occurs {plural(len(hits), 'time')}.")] if hits else [])))


def odometer(tones, marks, **values):
    return board(grid("n", [2, 3, 1, 4], "nums", cols=range(4), tones=tones), grid("s", [0, 2, 5, 6, 10], "the sums from the start", cols=range(5), tones=marks), **values)


explain(
    "Subarray Sum Equals K", "board", "count_subarrays",
    plain="How many pieces of the list, each made of neighbours, add up to exactly k?",
    slow="Trying every beginning and every end: 5 billion pieces for 100,000 numbers.",
    idea="Keep the sum from the start. A piece is what lies between two such sums: later sum minus earlier sum. So at each number ask: how often was there an earlier sum of exactly (sum now - k)? "
         "A dictionary with counts answers at once.",
    recipe=dict(keep="The sum so far, and how often each earlier sum occurred.", start="The sum 0 has been seen once, before the first number.", step="Add the number. Count the earlier sums equal to sum - k. Then write down the new sum.",
                why="Each piece has one end and one beginning, so it is one pair of sums. Every pair is met at its later sum.", answer="The total of all the counts."),
    time="O(n)", space="O(n)", legend={"now": "this number, and the sum after it", "a": "sums seen", "good": "a sum that fits", "c": "the piece", "out": "done"},
    why=intro("Every piece is the difference of two sums.",
              ("Think of a car's odometer. It shows the total distance from the start: 0, 2, 5, 6, 10.", odometer({}, {k: "a" for k in range(5)})),
              ("How long was the trip over the two middle parts, 3 and 1? You do not add them up. You subtract two readings: 6 - 2 = 4.", odometer({1: "c", 2: "c"}, {1: "good", 3: "now"}, piece="6 - 2 = 4"),
               ask("The readings are 0, 2, 5, 6, 10. How long are the last two parts together?", 5, (10, "That is the whole trip from the start."), (4, "That is only the last part."))),
              ("Now turn the question around. The odometer shows 6, and we want a piece of length 4. It must have begun where the reading was 6 - 4 = 2. Was there such a reading? Yes, one.",
               odometer({1: "c", 2: "c"}, {1: "good", 3: "now"}, k=4)),
              ("With negative numbers the same reading can occur several times. Each one is a beginning, so count how often each sum was seen.", odometer({}, {k: "a" for k in range(5)})),
              label="The key insight"),
    notes={"cpp": "find looks without adding. The number of pieces can exceed an int: 100,000 zeros have 5 billion pieces with the sum 0.",
           "java": "getOrDefault gives 0 for a sum that was never seen. The number of pieces can exceed an int, so it is a long.",
           "python": "get(key, 0) gives 0 for a sum that was never seen."},
    blocks={
        "start": text("Before the first number", "The sum 0 has been seen once.", "It is needed for pieces that begin at the very start.", "Without it, such pieces are never found."),
        "look": text("How many pieces end here?", "Adds the number and asks how often the sum was exactly k less before.",
                     None, "Sliding a window along would fail here: with negative numbers, a longer piece can have a smaller sum."),
        "add": text("Write the sum down", "From now on it counts as an earlier sum.", None, "Writing it down before looking would count empty pieces when k is 0."),
        "done": text("All ends tried", "Every piece ends somewhere, so all have been counted."),
        "io": text("Read the input", "Reads the list and k, and prints the count."),
    },
    frames={"start": opening("total")(sum_start), "look": sum_look, "add": lambda e: MERGE, "done": lambda e: (f"Every number has been the end once. {plural(e.result, 'piece')} found.", meter(e, answer=e.result))},
    cases=[
        case("Example", "Two pieces with the sum 3.", [1, 2, 3], 3),
        case("With negative numbers", "The same sum occurs several times.", [3, -3, 1, -1, 2], 0),
        case("Overlapping", "Pieces may share numbers.", [1, 1, 1], 2),
    ])
