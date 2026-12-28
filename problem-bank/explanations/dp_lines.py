"""Dynamic programming on a line: the answer for i comes from a few boxes before it."""
from board import NO, ask, board, grid, intro, why_tree
from engine import MERGE, case, explain, text

LOOP = "Every box only reads boxes to its left, so those must be finished first."


def filled(row, upto):
    """The row as the reader should see it: boxes after `upto` are still empty."""
    return [v if i <= upto else None for i, v in enumerate(row)]


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


# ═════════════════════════════════════════════════════════════════════════════
# Climbing Stairs
# ═════════════════════════════════════════════════════════════════════════════

def stairs(v, upto, tones=None, **extra):
    return board(grid("ways", filled(v.ways, upto), "ways[i]: how many ways lead to stair i", look="stairs",
                      cols=range(len(v.ways)), tones=tones), **extra)


def climbs(n):
    if n == 0:
        return [""]
    return [("1+" + c).strip("+") for c in climbs(n - 1)] + ([("2+" + c).strip("+") for c in climbs(n - 2)] if n > 1 else [])


def stairs_fill(e):
    v, i = e.a, e.a.i
    one, two = v.ways[i - 1], v.ways[i - 2]
    return (f"The last move onto stair {i} came from stair {i - 1} (a step of 1) or from stair {i - 2} (a step of 2). "
            f"{plural(one, 'way')} and {plural(two, 'way')}: {v.ways[i]} together.",
            stairs(v, i, {i: "now", i - 1: "a", i - 2: "b"},
                   links=[(("ways", i - 1), ("ways", i), "a"), (("ways", i - 2), ("ways", i), "b")], now=("ways", i),
                   formula=f"ways[{i}]@now = ways[{i - 1}]@a + ways[{i - 2}]@b = {one}@a + {two}@b = {v.ways[i]}@now"),
            ask(f"How many ways lead to stair {i}?", v.ways[i],
                (one, f"That counts only the climbs ending with a step of 1. Those ending with a step of 2 from stair {i - 2} are missing."),
                (one + 1, f"A step of 2 does not add one way. It adds every way that leads to stair {i - 2}."),
                (one * two, "The two groups are separate climbs, so they are added, not multiplied."),
                why="Every climb ends with a 1 or a 2, never both. So the two groups simply add up."))


def stairs_done(e):
    n = e.b.n
    all_ways = climbs(n)
    steps = [(f"Stair {n} is the top. {plural(e.result, 'way')} to get there: that is the answer.",
              stairs(e.b, n, {n: "good"}, answer=e.result))]
    if len(all_ways) <= 8:
        steps.append((f"Check it by hand. These are all the climbs, one by one: {len(all_ways)}, exactly what the box says.",
                      stairs(e.b, n, {n: "good"}, answer=e.result, out=all_ways)))
    return steps


explain(
    "Climbing Stairs", "board", "climb",
    plain="You climb a staircase, and each move takes you up 1 or 2 stairs. In how many different ways can you get to the top? "
          "1+2 and 2+1 count as two different ways.",
    idea="Do not plan the whole climb. Ask only: what was the LAST move? It was a step of 1 or a step of 2. So the ways to reach "
         "a stair are the ways to reach the stair one below plus the ways to reach the stair two below.",
    recipe=dict(box="ways[i] is the number of different ways to reach stair i.",
                choice="The last move onto stair i was 1 stair, from i-1, or 2 stairs, from i-2.",
                start="ways[0] = 1: you already stand on the ground. ways[1] = 1: one single step.",
                order="From the bottom stair up, because each stair needs the two below it.",
                answer="ways[n], the top stair."),
    rule="ways[i]@now = ways[i-1]@a + ways[i-2]@b",
    time="O(n)", space="O(n)",
    smaller="Each stair reads only the two before it. Keep just those two numbers, and the memory drops to O(1).",
    why=why_tree(5, lambda i: [i - 1, i - 2] if i >= 2 else [], str, lambda i: f"stair {i}",
                 "Start at the top and ask: in how many ways can I reach stair 5? Nobody knows yet.",
                 big=(45, "45 stairs")),
    notes={"cpp": "For n = 80 the answer has 17 digits, far too many for int. long long is needed.",
           "java": "For n = 80 the answer has 17 digits, far too many for int. long is needed.",
           "python": "The same rule as the Fibonacci numbers: 1, 1, 2, 3, 5, 8, ..."},
    blocks={
        "start": text("The two boxes you know", "Makes one box per stair and fills in stairs 0 and 1.",
                      "Standing on the ground needs no move, and doing nothing is exactly one way. That 1 is what makes ways[2] come out as 2.",
                      "With ways[0] = 0, stair 2 would get 1 way, and the climb 2 would be forgotten."),
        "loop": text("One stair at a time", "Goes from stair 2 up to the top.", LOOP),
        "fill": text("Add the two ways to arrive", "The ways to reach the stair below, plus the ways to reach the stair two below.",
                     "Every climb to stair i ends in exactly one of these two moves. No climb is missed and none is counted twice."),
        "done": text("Read the top box", "Returns the number of ways to reach stair n."),
        "io": text("Read the input", "Reads n and prints the answer."),
    },
    frames={
        "start": lambda e: [("One box per stair. Box i will hold the number of ways to reach stair i. All are empty for now.",
                             stairs(e.a, -1)),
                            ("Fill in what needs no thinking. Stair 0 is the ground: you are already there, 1 way. Stair 1: a single step, 1 way.",
                             stairs(e.a, 1, {0: "base", 1: "base"}))],
        "loop": lambda e: MERGE,
        "fill": stairs_fill,
        "done": stairs_done,
    },
    cases=[
        case("Example", "Four stairs, few enough to list every climb at the end.", 4),
        case("Bigger", "The same rule, just more boxes. Watch how fast the numbers grow.", 9),
        case("One stair", "The loop never runs: the answer was filled in at the start.", 1),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# House Robber
# ═════════════════════════════════════════════════════════════════════════════

def street(v, upto, house=None, box=None, **extra):
    n = len(v.money)
    return board(grid("money", [NO, *v.money], "money in each house", look="house", tones=house, cols=["", *range(1, n + 1)]),
                 grid("best", filled(v.best, upto), "best[i]: the most from the first i houses", cols=range(n + 1), tones=box), **extra)


def rob_choose(e):
    v, i = e.a, e.a.i
    m = v.money[i - 1]
    if v.take > v.skip:
        said = f"Robbing wins: {v.take} beats {v.skip}."
    elif v.take == v.skip:
        said = f"Both give {v.skip}, so it does not matter."
    else:
        said = f"Leaving it wins: {v.skip} beats {v.take}."
    links = [(("best", i - 1), ("best", i), "a"), (("best", i - 2), ("best", i), "b"), (("money", i), ("best", i), "b")]
    return [(f"House {i} holds {m}. Rob it, and house {i - 1} is off limits: {m} plus "
             + ("house 1" if i == 3 else f"the best of the first {i - 2} houses" if i > 2 else "nothing, because no house stands before that one")
             + (". Leave it, and house 1 alone stays the best." if i == 2 else f". Leave it, and the best of the first {i - 1} houses stays."),
             street(v, i - 1, {i: "b"}, {i: "now", i - 1: "a", i - 2: "b"}, links=links,
                    formula=f"leave@a = {v.skip}@a ~ rob@b = {v.best[i - 2]}@b + {m}@b = {v.take}@b")),
            (said + f" Write {v.best[i]} in box {i}.",
             street(v, i, {i: "b" if v.take > v.skip else "a"}, {i: "now", i - 1: "a", i - 2: "b"}, links=links, now=("best", i),
                    formula=f"best[{i}]@now = max( {v.skip}@a , {v.best[i - 2]}@b + {m}@b ) = {v.best[i]}@now"),
             ask(f"Leave house {i} and keep {v.skip}, or rob it for {v.best[i - 2]} + {m}. What goes in best[{i}]?", v.best[i],
                 (v.skip + m, f"That robs house {i} on top of the best of the first {i - 1}, which may include its neighbour. The alarm goes off."),
                 (min(v.take, v.skip), "The other choice gives more."),
                 (m, "House " + str(i) + " can be combined with houses further back."),
                 why="Both choices are allowed, so take the larger one."))]


def rob_done(e):
    v, n = e.b, len(e.b.money)
    steps = [(f"best[{n}] covers the whole street, so the answer is {e.result}. But which houses were robbed? Walk back and see.",
              street(v, n, {}, {n: "good"}, answer=e.result))]
    i, robbed, path = n, {}, {}
    while i > 0:
        path[i] = "good"
        if i > 1 and v.best[i] == v.best[i - 1]:
            steps.append((f"best[{i}] equals best[{i - 1}], so house {i} added nothing: it was left alone. Move back one house.",
                          street(v, n, dict(robbed), dict(path), links=[(("best", i), ("best", i - 1), "good")], answer=e.result)))
            i -= 1
        else:
            robbed[i] = "good"
            back = max(0, i - 2)
            steps.append((f"best[{i}] is not best[{i - 1}], so house {i} was robbed for {v.money[i - 1]}."
                          + (f" Jump over its neighbour to box {back}." if i > 1 else " Nothing is left before it."),
                          street(v, n, dict(robbed), dict(path), answer=e.result,
                                 links=[(("best", i), ("best", back), "good")])))
            i -= 2
    houses = [v.money[k - 1] for k in sorted(robbed)]
    steps.append((f"The green houses hold {' + '.join(map(str, houses))} = {e.result}, and no two are neighbours." if len(houses) > 1 else
                  f"Only the green house was robbed: {e.result}.",
                  street(v, n, robbed, {n: "good"}, answer=e.result)))
    return steps


explain(
    "House Robber", "board", "rob",
    plain="Houses stand in a row, each with some money inside. You may not rob two houses next to each other. What is the most you can take?",
    slow="Robbing every second house sounds clever but fails: in 2 1 1 2 the best is the two ends. Trying every allowed choice works, "
         "but the number of choices explodes.",
    idea="Look only at the last house. Either you leave it, and the best for the street before it stands. Or you rob it, and then the "
         "house next door is out, so you add its money to the best of everything before that neighbour.",
    recipe=dict(box="best[i] is the most you can take from the first i houses.",
                choice="Leave house i, or rob it and give up house i-1.",
                start="best[0] = 0: no houses, no money. best[1] is the first house: just take it.",
                order="From left to right. Each box needs the two before it.",
                answer="best[n], the whole street."),
    rule="best[i]@now = max( best[i-1]@a , best[i-2]~+~money@b )",
    time="O(n)", space="O(n)",
    smaller="Only the last two boxes are ever read, so two variables are enough: O(1) memory.",
    why=why_tree(5, lambda i: [i - 1, i - 2] if i >= 2 else [], str, lambda i: f"\"the first {plural(i, 'house')}\"",
                 "Ask: what is the most from 5 houses? That needs the answer for 4 houses (leave the last) and for 3 (rob it).",
                 big=(100, "100 houses")),
    notes={"cpp": "House i is money[i - 1], because the array counts from 0 while the boxes count houses.",
           "java": "House i is money[i - 1], because the array counts from 0 while the boxes count houses.",
           "python": "House i is money[i - 1], because the list counts from 0 while the boxes count houses."},
    blocks={
        "start": text("Streets with 0 and 1 houses", "Fills in the two boxes that need no choice.",
                      "best[0] looks useless, but it lets house 2 be robbed with the same rule as every other house."),
        "loop": text("Add one house at a time", "Goes from house 2 to the last one.", LOOP),
        "choose": text("Leave it or rob it", "Works out both choices and keeps the larger.",
                       "There is no third possibility, so the larger of the two really is the best for these i houses.",
                       "Adding the money to best[i-1] would allow two neighbours. It has to be best[i-2]."),
        "done": text("Read the last box", "Returns the best for the whole street."),
        "io": text("Read the input", "Reads the amounts and prints the largest total."),
    },
    frames={
        "start": lambda e: ("With no houses you get 0. With one house you simply rob it"
                            f" and get {e.a.money[0]}. Those two boxes are free.", street(e.a, 1, {}, {0: "base", 1: "base"})),
        "loop": lambda e: MERGE,
        "choose": rob_choose,
        "done": rob_done,
    },
    cases=[
        case("Example", "Two choices at every house, then the way back to find which ones were robbed.", [2, 7, 9, 3, 1]),
        case("The trap", "Taking every second house gives 3 here. The best answer skips two houses in a row.", [2, 1, 1, 2]),
        case("One big house", "One rich house in the middle is worth giving up both neighbours.", [5, 5, 20, 5, 5, 6]),
        case("One house", "No choice to make.", [6]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Decode Ways
# ═════════════════════════════════════════════════════════════════════════════

def letter(number):
    return chr(64 + int(number))


def readings(digits):
    if not digits:
        return [""]
    out = [letter(digits[0]) + r for r in readings(digits[1:])] if digits[0] != "0" else []
    if len(digits) > 1 and "10" <= digits[:2] <= "26":
        out += [letter(digits[:2]) + r for r in readings(digits[2:])]
    return out


def message(v, row, upto, chars=None, box=None, **extra):
    n = len(v.digits)
    return board(grid("digits", [NO, *v.digits], "the message", tones=chars),
                 grid("ways", filled(row, upto), "ways[i]: how many ways to read the first i digits", cols=range(n + 1), tones=box), **extra)


def decode_one(e):
    v, i = e.a, e.a.i
    d = v.digits[i - 1]
    if d == "0":
        return (f"Digit {i} is 0. No letter has the code 0, so it cannot stand alone. Reading it alone adds nothing.",
                message(v, v.ways, i, {i: "bad"}, {i: "now"}))
    return (f"Read digit {i} alone: {d} is {letter(d)}. It can follow every reading of the first {plural(i - 1, 'digit')}, so add ways[{i - 1}] = {v.ways[i - 1]}.",
            message(v, v.ways, i, {i: "a"}, {i: "now", i - 1: "a"}, links=[(("ways", i - 1), ("ways", i), "a")],
                    formula=f"ways[{i}]@now = {v.ways[i - 1]}@a"))


def decode_two(e):
    v, i = e.a, e.a.i
    if i < 2:
        return None
    pair, before = v.digits[i - 2:i], e.b.ways[i]
    if not 10 <= v.pair <= 26:
        why = "a code never starts with 0" if pair[0] == "0" else "codes stop at 26"
        end = f" Box {i} stays {v.ways[i]}." if v.ways[i] else f" Box {i} stays 0: these digits cannot be read at all."
        return (f"Read digits {i - 1} and {i} together: {pair} is not a letter, because {why}." + end,
                message(v, v.ways, i, {i: "bad", i - 1: "bad"}, {i: "now"}),
                ask(f"Can {pair} be one letter?", "no", ("yes", f"Two-digit codes run from 10 (J) to 26 (Z), and {why}.")))
    return (f"Read digits {i - 1} and {i} together: {pair} is {letter(pair)}. Add the readings of everything before the pair: ways[{i - 2}] = {v.ways[i - 2]}.",
            message(v, v.ways, i, {i: "b", i - 1: "b"}, {i: "now", i - 2: "b"}, links=[(("ways", i - 2), ("ways", i), "b")],
                    now=("ways", i), formula=f"ways[{i}]@now = {before} + {v.ways[i - 2]}@b = {v.ways[i]}@now"),
            ask(f"{pair} is the letter {letter(pair)}. So far box {i} holds {before}. What does it become?", v.ways[i],
                (before, f"Reading {pair} as one letter is a new possibility, so something must be added."),
                (before + 1, f"Not just one more: {letter(pair)} can follow each of the {v.ways[i - 2]} readings before it."),
                (before + v.ways[i - 1], f"ways[{i - 1}] already uses digit {i - 1}. Before the pair stands box {i - 2}.")))


def decode_done(e):
    v, n = e.b, len(e.b.digits)
    if not e.result:
        return ("The last box is 0: there is no way to read the whole message.", message(v, v.ways, n, {}, {n: "bad"}, answer=0))
    found = readings(v.digits)
    return [(f"The last box covers the whole message: {plural(e.result, 'way')}.", message(v, v.ways, n, {}, {n: "good"}, answer=e.result)),
            (f"Here {'they are' if len(found) > 1 else 'it is'}, written as letters. The table counted without ever listing them.",
             message(v, v.ways, n, {}, {n: "good"}, answer=e.result, out=found))]


explain(
    "Decode Ways", "board", "decodings",
    plain="A is 1, B is 2, up to Z is 26. A word was turned into digits with nothing in between. 12 could be AB (1, 2) or L (12). How many "
          "words could a string of digits stand for?",
    idea="Look at the end of the message. The last letter was written with one digit or with two. Take it off, and what remains is a "
         "shorter message whose count you already have. Add the two counts.",
    recipe=dict(box="ways[i] is the number of ways to read the first i digits.",
                choice="The last letter used 1 digit (allowed if it is not 0) or 2 digits (allowed from 10 to 26).",
                start="ways[0] = 1: an empty message can be read in one way, as nothing.",
                order="From left to right. Each box needs the two before it.",
                answer="ways[n], the whole message."),
    rule="ways[i]@now = ways[i-1]@a (last~digit~is~not~0) + ways[i-2]@b (last~two~are~10~to~26)",
    time="O(n)", space="O(n)",
    smaller="Only the two boxes before are read, so two variables are enough: O(1) memory.",
    why=why_tree(5, lambda i: [i - 1, i - 2] if i >= 2 else [i - 1] if i else [], str, lambda i: f"\"the first {plural(i, 'digit')}\"",
                 "Take the message 11111. To count its readings, take off the last letter: 4 digits remain, or 3.",
                 big=(80, "80 ones")),
    notes={"cpp": "long long, because 80 ones can be read in about 10^16 ways.",
           "java": "long, because 80 ones can be read in about 10^16 ways.",
           "python": "int(\"06\") is 6, which is below 10, so a pair starting with 0 is refused without a special case."},
    blocks={
        "start": text("The empty message", "Makes a box for every length and sets ways[0] to 1.",
                      "When the whole message is one letter, nothing remains before it. That case must count as 1.",
                      "With ways[0] = 0 every box would stay 0."),
        "loop": text("One digit longer each time", "Goes through the message from the left.", LOOP),
        "one": text("The last letter is one digit", "If digit i is not 0, every reading of the first i-1 digits can be continued with it.",
                    None, "Forgetting the 0 check makes 10 count as A followed by a letter that does not exist."),
        "two": text("The last letter is two digits", "If the last two digits form 10 to 26, add the readings of what stands before the pair.",
                    "Readings that end in a one-digit letter and readings that end in a two-digit letter are never the same, so adding is right.",
                    "Checking only that the pair is at most 26 lets 01 to 09 through."),
        "done": text("Read the last box", "Returns the count for the whole message."),
        "io": text("Read the input", "Reads the digits as text, because 0s at the front matter."),
    },
    frames={
        "start": lambda e: ("Box i will count the readings of the first i digits. Box 0 is the empty message: one way to read it, namely as nothing.",
                            message(e.a, e.a.ways, 0, {}, {0: "base"})),
        "loop": lambda e: MERGE,
        "one": decode_one,
        "two": decode_two,
        "done": decode_done,
    },
    cases=[
        case("Example", "Every digit can stand alone, and some pairs are letters too.", "2261"),
        case("A zero inside", "0 only works as the end of 10 or 20, so it leaves no choice.", "1201"),
        case("Impossible", "30 is not a letter, and 0 alone is not one either.", "230"),
        case("Starts with 0", "Nothing can be read from the very first digit.", "06"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Word Break
# ═════════════════════════════════════════════════════════════════════════════

def first(n):
    return "the first letter" if n == 1 else f"the first {n} letters"


def text_row(v, upto, chars=None, box=None, **extra):
    n = len(v.s)
    return board(grid("s", [NO, *v.s], "s", tones=chars),
                 grid("can", filled(v.can, upto), "can[i]: can the first i letters be cut?", cols=range(n + 1), tones=box),
                 dictionary=" ".join(v.dictionary), **extra)


def break_loop(e):
    v = e.b
    if not hasattr(v, "i") or v.can[v.i]:
        return MERGE
    ends = [w for w in v.dictionary if v.s[:v.i].endswith(w)]
    if ends:
        return MERGE  # the step for that word has already said why it fails
    return (f"No dictionary word ends at letter {v.i}, so {first(v.i)} cannot be cut: F.",
            text_row(v, v.i, {v.i: "bad"}, {v.i: "now"}, now=("can", v.i)))


def break_check(e):
    v = e.b
    word, start, i = v.word, v.start, v.i
    if start < 0 or v.s[start:i] != word:
        return MERGE
    chars = {k: "a" if e.a.can[i] else "bad" for k in range(start + 1, i + 1)}
    links = [(("can", start), ("can", i), "a" if v.can[start] else "bad")]
    question = ask(f"\"{word}\" ends at letter {i} and starts after letter {start}. can[{start}] is {'T' if v.can[start] else 'F'}. What is can[{i}] now?",
                   v.can[start], (not v.can[start], "The word fits here, but what stands before it must be cuttable too: look at box "
                                                    f"{start}." if not v.can[start] else f"The word fits, and everything before it can be cut: box {start} is T."))
    if v.can[start]:
        before = f"the {plural(start, 'letter')} before it can be cut" if start else "nothing stands before it"
        return (f"\"{word}\" ends here, and {before}: box {start} is T. So {first(i)} can be cut too.",
                text_row(e.a, i, chars, {i: "now", start: "a"}, links=links, now=("can", i)), question)
    return (f"\"{word}\" ends here, but box {start} is F: the {plural(start, 'letter')} before it cannot be cut. A fitting word alone is not enough.",
            text_row(e.a, i, chars, {i: "now", start: "bad"}, links=links, now=("can", i)), question)


def break_done(e):
    v, n = e.b, len(e.b.s)
    if not e.result:
        good = max(i for i in range(n + 1) if v.can[i])
        return (f"can[{n}] is F. The cutting works up to letter {good}, but no word bridges the rest. The answer is false.",
                text_row(v, n, {}, {n: "bad"}, answer="false"))
    pieces, i, links, chars, box = [], n, [], {}, {n: "good"}
    while i:
        word = next(w for w in v.dictionary if v.s[:i].endswith(w) and v.can[i - len(w)])
        links.append((("can", i), ("can", i - len(word)), "good"))
        for k in range(i - len(word) + 1, i + 1):
            chars[k] = "good" if len(pieces) % 2 == 0 else "a"
        pieces.insert(0, word)
        i -= len(word)
        box[i] = "good"
    return [(f"can[{n}] is T, so the whole string can be cut. The answer is true.", text_row(v, n, {}, {n: "good"}, answer="true")),
            (f"To see the cut, jump back from box {n} along the words that worked: {' + '.join(pieces)}.",
             text_row(v, n, chars, box, links=links, answer="true"))]


explain(
    "Word Break", "board", "can_cut",
    plain="You get a string without spaces and a list of words. Can you put spaces into the string so that every piece is a word from the "
          "list? Words may be used again.",
    slow="Taking the longest word that fits, again and again, can walk into a dead end. Trying every way to cut works but repeats itself endlessly.",
    idea="Think about the last word. If a word ends exactly here, and everything before that word can be cut, then everything up to here "
         "can be cut. So remember, for every position, yes or no.",
    recipe=dict(box="can[i] says whether the first i letters can be cut into words.",
                choice="Which word is the last piece? It must end at letter i, and the part before it must be cuttable.",
                start="can[0] = T: with no letters there is nothing left to cut.",
                order="From left to right. The part before the last word is always shorter.",
                answer="can[n], the whole string."),
    rule="can[i]@now = T if some word ends at i and can[i~-~word~length]@a is T",
    time="O(n · words · word length)", space="O(n)",
    why=why_tree(0, lambda i: [j for j in (i + 1, i + 2, i + 3) if j <= 4], lambda i: "aaaa"[i:] or "✓",
                 lambda i: "\"" + "aaaa"[i:] + "\"" if i < 4 else "the empty rest",
                 "Take aaaa with the words a, aa and aaa. Cut off a first word in every possible way: what is left?",
                 repeated="The same leftovers come back again and again (red). Whether they can be cut does not depend on how we got there.",
                 big=None),
    notes={"cpp": "compare(start, length, word) looks at the letters in place, without making a copy.",
           "java": "startsWith(word, start) looks at the letters in place, without making a copy.",
           "python": "s[start:i] == word copies at most 20 letters, which is cheap."},
    blocks={
        "start": text("Nothing can always be cut", "All boxes start as F, except can[0].",
                      "A first word needs an empty part before it. can[0] = T is what allows any word to be the first one."),
        "loop": text("One letter further", "Settles can[i] for every position from the left.", LOOP),
        "word": text("Try every word as the last piece", "If the word ends at letter i, it starts right after letter `start`."),
        "check": text("Does it fit, and is the rest fine?", "Three things must hold: the word is not too long, the part before it can be cut, "
                      "and the letters match. Then can[i] is T, and the other words need no look.",
                      "One way to cut is enough for a yes.",
                      "Checking only the letters is the classic mistake: \"dog\" fits the end of catsandog, yet the answer is false."),
        "done": text("Read the last box", "Returns whether the whole string can be cut."),
        "io": text("Read the input", "Reads the string and the dictionary, and prints true or false."),
    },
    frames={
        "start": lambda e: ("Box i will say whether the first i letters can be cut. Box 0 is T: with nothing to cut, nothing can go wrong.",
                            text_row(e.a, 0, {}, {0: "base"})),
        "loop": break_loop,
        "word": lambda e: MERGE,
        "check": break_check,
        "done": break_done,
    },
    cases=[
        case("Example", "Words of different lengths, with a dead end on the way.", "catsand", ["cat", "cats", "and", "sand"]),
        case("The trap", "\"dog\" fits the end and \"cat\" fits the start. The middle ruins it.", "catsandog", ["cats", "dog", "sand", "and", "cat"]),
        case("A word used twice", "Each word may be used as often as you like.", "nananas", ["na", "nas"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Maximum Product Subarray
# ═════════════════════════════════════════════════════════════════════════════

def signs(v, upto, num=None, hi=None, lo=None, **extra):
    n = len(v.nums)
    return board(grid("nums", v.nums, "nums", cols=range(n), tones=num),
                 grid("high", filled(v.high, upto), "high[i]: the largest product ending at i", tones=hi),
                 grid("low", filled(v.low, upto), "low[i]: the smallest product ending at i", tones=lo), **extra)


def par(x):
    return f"({x})" if x < 0 else str(x)


def product_extend(e):
    v, i = e.a, e.a.i
    if v.x < 0:
        said = f"{v.x} is negative, so it swaps the roles: the smallest product before it can turn into the largest."
    elif v.x == 0:
        said = "Everything times 0 is 0. No product survives a zero, so everything starts again here."
    else:
        said = f"{v.x} is positive, so large stays large and small stays small."
    return (f"{said} Three candidates end at index {i}: {v.x} alone, or either product before it times {v.x}.",
            signs(v, i - 1, {i: "c"}, {i - 1: "a", i: "now"}, {i - 1: "b", i: "now"},
                  formula=f"alone@c {v.x}@c ; {v.high[i - 1]}@a × {par(v.x)} = {v.a}@a ; {v.low[i - 1]}@b × {par(v.x)} = {v.b}@b"))


def product_keep(e):
    v, i = e.a, e.a.i
    hi, lo = v.high[i], v.low[i]
    links = []
    for name, value in (("high", hi), ("low", lo)):
        if value == v.x:
            links.append((("nums", i), (name, i), "c"))
        else:
            links.append(((("high", i - 1), (name, i), "a") if value == v.a else (("low", i - 1), (name, i), "b")))
    record = f" That is a new record: best = {v.best}." if v.best > e.b.best else f" best stays {v.best}."
    return (f"The largest of {v.x}, {v.a} and {v.b} is {hi}, the smallest is {lo}. Keep both: the smallest may become the largest later." + record,
            signs(v, i, {i: "c"}, {i - 1: "a", i: "now"}, {i - 1: "b", i: "now"}, links=links, now=("high", i), best=v.best,
                  formula=f"high[{i}]@now = max( {v.x}@c , {v.a}@a , {v.b}@b ) = {hi}@now"),
            ask(f"The candidates are {v.x}, {v.a} and {v.b}. What is high[{i}], the largest product ending at index {i}?", hi,
                (v.a, "Extending the largest product is not always best: a negative number turns it around."),
                (v.x, "Starting fresh here is allowed, but a longer product is larger."),
                (lo, "That is the smallest one. It goes into low."),
                why="It is the largest of the three candidates, whichever way it came about."))


def product_done(e):
    v, best = e.b, e.result
    end = v.high.index(best)
    start, p = end, v.nums[end]
    while p != best:
        start -= 1
        p *= v.nums[start]
    part = v.nums[start:end + 1]
    return (f"best kept the largest value ever seen in high: {best}. It is the product {' × '.join(par(x) for x in part)}, ending at index {end}.",
            signs(v, len(v.nums), {k: "good" for k in range(start, end + 1)}, {end: "good"}, {}, answer=best))


explain(
    "Maximum Product Subarray", "board", "max_product",
    plain="Choose a stretch of neighbouring numbers and multiply them. Which stretch gives the largest product?",
    slow="Multiplying out every stretch takes about 5 billion products for 100,000 numbers.",
    idea="Multiplying by a negative number turns the smallest product into the largest. So for each position keep two records: the largest "
         "and the smallest product of a stretch ending exactly there.",
    recipe=dict(box="high[i] and low[i] are the largest and the smallest product of a stretch that ends at index i.",
                choice="Start a new stretch at i, or extend the stretch with the largest or the smallest product before it.",
                start="The first number is the only stretch ending there, so high[0] = low[0] = nums[0].",
                order="From left to right. Each position needs only the one before it.",
                answer="The largest value that ever appears in high, not necessarily the last one."),
    rule="high[i]@now = max( x@c , high[i-1]~×~x@a , low[i-1]~×~x@b )",
    time="O(n)", space="O(n)",
    smaller="Only the previous high and low are read, so two variables replace both rows: O(1) memory.",
    why=intro("Why one record per position is not enough.",
              ("Look at -2, 3, -4. Suppose you only remember the largest product ending at each position.",
               board(grid("nums", [-2, 3, -4], "nums", cols=range(3)), grid("one", [None] * 3, "only the largest"))),
              ("At -2 the largest is -2. At 3 it is 3, starting fresh. The product -6 looks useless, so it is thrown away.",
               board(grid("nums", [-2, 3, -4], "nums", cols=range(3)), grid("one", [-2, 3, None], "only the largest", tones={1: "now"}),
                     thrown_away=-6)),
              ("At -4 you now find 3 × (-4) = -12, or -4 alone. The largest seems to be 3.",
               board(grid("nums", [-2, 3, -4], "nums", cols=range(3)), grid("one", [-2, 3, -4], "only the largest", tones={2: "bad"}),
                     best_found=3)),
              ("But (-2) × 3 × (-4) = 24. The useless -6 was one minus sign away from winning. So keep the smallest product as well.",
               board(grid("nums", [-2, 3, -4], "nums", cols=range(3), tones={0: "good", 1: "good", 2: "good"}),
                     grid("one", [-2, 3, -4], "only the largest"), real_answer=24),
               ask("What is the product of all three, (-2) × 3 × (-4)?", 24, (-24, "Two minus signs cancel each other."),
                   (-12, "That is 3 × (-4). The first number is missing.")))),
    notes={"cpp": "max({x, a, b}) takes a list, so three values need only one call.",
           "java": "a and b are computed before high[i] is written, so the order of the next lines does not matter.",
           "python": "max and min accept any number of values."},
    blocks={
        "start": text("One number", "A stretch ending at index 0 is just that number: it is the largest and the smallest at once.",
                      "best starts there too, because the stretch may not be empty.",
                      "Starting best at 0 gives a wrong answer when the only number is negative."),
        "loop": text("One number further", "Goes through the rest from the left.",
                     "A stretch ending at i is either nums[i] alone or a stretch ending at i-1 made one longer."),
        "extend": text("Three candidates", "The number alone, and both previous records times the number."),
        "keep": text("Keep the largest and the smallest", "Stores both, and updates best.",
                     "The smallest is kept only because a later negative number may turn it into the largest.",
                     "Keeping only the largest fails on -2 3 -4."),
        "done": text("Return the record", "Returns the largest product seen anywhere."),
        "io": text("Read the input", "Reads the numbers and prints the largest product."),
    },
    frames={
        "start": lambda e: (f"Only one stretch ends at index 0: {e.a.nums[0]} itself. It is the largest and the smallest at the same time.",
                            signs(e.a, 0, {0: "c"}, {0: "base"}, {0: "base"}, best=e.a.best)),
        "loop": lambda e: MERGE,
        "extend": product_extend,
        "keep": product_keep,
        "done": product_done,
    },
    cases=[
        case("Two negatives", "The smallest product suddenly becomes the largest.", [-2, 3, -4]),
        case("Example", "A single negative number that is never cancelled out.", [2, 3, -2, 4]),
        case("A zero", "Zero ends every stretch. The answer lies on one side of it.", [-2, 5, 0, 3, 2]),
        case("One negative number", "The stretch may not be empty, so the answer is negative.", [-7]),
    ])
