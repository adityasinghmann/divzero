"""Binary search where no sorted row is given: over all possible answers, or over all ways to cut."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, opening
from search_draw import row

ANSWER_LEGEND = {"now": "tested now", "good": "works", "bad": "does not work"}


def verdicts(lo, hi, title, mid=None, low_works=False, final=False):
    """All possible answers in a row. What lies outside lo and hi is known, because the answers change only once."""
    first, last = memory["range"]
    cells, tones = [], {}
    for k, x in enumerate(range(first, last + 1)):
        known = (x <= lo if low_works else x < lo), (x > hi if low_works else x >= hi)
        works = known[0] if low_works else known[1]
        cells.append(True if works else False if any(known) else None)
        if any(known):
            tones[k] = "good" if works else "bad"
    spot = lambda x: None if x is None else x - first
    grids = row(cells, 0, len(cells), None, tones, title=title, name="line", cols=range(first, last + 1), lines=("lo", "mid", "hi"))
    return [grids[0] if mid is None else {**grids[0], "tones": {**grids[0]["tones"], (0, spot(mid)): "now"}}, under_line(len(cells), spot(lo), spot(mid), spot(hi))]


def under_line(width, lo, mid, hi):
    from board import marks
    places = {"lo": lo, "mid": mid, "hi": hi}
    under = marks(width, places, memory.get("names"), {"lo": "a", "mid": "now", "hi": "b"}, rows=("lo", "mid", "hi"))
    memory["names"] = {k: v for k, v in places.items() if v is not None}
    return under


# ═════════════════════════════════════════════════════════════════════════════
# Koko Eating Bananas
# ═════════════════════════════════════════════════════════════════════════════

def koko(v, mid=None, shown=None, **values):
    piles = v.piles
    used = mid or shown
    needed = [None] * len(piles) if used is None else [(p + used - 1) // used for p in piles]
    return board(grid("piles", [piles, needed], "each pile, and the hours it takes", heads=["bananas", "hours"], tones={(1, k): "now" for k in range(len(piles))} if mid else {}),
                 *verdicts(v.lo, v.hi, "speed: is she done in time? (T yes, F no)", mid), h=v.h, **values)


def koko_start(e):
    v = e.a
    memory["range"] = v.lo, v.hi
    return (f"Speed {v.hi} certainly works: every pile takes one hour, and there are {len(v.piles)} piles for {v.h} hours. Faster would not help. So the answer is between 1 and {v.hi}.", koko(v))


def koko_middle(e):
    v = e.a
    each = [(p + v.mid - 1) // v.mid for p in v.piles]
    p = v.piles[-1]
    return (f"Test speed {v.mid}. A pile of {p} takes {p} / {v.mid}, rounded up: {each[-1]}. All piles: {' + '.join(map(str, each))} = {plural(v.needed, 'hour')}.", koko(v, v.mid, needed=v.needed),
            ask(f"Koko eats {v.mid} bananas an hour. How many hours does a pile of {p} take?", each[-1], (p // v.mid, "The rest of the pile takes a whole hour, too."), (p, f"She eats {v.mid} in an hour, not one.")))


def koko_cut(e):
    v, b = e.a, e.b
    ok = v.needed <= v.h
    return (f"{plural(v.needed, 'hour')}: in time. Then every FASTER speed works as well. But perhaps a slower one is enough too, so keep {v.mid} and look further left." if ok
            else f"{plural(v.needed, 'hour')}: too slow, only {v.h} are allowed. Then every SLOWER speed fails as well. All of them can go: lo goes to {v.lo}.", koko(v, None, v.mid),
            ask(f"Speed {v.mid} needs {plural(v.needed, 'hour')}, and {v.h} are allowed. What follows?", f"{v.mid} and everything faster works" if ok else f"{v.mid} and everything slower fails",
                (f"only {v.mid} {'works' if ok else 'fails'}", "Eating faster never takes longer."), (f"{v.mid} and everything {'slower works' if ok else 'faster fails'}", "It is the other way round.")))


def speeds(cells, tones=None, **values):
    return board(grid("s", cells, "speed: is she done in 8 hours?", cols=range(1, 12), tones=tones), **values)


KNOWN = [False] * 3 + [True] * 8
COLOURS = {k: "bad" if k < 3 else "good" for k in range(11)}

explain(
    "Koko Eating Bananas", "board", "slowest",
    plain="Koko wants to eat as slowly as possible, but she has to finish all piles in h hours. Each hour she eats from one pile only. Which speed is just enough?",
    slow="Trying speed 1, 2, 3 and so on: with piles of a billion bananas, that can be a billion tests.",
    idea="Search the ANSWER itself. Testing one speed is easy. And if a speed works, every faster one works too. So the speeds are sorted: first only \"too slow\", then only \"works\". The border between them can be found by halving.",
    recipe=dict(keep="lo and hi: everything below lo is too slow, hi works.", start="From 1 to the largest pile, which certainly works.", step="Test the speed in the middle. In time: hi goes to it. Too slow: lo goes behind it.",
                why="More speed never costs more hours. So one test decides about half of all speeds.", answer="Where lo and hi meet: the slowest speed that works."),
    time="O(n · log(largest pile))", space="O(1)", legend=ANSWER_LEGEND,
    why=intro("The answers are sorted, even if nothing else is.",
              ("Piles 3, 6, 7, 11 and 8 hours. The piles need not be sorted, so what is there to search in? The speeds! They go from 1 to 11.", speeds([None] * 11)),
              ("Test speed 4: 1 + 2 + 2 + 3 = 8 hours. Just in time. What does that tell about speed 5, or 10?", speeds([None] * 3 + [True] + [None] * 7, {3: "now"}),
               ask("Speed 4 works. What about speed 7?", "works too", ("may fail", "Eating faster never takes longer."))),
              ("Faster is never worse. So all of them work. And speed 3 takes 1 + 2 + 3 + 4 = 10 hours: too slow, and 1 and 2 even more so.", speeds(KNOWN, COLOURS)),
              ("F F F, then T T T T T T T T. The answer is the first T. Even with a billion speeds, 30 tests find it, because each test halves what is unknown.", speeds(KNOWN, {**COLOURS, 3: "now"}, answer=4)),
              label="The key insight"),
    notes={"cpp": "(pile + speed - 1) / speed rounds up. 1LL makes the sum a long long, so it cannot overflow.", "java": "(pile + speed - 1L) / speed rounds up. The L makes it a long, so it cannot overflow.",
           "python": "(pile + speed - 1) // speed rounds up without any decimal numbers."},
    blocks={
        "start": text("The possible speeds", "At least 1. More than the largest pile never helps, because she eats from only one pile an hour."),
        "middle": text("Test the middle", "How many hours does it take at this speed?"),
        "hours": text("Count the hours", "Every pile takes size / speed hours, rounded up.", "The last hour of a pile counts fully, even if only one banana is left.", "Dividing the sum of all piles by the speed would let her switch piles within an hour."),
        "cut": text("In time or not?", "In time: this speed may be the answer, and only slower ones could be better. Too slow: only faster ones are possible."),
        "done": text("The border", "lo and hi have met at the slowest speed that works."),
        "io": text("Read the input", "Reads the piles and the hours."),
    },
    frames={"start": opening("lo")(koko_start), "middle": koko_middle, "cut": koko_cut,
            "done": lambda e: (f"lo and hi have met. {e.result} is the slowest speed that works" + (f": {e.result - 1} would be too slow." if e.result > 1 else ". Slower than 1 is not possible."), koko(e.b, None, e.result, answer=e.result))},
    cases=[
        case("Example", "8 hours for four piles.", [3, 6, 7, 11], 8),
        case("Not an hour to spare", "As many hours as piles: the largest pile decides.", [5, 9, 2], 3),
        case("Plenty of time", "Even one banana an hour is enough.", [2, 4], 20),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Aggressive Cows
# ═════════════════════════════════════════════════════════════════════════════

def road(v, gap=None, shown=None, **values):
    from board import NO
    stalls = sorted(v.stalls)
    first, last = stalls[0], stalls[-1]
    cows = []
    for s in stalls if gap or shown else []:
        if not cows or s - cows[-1] >= (gap or shown):
            cows.append(s)
    return board(grid("road", [("C" if x in cows else "") if x in stalls else NO for x in range(first, last + 1)], "the stalls on the road (C: a cow)", cols=range(first, last + 1), tones={x - first: "a" for x in cows}),
                 *verdicts(v.lo, v.hi, f"distance: is there room for {v.c} cows? (T yes, F no)", gap, low_works=True), cows=v.c, **values), cows


def cow_start(e):
    v = e.a
    memory["range"] = v.lo, v.hi
    return (f"Sort the stalls. Distance 1 always works, because all stalls are different. More than {v.hi}, from the first stall to the last, is never possible.", road(v)[0])


def cow_middle(e):
    v = e.a
    picture, cows = road(v, v.mid, placed=e.a.placed)
    return (f"Test distance {v.mid}. The first cow goes into the first stall, {cows[0]}. Then always the next stall that is at least {v.mid} further: {', '.join(map(str, cows[1:])) or 'there is none'}. That is room for {plural(v.placed, 'cow')}.", picture,
            ask(f"The last cow stands at {cows[-2]}. The distance must be at least {v.mid}. Which stall gets the next one?", cows[-1], *[(s, f"From {cows[-2]} to {s} it is only {s - cows[-2]}." if s - cows[-2] < v.mid else "An earlier one is far enough already, and leaves more room.") for s in v.stalls if s > cows[-2] and s != cows[-1]][:2]) if len(cows) > 1 else None)


def cow_cut(e):
    v = e.a
    ok = v.placed >= v.c
    return (f"{plural(v.placed, 'cow')} fit, and we need {v.c}: that works. Then every SMALLER distance works too. Perhaps even more is possible, so lo goes to {v.mid}." if ok
            else f"Only {plural(v.placed, 'cow')} fit, and we need {v.c}. Then every LARGER distance fails too. hi goes to {v.hi}.", road(v, None, v.mid)[0],
            ask(f"With distance {v.mid}, {plural(v.placed, 'cow')} fit. {v.c} are needed. What next?", "try a larger distance" if ok else "try a smaller distance", ("try a smaller distance" if ok else "try a larger distance", "This one works, and we want the largest." if ok else "With more distance, even fewer cows fit.")))


def field(tones, cells=("", "", "", "", ""), **values):
    from board import NO
    a, b, c, d, f = cells
    return board(grid("r", [a, b, NO, c, NO, NO, NO, d, f], "the stalls on the road", cols=range(1, 10), tones=tones), **values)


explain(
    "Aggressive Cows", "board", "widest_gap",
    plain="Cows that fight must stand far apart. There are more stalls than cows. How large can the smallest distance between two cows be?",
    slow="Trying every choice of stalls: for 100,000 stalls that is hopeless. Even trying every distance can take a billion tests.",
    idea="Turn the question around: is there room for all cows with a distance of at least d? That is easy to test, because every cow simply takes the first stall that is far enough. And if d works, every smaller d works. So search d by halving.",
    recipe=dict(keep="lo and hi: lo works, everything above hi fails.", start="From 1 to the distance between the first and the last stall.", step="Test the distance in the middle. Works: lo goes to it. Fails: hi goes before it.",
                why="Placing each cow as early as possible leaves the most room for the others. So if this fails, nothing works.", answer="Where lo and hi meet: the largest distance that works."),
    time="O(n · log n + n · log(length))", space="O(1)", legend={**ANSWER_LEGEND, "a": "a cow", "b": "too close"},
    why=intro("From \"how large?\" to \"is there room?\"",
              ("Five stalls at 1, 2, 4, 8 and 9, and three cows. \"Which distance is the largest?\" is hard to answer directly.", field({})),
              ("But \"is there room with a distance of at least 3?\" is easy. The first cow takes stall 1. Standing further right would only waste room.", field({0: "a"}, ("C", "", "", "", ""), distance=3)),
              ("The next one takes the first stall that is far enough: 2 is too close, 4 is fine. Then 8. Three cows have a place: distance 3 works.", field({0: "a", 1: "b", 3: "a", 7: "a"}, ("C", "", "C", "C", ""), distance=3),
               ask("Now with distance 4: 1, then 8? How many cows fit?", 2, (3, "1, then 8 (4 is only 3 away). 9 is too close to 8."), (1, "8 is far enough from 1."))),
              ("Distance 4 fails, and 5 even more so. Distance 3 works, and 2 and 1 even more so. Works, works, works, fails, fails ...: one border, and halving finds it.", field({0: "a", 3: "a", 7: "a"}, ("C", "", "C", "C", ""), answer=3)),
              label="The key insight"),
    notes={"cpp": "The + 1 in the middle rounds up. Otherwise lo = mid would repeat forever when two values are left.", "java": "The + 1 in the middle rounds up. Otherwise lo = mid would repeat forever when two values are left.",
           "python": "The + 1 in the middle rounds up. Otherwise lo = mid would repeat forever when two values are left."},
    blocks={
        "start": text("The possible distances", "Sort the stalls first. Then distances go from 1 to the whole length."),
        "middle": text("Test the middle", "How many cows can be placed with this distance? The middle is rounded UP here.", None, "Rounded down, lo = mid would change nothing when only two distances are left."),
        "place": text("As early as possible", "The first cow into the first stall. Every other one into the first stall that is far enough from the last cow.", "Whoever stands further left leaves more room on the right."),
        "cut": text("Enough cows?", "Enough: this distance is possible, look for a larger one. Not enough: only smaller distances are left."),
        "done": text("The border", "lo and hi have met at the largest distance that works."),
        "io": text("Read the input", "Reads the stalls and the number of cows."),
    },
    frames={"start": opening("lo")(cow_start), "middle": cow_middle, "cut": cow_cut,
            "done": lambda e: (f"lo and hi have met. The largest possible smallest distance is {e.result}.", road(e.b, None, e.result, answer=e.result)[0])},
    cases=[
        case("Example", "Three cows, five stalls.", [1, 2, 8, 4, 9], 3),
        case("Two cows", "They stand at the two ends.", [10, 1], 2),
        case("Every stall is taken", "The two closest stalls decide.", [3, 1, 6], 3),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Split Array Largest Sum
# ═════════════════════════════════════════════════════════════════════════════

PARTS = ("a", "b", "c")


def packed(nums, limit):
    """The part each number falls into, and the sum so far."""
    part, total, parts, sums = 0, 0, [], []
    for x in nums:
        if total + x > limit:
            part, total = part + 1, 0
        total += x
        parts.append(part)
        sums.append(total)
    return parts, sums


def boxes(v, limit=None, shown=None, **values):
    parts, sums = packed(v.nums, limit or shown) if limit or shown else ([], [None] * len(v.nums))
    return board(grid("nums", [v.nums, sums], "the numbers, and the sum of their part so far", heads=["number", "sum"], tones={(r, k): PARTS[p % 3] for k, p in enumerate(parts) for r in (0, 1)}),
                 *verdicts(v.lo, v.hi, f"limit: are {plural(v.k, 'part')} enough? (T yes, F no)", limit), k=v.k, **values)


def split_start(e):
    v = e.a
    memory["range"] = v.lo, v.hi
    return (f"A part must hold at least one number, so the limit is at least the largest one, {v.lo}. With a limit of {v.hi}, the sum of everything, a single part is enough.", boxes(v))


def split_middle(e):
    v = e.a
    parts, sums = packed(v.nums, v.mid)
    groups = ["+".join(str(x) for x, q in zip(v.nums, parts) if q == p) for p in range(parts[-1] + 1)]
    cut = next((k for k in range(1, len(parts)) if parts[k] != parts[k - 1]), None)
    return (f"Test limit {v.mid}. Fill the first part until the next number would not fit, then begin a new one: {' | '.join(groups)}. That takes {plural(v.parts, 'part')}.", boxes(v, v.mid, parts=v.parts),
            ask(f"The limit is {v.mid}. The part holds {sums[cut - 1]}, and the next number is {v.nums[cut]}. What happens?", "a new part begins", ("it goes into the part", f"{sums[cut - 1]} + {v.nums[cut]} = {sums[cut - 1] + v.nums[cut]} is over the limit.")) if cut else None)


def split_cut(e):
    v = e.a
    ok = v.parts <= v.k
    return (f"{plural(v.parts, 'part')}, and {v.k} {'is' if v.k == 1 else 'are'} allowed: this limit works, and every LARGER one too. Look for a smaller one: hi goes to {v.mid}." if ok
            else f"{plural(v.parts, 'part')}, but only {v.k} {'is' if v.k == 1 else 'are'} allowed. Every SMALLER limit fails too: lo goes to {v.lo}.", boxes(v, None, v.mid),
            ask(f"Limit {v.mid} takes {plural(v.parts, 'part')}. {v.k} {'is' if v.k == 1 else 'are'} allowed. What next?", "a smaller limit" if ok else "a larger limit", ("a larger limit" if ok else "a smaller limit", "This one works, and we want the smallest." if ok else "A smaller limit takes even more parts.")))


def shares(cells, tones=None, sums=None, **values):
    return board(grid("n", [cells, sums or [None] * 5], "the numbers, and the sum of their part so far", heads=["number", "sum"], tones={(r, c): t for c, t in (tones or {}).items() for r in (0, 1)}), **values)


explain(
    "Split Array Largest Sum", "board", "smallest_limit",
    plain="Cut a list into k pieces so that the piece with the largest sum is as small as possible. Like sharing chapters of a book between k readers without changing their order.",
    slow="Trying every way to cut: for 100 numbers and 10 pieces, that is more than a trillion ways.",
    idea="Turn the question around: with a limit of S per piece, how many pieces do you need? That is easy: fill each piece as far as it goes. A larger limit never needs more pieces, so the limits are sorted into \"too small\" and \"enough\". Search the border by halving.",
    recipe=dict(keep="lo and hi: everything below lo is too small, hi is enough.", start="From the largest single number to the sum of all numbers.", step="Fill the pieces with the limit in the middle. At most k pieces: hi goes to it. More: lo goes behind it.",
                why="Filling each piece as far as possible needs the fewest pieces. If that takes too many, no other way helps.", answer="Where lo and hi meet: the smallest limit that is enough."),
    time="O(n · log(sum))", space="O(1)", legend={**ANSWER_LEGEND, "a": "part 1", "b": "part 2", "c": "part 3"},
    why=intro("Guess the limit, then just fill up.",
              ("Three readers share chapters with 7, 2, 5, 10 and 8 pages, in this order. Who reads the most should read as little as possible. Where to cut? Many ways.", shares([7, 2, 5, 10, 8])),
              ("Somebody claims: nobody has to read more than 14 pages. Check it: the first reader takes 7, 2 and 5, that is 14. The 10 does not fit any more.", shares([7, 2, 5, 10, 8], {0: "a", 1: "a", 2: "a"}, [7, 9, 14, None, None], limit=14)),
              ("The second one takes the 10. With 8 more it would be 18, too much. So the third one takes the 8. Three readers are enough: 14 works.", shares([7, 2, 5, 10, 8], {0: "a", 1: "a", 2: "a", 3: "b", 4: "c"}, [7, 9, 14, 10, 8], limit=14),
               ask("With 13 pages at most: 7 + 2, then 5, then 10, then 8? How many readers?", 4, (3, "5 + 10 = 15 and 10 + 8 = 18 are both over 13."), (5, "7 and 2 fit together."))),
              ("13 takes four readers, too many. So 14 is the answer. And if 14 works, 20 works too. The limits are sorted, and halving finds the border.", shares([7, 2, 5, 10, 8], {0: "a", 1: "a", 2: "a", 3: "b", 4: "c"}, [7, 9, 14, 10, 8], answer=14)),
              label="The key insight"),
    notes={"cpp": "accumulate needs 0LL as its start. With 0 it would add up in an int.", "java": "asLongStream adds up in long. The sum of an int stream could overflow.", "python": "sum and max each walk through the list once."},
    blocks={
        "start": text("The possible limits", "Not less than the largest number, not more than the sum of all."),
        "middle": text("Test the middle", "How many parts does this limit need?"),
        "fill": text("Fill part after part", "Add numbers until the next one would exceed the limit. Then begin a new part.", "Fewer than k parts are fine too: a part with several numbers can always be cut again, which makes no sum larger."),
        "cut": text("Few enough parts?", "At most k: the limit is enough, try a smaller one. More: only larger limits are possible."),
        "done": text("The border", "lo and hi have met at the smallest limit that is enough."),
        "io": text("Read the input", "Reads the numbers and k."),
    },
    frames={"start": opening("lo")(split_start), "middle": split_middle, "cut": split_cut,
            "done": lambda e: (f"lo and hi have met. {e.result} is the smallest limit for {plural(e.b.k, 'part')}. So the largest sum is {e.result}.", boxes(e.b, None, e.result, answer=e.result))},
    cases=[
        case("Example", "Two parts.", [1, 2, 3, 4, 5], 2),
        case("One part", "Nothing to cut: the sum of everything.", [2, 3, 1, 4], 1),
        case("Every number alone", "As many parts as numbers.", [4, 1, 6], 3),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Median of Two Sorted Arrays
# ═════════════════════════════════════════════════════════════════════════════

INF = float("inf")


def cutting(v, i=None, j=None, check=None, tones=None, **values):
    a, b = v.a, v.b
    t = {"a": {}, "b": {}}
    links = []
    if i is not None:
        t["a"] = {k: "a" if k < i else "b" for k in range(len(a))}
        t["b"] = {k: "a" if k < j else "b" for k in range(len(b))}
    for x, y, tone in check or []:
        links.append((x, y, tone))
        for name, k in (x, y):
            t[name][k] = tone
    for (name, k), tone in (tones or {}).items():
        t[name][k] = tone
    wide = max(len(a), len(b))
    from board import NO
    return board(grid("a", list(a) + [NO] * (wide - len(a)), "a, the shorter list", cols=range(wide), tones=t["a"]), grid("b", list(b) + [NO] * (wide - len(b)), "b", cols=range(wide), tones=t["b"]), links=links, **values)


def side_of(x):
    return "nothing" if abs(x) == INF else x


def med_start(e):
    v = e.a
    memory.update(swapped=v.a != e.b.a)
    said = "a is longer, so the two lists change their names: the shorter one is searched. " if memory["swapped"] else ""
    return (f"{said}Together there are {v.n + v.m} numbers. We want to colour the {v.half} smallest ones blue. How many of them come from a? Somewhere from 0 to {v.n}.", cutting(v))


def med_cut(e):
    v = e.a
    return (f"Try it in the middle of 0 to {v.hi}" .replace("0 to", f"{v.lo} to") + f": take {v.i} from a. Then b has to give the rest, {v.half} - {v.i} = {v.j}. Now {v.half} numbers are blue. Are they really the smallest?", cutting(v, v.i, v.j, taken_from_a=v.i, taken_from_b=v.j),
            ask(f"{v.half} numbers must be blue. a gives {v.i}. How many does b give?", v.j, (v.i, f"Together that would be {2 * v.i}."), (v.half, f"a gives {v.i} already.")) if v.i else None)


def crossing(v):
    """The two comparisons across the cut, as links with their tone."""
    out = []
    if 0 < v.i and v.j < v.m:
        out.append((("a", v.i - 1), ("b", v.j), "good" if v.a_left <= v.b_right else "bad"))
    if 0 < v.j and v.i < v.n:
        out.append((("b", v.j - 1), ("a", v.i), "good" if v.b_left <= v.a_right else "bad"))
    return out


def med_borders(e):
    v = e.a
    return (f"Only the numbers beside the cut matter. In a: {side_of(v.a_left)} | {side_of(v.a_right)}. In b: {side_of(v.b_left)} | {side_of(v.b_right)}. The largest blue one of each list must not be larger than the first purple one of the OTHER list.",
            cutting(v, v.i, v.j, None, {**({("a", v.i - 1): "now"} if v.i else {}), **({("a", v.i): "now"} if v.i < v.n else {}), **({("b", v.j - 1): "now"} if v.j else {}), **({("b", v.j): "now"} if v.j < v.m else {})}))


def med_move(e):
    v = e.a
    if e.alone or v.a_left <= v.b_right and v.b_left <= v.a_right:
        return MERGE
    links = crossing(v)
    if v.a_left > v.b_right:
        return (f"{v.a_left} is blue, but {v.b_right} in b is smaller and is not. So a gave too many. Take fewer from a: hi goes to {v.hi}.", cutting(v, v.i, v.j, links),
                ask(f"The blue {v.a_left} of a is larger than the purple {v.b_right} of b. What was wrong?", "a gave too many", ("a gave too few", "Then a small number of a would still be purple.")))
    return (f"{v.b_left} is blue, but {v.a_right} in a is smaller and is not. So a gave too few. Take more from a: lo goes to {v.lo}.", cutting(v, v.i, v.j, links),
            ask(f"The blue {v.b_left} of b is larger than the purple {v.a_right} of a. What was wrong?", "a gave too few", ("a gave too many", "Then a large number of a would be blue.")))


def med_done(e):
    v = e.a
    low, high = max(v.a_left, v.b_left), min(v.a_right, v.b_right)
    tones = {}
    spot = lambda x, sides: next(p for p, y in sides if y == x)
    tones[spot(low, [(("a", v.i - 1), v.a_left), (("b", v.j - 1), v.b_left)])] = "good"
    ok = "Both comparisons hold: every blue number is at most as large as every purple one. "
    if (v.n + v.m) % 2:
        return (f"{ok}The count is odd, so the median is the largest blue number: {low}.", cutting(v, v.i, v.j, None, tones, answer=f"{e.result:.1f}"),
                ask(f"{v.n + v.m} numbers, {v.half} of them blue. {f"The largest blue ones are {v.a_left} in a and {v.b_left} in b" if min(v.a_left, v.b_left) > -INF else f"The largest blue one is {low}"}. What is the median?", low, *([(min(v.a_left, v.b_left), "The other blue one is larger, so it is closer to the middle.")] if INF > min(v.a_left, v.b_left) > -INF else []), *([(high, "That is already the first one after the middle.")] if high < INF else [])))
    tones[spot(high, [(("a", v.i), v.a_right), (("b", v.j), v.b_right)])] = "good"
    return (f"{ok}The count is even, so there are two middle numbers: the largest blue one, {low}, and the smallest purple one, {high}. ({low} + {high}) / 2 = {e.result:.1f}.", cutting(v, v.i, v.j, None, tones, answer=f"{e.result:.1f}"))


def halves(a_tones, b_tones, links=(), **values):
    return board(grid("a", [3, 8, 9], "a", tones=a_tones, cols=range(3)), grid("b", [1, 2, 5, 10, 12], "b", tones=b_tones, cols=range(5)), links=links, **values)


def half_of(k, n):
    return {i: "a" if i < k else "b" for i in range(n)}


explain(
    "Median of Two Sorted Arrays", "board", "median",
    plain="Two sorted lists. If you put them together and sorted everything, which number would stand in the middle? Find it without putting them together.",
    slow="Merging the two lists and taking the middle: 200,000 steps. That is fast already, but the task asks for a few dozen.",
    idea="Colour the smaller half of ALL numbers blue. Both lists are sorted, so the blue ones are a front piece of a and a front piece of b. The two sizes add up to half, so only ONE number is unknown: how many come from a. That number can be found by halving.",
    recipe=dict(keep="lo and hi: how many blue numbers can come from a.", start="From 0 to the length of a, the shorter list.", step="Cut a in the middle, b gets the rest. Compare across the cut. Too much from a: hi goes down. Too little: lo goes up.",
                why="Within a list the order is right anyway. So two comparisons between the lists are enough to check a cut.", answer="The largest blue number. For an even count, the mean of it and the smallest purple one."),
    time="O(log(min(n, m)))", space="O(1)", legend={"a": "blue: the smaller half", "b": "purple: the larger half", "now": "beside the cut", "good": "the middle, or in order", "bad": "wrong order"},
    why=intro("One cut decides the other.",
              ("8 numbers in two lists. The median lies between the 4 smallest and the 4 largest. So colour the 4 smallest blue: 1, 2, 3 and 5.", halves({}, {})),
              ("In each list, the blue ones stand at the front. a gives 1 of them, b gives 3. It cannot be different: the lists are sorted.", halves(half_of(1, 3), half_of(3, 5)),
               ask("Suppose a gave 2 blue numbers. How many would b have to give?", 2, (3, "Together that would be 5 of 8."), (4, "Together that would be 6 of 8."))),
              ("How do you check a cut without sorting? Look across it: 3 must not be larger than 10, and 5 not larger than 8. That is all! 1 and 2 are smaller than 5 anyway.",
               halves({0: "good", 1: "good", 2: "b"}, {0: "a", 1: "a", 2: "good", 3: "good", 4: "b"}, [(("a", 0), ("b", 3), "good"), (("b", 2), ("a", 1), "good")])),
              ("If a had given 2, then 8 would be blue but 5 would not. 8 > 5: wrong, so a must give less. Too much, too much, right, too little: sorted again, so halve.",
               halves({0: "a", 1: "bad", 2: "b"}, {0: "a", 1: "a", 2: "bad", 3: "b", 4: "b"}, [(("a", 1), ("b", 2), "bad")])),
              label="The key insight"),
    notes={"cpp": "INT_MIN and INT_MAX stand for \"nothing there\", so that no comparison fails at an end.", "java": "Integer.MIN_VALUE and MAX_VALUE stand for \"nothing there\", so that no comparison fails at an end.",
           "python": "Infinity stands for \"nothing there\", so that no comparison fails at an end."},
    blocks={
        "start": text("How many come from a?", "half is the number of blue ones. For an odd count it includes the middle number.", "The shorter list is searched, so that b can always give the rest."),
        "cut": text("Cut both lists", "a gives i numbers, b gives the remaining half - i."),
        "borders": text("The four numbers beside the cut", "The last blue and the first purple number of each list. If there is none, an endless value takes its place."),
        "move": text("Is the cut right?", "A blue number of a is too large: a gave too many. A blue number of b is too large: a gave too few."),
        "done": text("The middle", "Odd count: the largest blue number. Even count: the mean of the two numbers around the cut."),
        "io": text("Read the input", "Reads both lists and prints the median with one digit after the point."),
    },
    frames={"start": opening("half")(med_start), "cut": med_cut, "borders": med_borders, "move": med_move, "done": med_done},
    cases=[
        case("Example", "Three numbers, so there is one in the middle.", [1, 3], [2]),
        case("Take more from a", "Everything in a is small. The cut moves to its end.", [1, 2, 3], [4, 5, 6, 7, 8]),
        case("Take less from a", "Everything in a is large.", [7, 8, 9], [1, 2, 3, 4]),
        case("Even count", "The mean of two numbers.", [1, 2], [3, 4]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Kth Smallest Element in a Sorted Matrix
# ═════════════════════════════════════════════════════════════════════════════

def counted(v, mid=None, shown=None, **values):
    m = v.matrix
    limit = shown if mid is None else mid
    inside = {(r, c): "a" for r, line in enumerate(m) for c, x in enumerate(line) if limit is not None and x <= limit}
    return board(grid("m", m, "matrix", cols=range(len(m)), heads=range(len(m)), tones=values.pop("tones", None) or inside), *verdicts(v.lo, v.hi, f"value: are {v.k} or more numbers that small? (T yes, F no)", mid), k=v.k, **values)


def kth_start(e):
    v = e.a
    memory["range"] = v.lo, v.hi
    return f"The smallest number is at the top left, {v.lo}, the largest at the bottom right, {v.hi}. So the answer is a value from {v.lo} to {v.hi}.", counted(v)


def kth_middle(e):
    v = e.a
    each = [sum(x <= v.mid for x in line) for line in v.matrix]
    return (f"Test the value {v.mid}: how many numbers are {v.mid} or smaller? Row by row {' + '.join(map(str, each))} = {v.count}. They form a staircase, because rows and columns are sorted.", counted(v, v.mid, count=v.count),
            ask(f"How many numbers of the matrix are {v.mid} or smaller?", v.count, (sum(x < v.mid for line in v.matrix for x in line), f"The {v.mid} itself counts, too."), (v.count + 1, "One too many. Count only the blue ones."), (each[0], "That is only the first row.")))


def nth(k):
    return f"{k}{'th' if k % 100 in (11, 12, 13) else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


def kth_cut(e):
    v = e.a
    ok = v.count >= v.k
    return (f"{plural(v.count, 'number')} {'is' if v.count == 1 else 'are'} {v.mid} or smaller, and we look for the {nth(v.k)} smallest. So it is among them: hi goes to {v.mid}." if ok
            else f"Only {plural(v.count, 'number')} {'is' if v.count == 1 else 'are'} {v.mid} or smaller, so the {nth(v.k)} smallest is larger than {v.mid}. lo goes to {v.lo}.", counted(v, None, v.mid),
            ask(f"{plural(v.count, 'number')} {'is' if v.count == 1 else 'are'} at most {v.mid}. Where is the {nth(v.k)} smallest?", f"at most {v.mid}" if ok else f"above {v.mid}", (f"above {v.mid}" if ok else f"at most {v.mid}", f"Sorted, the {nth(v.k)} is among the first {v.count}." if ok else f"Only {v.count} fit in there.")))


def stairs(tones, **values):
    return board(grid("m", [[1, 2, 6], [3, 6, 8], [6, 9, 11]], "matrix", cols=range(3), heads=range(3), tones=tones), **values)


explain(
    "Kth Smallest Element in a Sorted Matrix", "board", "kth_smallest",
    plain="Every row and every column of the table is sorted. Which number would be the k-th if you sorted everything?",
    slow="Copying all 90,000 numbers into a list and sorting it works, but uses extra memory and ignores that the table is almost sorted.",
    idea="Do not search for a place, search for a VALUE. For any value x it is easy to count how many numbers are x or smaller: one walk along a staircase. If there are at least k, the answer is x or smaller. If not, it is larger. So halve the range of values.",
    recipe=dict(keep="lo and hi, two values. The answer is between them.", start="The smallest number (top left) and the largest (bottom right).", step="Count the numbers up to the middle value. At least k: hi goes to it. Fewer: lo goes behind it.",
                why="Larger values never count fewer numbers, so \"at least k\" is first F and then T.", answer="Where lo and hi meet: the first value that reaches k. That value really occurs in the table, because only there the count jumps."),
    time="O(n · log(largest - smallest))", space="O(1)", legend={**ANSWER_LEGEND, "a": "small enough", "c": "the staircase", "out": "too large"},
    why=intro("Counting is easier than finding.",
              ("Which is the 6th smallest number? It is hard to say where it stands: next to 6 there may be anything.", stairs({})),
              ("But how many numbers are 6 or smaller? Start at the top right. 6 fits, so the whole row fits: 3 numbers at once.", stairs({(0, 0): "a", (0, 1): "a", (0, 2): "c"}, count=3)),
              ("Go down: 8 is too large, one step left: 6 fits, that makes 2 more. Go down: 9 is too large, one step left: 6 fits, 1 more. Never back to the right, because below everything is larger.",
               stairs({(0, 0): "a", (0, 1): "a", (0, 2): "c", (1, 0): "a", (1, 1): "c", (1, 2): "out", (2, 0): "c", (2, 1): "out", (2, 2): "out"}, count="3 + 2 + 1 = 6")),
              ("6 numbers are at most 6, so the 6th smallest is 6 or smaller. And up to 5 there are only 3. So it is exactly 6. Counting for a few values is enough.", stairs({(0, 2): "good", (1, 1): "good", (2, 0): "good"}, answer=6),
               ask("4 numbers are at most 10, 2 numbers are at most 9. What is the 3rd smallest?", 10, (9, "Only 2 numbers are that small."), (3, "3 is the rank, not the value."))),
              label="The key insight"),
    notes={"cpp": "hi - lo can be 2 billion, which does not fit into an int. So the values are long long.", "java": "hi - lo can be 2 billion, which does not fit into an int. So the values are long.",
           "python": "// rounds down for negative numbers as well, so mid never leaves the range."},
    blocks={
        "start": text("The possible values", "From the smallest to the largest number of the table."),
        "middle": text("Test the middle value", "Count how many numbers are not larger than it."),
        "stairs": text("Count along the staircase", "Start at the top right. Too large: one step left. Then everything to the left in this row fits.", "c never goes back to the right, because the next row is larger everywhere. So one count takes only 2n steps."),
        "cut": text("At least k?", "Yes: the answer is this value or a smaller one. No: it is larger."),
        "done": text("The border", "lo and hi have met at the first value that reaches k."),
        "io": text("Read the input", "Reads the table and k."),
    },
    frames={"start": opening("lo")(kth_start), "middle": kth_middle, "cut": kth_cut,
            "done": lambda e: (f"lo and hi have met. {e.result} is the first value with at least {e.b.k} {'number' if e.b.k == 1 else 'numbers'} up to it, so it is the {nth(e.b.k)} smallest. It occurs in the matrix, because only there the count grows.",
                               counted(e.b, tones={(r, c): "good" for r, line in enumerate(e.b.matrix) for c, x in enumerate(line) if x == e.result}, answer=e.result))},
    cases=[
        case("Example", "6 occurs three times.", [[1, 2, 6], [3, 6, 8], [6, 9, 11]], 6),
        case("The smallest", "k = 1.", [[2, 4], [3, 7]], 1),
        case("Negative numbers", "The values may lie below 0.", [[-5, -2], [-3, 1]], 3),
        case("One number", "lo and hi are equal at once.", [[4]], 1),
    ])
