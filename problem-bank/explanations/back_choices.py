"""Backtracking that builds a list choice by choice."""
from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names
from back_draw import LEGEND, plan, said, scene, visit

IO = text("Read the input", "Reads the input and prints one answer per line.")


def small_tree(tones, labels="·123231", **values):
    """A decision tree with three choices at the top, for openings."""
    spots = [(.5, 0), (.12, .5), (.5, .5), (.88, .5)]
    return board(graph=graph([(x, y, t) for (x, y), t in zip(spots, labels)], [(0, 1, None), (0, 2, None), (0, 3, None)], tones, height=100), **values)


def twin_tree(tones):
    """The tree for 1, 2, 2 with its doubles."""
    spots = [(.55, 0, "start"), (.2, .5, "1"), (.6, .5, "2"), (.95, .5, "2"), (.08, 1, "2"), (.32, 1, "2"), (.6, 1, "2")]
    return board(graph=graph(spots, [(0, 1, None), (0, 2, None), (0, 3, None), (1, 4, None), (1, 5, None), (2, 6, None)], tones, height=130))


# ═════════════════════════════════════════════════════════════════════════════
# Subsets and Subsets II
# ═════════════════════════════════════════════════════════════════════════════

def subset_kids(nums, twins):
    """twins: also show the choices that are skipped because of an equal value."""
    def kids(path):
        if path and isinstance(path[-1], str):
            return []
        start = memory_places[path] + 1 if path else 0
        out = []
        for i in range(start, len(nums)):
            if twins and i > start and nums[i] == nums[i - 1]:
                out.append(path + (f"{nums[i]}#{i}",))
                continue
            p = path + (nums[i],)
            memory_places[p] = i
            out.append(p)
        return out
    memory_places = {}
    return kids


def bare(p):
    return str(p[-1]).split("#")[0]


def subset_open(twins):
    def frame(e):
        nums = sorted(e.a.nums)
        total = {()}
        for x in nums:
            total |= {t + (x,) for t in total}
        plan(subset_kids(nums, twins), bare, len(total) - 1, show_results=said)
        memory["nums"] = nums
        order = f"Sorted: {said(nums)}. " if nums != list(e.a.nums) else ""
        equal = " Equal values now stand side by side." if twins and len(set(nums)) < len(nums) else ""
        return f"{order}We begin with nothing, and add one number after the other. After a number, only numbers further right may follow.{equal}", scene(())
    return frame


def subset_choose(e):
    v = e.a
    path = tuple(v.chosen)
    visit(path, "good")
    memory["out"] = [tuple(x) for x in v.out]
    before = path[:-1]
    return (f"{'Begin with' if not before else f'Behind {said(before)} comes'} {path[-1]}: {{ {said(path, ', ')} }} is a subset. Write it down.", scene(path, fresh=True),
            ask(f"We stand at {{ {said(before, ', ')} }}. Which subset is next?", said(path), *[(o, w) for o, w in ((said(before + (memory["nums"][-1],)), "The numbers are tried from left to right."), (said((path[-1],)), "The numbers chosen before stay.")) if o != said(path)][:1]) if before else None)


def subset_undo(e):
    v = e.a
    path = tuple(v.chosen)
    gone = e.b.chosen[-1]
    more = memory["nums"][v.i + 1:]
    then = f"Next, try {more[0]} in its place." if more else f"No number is left for this place" + (", so go back one more step." if path else ", so we are done.")
    return (f"Everything with {said(path + (gone,))} is done. Take the {gone} back. {then}", scene(path),
            ask(f"Everything that begins with {said(path + (gone,))} is done. What now?", f"take the {gone} back", ("stop", "There are more subsets without it."), ("begin again with nothing", f"Only the last choice is undone{', the ' + said(path) + ' stays' if path else ''}.")) if len(path) else None)


def subset_done(e):
    memory["out"] = [tuple(x) for x in e.result]
    n = len(memory["nums"])
    return f"Every number has been in and out of every place. {plural(len(e.result), 'subset')}" + (f", exactly 2^{n} - 1, because each number is either in or not, and the empty one is left out." if len(set(memory["nums"])) == n else f" instead of {2 ** n - 1}: the doubles were never built."), scene(())


SUBSET_BLOCKS = {
    "start": text("Sort, and begin with nothing", "Sorted numbers give sorted subsets, and the answers come out in the right order by themselves."),
    "loop": text("Who can be next?", "Only numbers further right than the last one. So 2 1 is never built, because it is the same set as 1 2.", None, "Starting at 0 each time would give every set several times, in different orders."),
    "choose": text("Choose", "Adds the number. Every state on the way is a subset itself, so it is written down at once."),
    "deeper": text("Go on with this choice", "The same question again, for the numbers behind this one."),
    "undo": text("Take it back", "Removes the number, so that the next one can stand in its place.", "All subsets that contain this choice have been found by now.", "Without this line, the list would only ever grow."),
    "io": IO,
}

explain(
    "Subsets", "board", ("subsets", "extend"),
    plain="From a few different numbers, list every possible selection: each one alone, every pair, and so on.",
    slow="Nothing can be faster than writing down all of them: 12 numbers have 4095 subsets. The point is to build each one exactly once, without searching.",
    idea="Build the subsets step by step and walk through all choices like through a maze: choose a number, go on from there, and when everything behind that choice is done, take it back and try the next one. That is backtracking.",
    recipe=dict(keep="The numbers chosen so far, in one single list.", start="Nothing is chosen.", step="Choose a number further right, go deeper, take it back.",
                why="Each set has exactly one way to be written in ascending order. So it has exactly one place in the tree.", answer="Every node of the tree except the start."),
    time="O(n · 2^n)", space="O(n) besides the answers", legend=LEGEND,
    why=intro("A tree of decisions.",
              ("Which subsets does 1, 2, 3 have? Ask first: which is the smallest number in it? 1, 2 or 3. That makes three branches.", small_tree({0: "now"}, "·123")),
              ("Take the branch 1. Everything in it contains a 1. After it, a 2 or a 3 can follow, and after the 2 still a 3. The same question again, only smaller.", small_tree({0: "a", 1: "now"}, "·123"), ask("In the branch 2, which numbers can follow?", "only 3", ("1 and 3", "Then 2 1 would be built, the same set as 1 2."), ("none", "3 is further right."))),
              ("When the branch 1 is finished, go BACK to the fork and take the branch 2. You need no copy of anything: just undo the last choice. This going back gives backtracking its name.", small_tree({0: "now", 1: "out", 2: ""}, "·123")),
              label="The key insight"),
    notes={"cpp": "chosen is passed by reference (&), so there is only one list. That is why each choice must be undone.", "java": "new ArrayList<>(chosen) writes down a copy. Otherwise all answers would be the same list.",
           "python": "chosen[:] writes down a copy. Otherwise all answers would be the same list."},
    blocks=SUBSET_BLOCKS,
    frames={"start>": subset_open(False), "start": subset_done, "loop": lambda e: MERGE, "choose": subset_choose, "deeper": lambda e: MERGE, "undo": subset_undo},
    cases=[
        case("Example", "Three numbers, seven subsets.", [1, 2, 3]),
        case("Not sorted", "Sorting comes first.", [5, -2]),
        case("One number", "One subset.", [4]),
    ])


def twin_skip(e):
    v = e.a
    if v.i == v.start or v.nums[v.i] != v.nums[v.i - 1]:
        return MERGE
    path = tuple(v.chosen)
    x = v.nums[v.i]
    dead = path + (f"{x}#{v.i}",)
    visit(dead, "bad")
    return (f"Another {x} for the same place. {{ {said(path + (x,), ', ')} }} and everything behind it has been built already, with the first {x}. Skip it.", scene(dead, now="bad"),
            ask(f"At this place, {x} has been tried already. Now comes a second {x}. What to do?", "skip it", ("choose it", "Then every set behind it would appear twice.")))


explain(
    "Subsets II", "board", ("subsets", "extend"),
    plain="List every possible selection of some numbers, as in Subsets. But now equal numbers may occur, and no selection may appear twice.",
    slow="Building all subsets and sorting out the doubles with a set: twelve equal numbers would build 4095 subsets, and only 12 of them are different.",
    idea="Doubles arise when two equal numbers compete for the SAME place. Sort the numbers, then equal ones stand side by side. At each place, use only the first of them and skip the others. They may still follow each other at DIFFERENT places.",
    recipe=dict(keep="The numbers chosen so far.", start="Sort the numbers. Nothing is chosen.", step="As in Subsets, but skip a number that is equal to the one tried just before at the same place.",
                why="What can be built behind the second 2 can also be built behind the first one, because the first has even more numbers to its right.", answer="Every node of the tree that was not skipped."),
    time="O(n · 2^n)", space="O(n) besides the answers", legend=LEGEND,
    why=intro("Same place, or different places?",
              ("The numbers 1, 2, 2. If you simply build all subsets, { 1, 2 } appears twice: once with the first 2, once with the second.", twin_tree({0: "a", 1: "a", 4: "now", 5: "bad"})),
              ("Both 2s compete for the same place, right behind the 1. It makes no difference which one gets it. So only the first may try. At the beginning it is the same.", twin_tree({4: "good", 5: "bad", 2: "good", 3: "bad"})),
              ("But { 2, 2 } is allowed: here the second 2 stands BEHIND the first one, at the next place. So the rule is not \"never two equal numbers\", but \"never two equal numbers at the same fork\".", twin_tree({3: "bad", 5: "bad", 2: "a", 6: "good"}),
               ask("Numbers 3, 3, 3. How many different non-empty subsets are there?", 3, (7, "That counts doubles. Only the number of 3s matters."), (1, "{ 3, 3 } and { 3, 3, 3 } are different."))),
              label="The key insight"),
    notes={"cpp": "i > start is the heart of it: the first number at a place is always allowed, even if it equals the one chosen before.", "java": "i > start is the heart of it: the first number at a place is always allowed, even if it equals the one chosen before.",
           "python": "i > start is the heart of it: the first number at a place is always allowed, even if it equals the one chosen before."},
    blocks={"start": text("Sort, and begin with nothing", "Sorting puts equal numbers side by side, so they are easy to recognize."), "loop": text("Who can be next?", "Only numbers further right than the last one."),
            "skip": text("Same number at the same place?", "Then everything behind it has been built already.", None, "With i > 0 instead of i > start, { 2, 2 } would be lost."),
            "choose": SUBSET_BLOCKS["choose"], "deeper": SUBSET_BLOCKS["deeper"], "undo": SUBSET_BLOCKS["undo"], "io": IO},
    frames={"start>": subset_open(True), "start": subset_done, "loop": lambda e: MERGE, "skip": twin_skip, "choose": subset_choose, "deeper": lambda e: MERGE, "undo": subset_undo},
    cases=[
        case("Example", "Two 2s.", [1, 2, 2]),
        case("All equal", "Only the count matters.", [3, 3, 3]),
        case("Not sorted", "Sorting brings the two 4s together.", [4, 1, 4]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Permutations
# ═════════════════════════════════════════════════════════════════════════════

def perm_open(e):
    nums = sorted(e.a.nums)
    total = 1
    for k in range(2, len(nums) + 1):
        total *= k
    plan(lambda p: [p + (x,) for x in nums if x not in p], bare, total, show_results=said)
    memory["nums"] = nums
    return f"{'Sorted: ' + said(nums) + '. ' if nums != list(e.a.nums) else ''}{plural(len(nums), 'empty place')}. For each place, try every number that is still free.", scene((), free=said(nums))


def free_now(path):
    return said([x for x in memory["nums"] if x not in path])


def perm_choose(e):
    path = tuple(e.a.chosen)
    visit(path)
    before = path[:-1]
    options = [x for x in memory["nums"] if x not in before]
    return (f"Place {len(path)}: " + (f"free are {said(options, ', ')}. Take {path[-1]}." if len(options) > 1 else f"only {path[-1]} is free. Take it."), scene(path, free=free_now(path)),
            ask(f"{said(before)} is placed. Which numbers can come next?", said(options, ", "), (said(memory["nums"], ", "), f"{said(before, ', ')} {'is' if len(before) == 1 else 'are'} used already."), ("only larger ones", "That is the rule for subsets. Here the order counts, so smaller ones may follow.")) if len(before) == 1 else None)


def perm_full(e):
    path = tuple(e.a.chosen)
    if not e.returned:
        return MERGE
    visit(path, "good")
    memory["out"] = [tuple(x) for x in e.a.out]
    return f"All places are filled: {said(path)}. Write it down.", scene(path, now="good", fresh=True, free="nothing")


def perm_undo(e):
    path, gone = tuple(e.a.chosen), e.b.chosen[-1]
    larger = [x for x in memory["nums"] if x not in path and x > gone]
    return f"Take the {gone} back, it is free again. " + (f"Next at this place: {larger[0]}." if larger else "Nothing else is left for this place" + (", so go back one more step." if path else ". Done.")), scene(path, free=free_now(path))


explain(
    "Permutations", "board", ("permutations", "extend"),
    plain="In how many orders can you write a few different numbers? List all of them.",
    slow="Trying all lists of n numbers and keeping those without repetition: for 7 numbers, that is 823,543 lists for 5040 answers.",
    idea="Fill the places from left to right. For each place, try every number that is not used yet. When all places are full, write the order down. Then undo the last choice and try the next number there.",
    recipe=dict(keep="The numbers placed so far, and which ones are used.", start="All places are empty, all numbers are free.", step="Choose a free number, go on to the next place, set it free again.",
                why="Two different orders differ at some place for the first time. There the tree forks, so each order is reached exactly once.", answer="The leaves of the tree, where all places are full."),
    time="O(n · n!)", space="O(n) besides the answers", legend=LEGEND,
    why=intro("One place after the other.",
              ("1, 2 and 3 in every order. Who stands first? Three possibilities, so three branches.", small_tree({0: "now"}, "·123")),
              ("Say 2 is first. Then 1 and 3 are free for the second place. Unlike in Subsets, the smaller 1 may follow: 2 1 3 and 1 2 3 are different orders.", small_tree({0: "a", 2: "now"}, "·123")),
              ("3 · 2 · 1 = 6 orders in all. Each place has one choice fewer than the one before.", small_tree({1: "good", 2: "good", 3: "good"}, "·123"), ask("How many orders do 4 numbers have?", 24, (16, "4 choices, then 3, then 2, then 1: multiply them."), (10, "Multiply 4, 3, 2 and 1, do not add."))),
              label="The key insight"),
    notes={"cpp": "std::next_permutation does the job as well, but backtracking also works when some orders are forbidden.", "java": "used[] is quicker than searching the list for the number each time.", "python": "itertools.permutations does the job as well, but backtracking also works when some orders are forbidden."},
    blocks={
        "start": text("Sort, and begin with nothing", "Sorted numbers give the answers in sorted order."),
        "full": text("All places filled?", "Then a complete order is found. Write down a copy."),
        "loop": text("Every free number", "Goes through all numbers and skips those that are used.", None, "Without the test, a number could appear twice in one order."),
        "choose": text("Choose", "Puts the number at the next place and marks it as used."),
        "deeper": text("The next place", "The same question for the next place, with one free number less."),
        "undo": text("Take it back", "Removes the number and sets it free.", None, "If it stayed marked, only the very first order would ever be complete."),
        "io": IO,
    },
    frames={"start>": perm_open, "start": lambda e: (f"The tree is finished: {plural(len(e.result), 'order')}.", scene((), free=said(memory["nums"]))), "full": perm_full, "loop": lambda e: MERGE, "choose": perm_choose, "deeper": lambda e: MERGE, "undo": perm_undo},
    cases=[
        case("Example", "Three numbers, six orders.", [3, 1, 2]),
        case("Two numbers", "Two orders.", [7, 4]),
        case("One number", "One order.", [5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Combination Sum
# ═════════════════════════════════════════════════════════════════════════════

def coin_open(e):
    nums, target = sorted(e.a.nums), e.a.target

    def kids(path):
        if path and isinstance(path[-1], str):
            return []
        rest = target - sum(path)
        out = []
        for x in nums:
            if (not path or x >= path[-1]) and rest > 0:
                if x > rest:
                    out.append(path + (f"{x}#",))
                    break
                out.append(path + (x,))
        return out

    def count(path):
        return 1 if sum(path) == target else sum(count(p) for p in kids(path) if not isinstance(p[-1], str))

    plan(kids, bare, count(()), show_results=said)
    memory.update(nums=nums, target=target)
    return f"{'Sorted: ' + said(nums) + '. ' if nums != list(e.a.nums) else ''}The numbers must add up to {target}. Each one may be used as often as you like.", scene((), still_missing=target)


def coin_choose(e):
    v = e.a
    path = tuple(v.chosen)
    visit(path)
    x, left = path[-1], v.rest - path[-1]
    same = len(path) > 1 and path[-2] == x
    return (f"Take {x}{' again' if same else ''}" + (f": {' + '.join(map(str, path))} = {sum(path)}" if len(path) > 1 else "") + f". {left} still missing.", scene(path, still_missing=left),
            ask(f"{v.rest} was missing. We take {x}. How much is missing now?", left, (v.rest + x, f"The {x} is subtracted."), (x, f"That is what we took.")) if len(path) < 3 else None)


def coin_found(e):
    if not e.returned:
        return MERGE
    path = tuple(e.a.chosen)
    visit(path, "good")
    memory["out"] = [tuple(x) for x in e.a.out]
    return (f"Nothing is missing: {' + '.join(map(str, path))} = {sum(path)}. An answer!" if len(path) > 1 else f"Nothing is missing: the {path[0]} alone is enough. An answer!"), scene(path, now="good", fresh=True, still_missing=0)


def coin_loop(e):
    """The numbers from here on are too large."""
    v = e.a
    if not e.returned or not hasattr(v, "i") or v.nums[v.i] <= v.rest:
        return MERGE
    path = tuple(v.chosen)
    x = v.nums[v.i]
    dead = path + (f"{x}#",)
    visit(dead, "bad")
    after = [y for y in v.nums if y > x]
    return (f"{x} is more than the {v.rest} that {'is' if v.rest == 1 else 'are'} missing. " + (f"{names(after)} {'is' if len(after) == 1 else 'are'} even larger, so stop trying here." if after else "Stop trying here."), scene(dead, now="bad", still_missing=v.rest),
            ask(f"{v.rest} missing, and the next number is {x}. What about the numbers after it?", "too large as well", ("try each of them", "They are sorted: if this one is too large, all others are.")) if after else None)


def coin_undo(e):
    path, gone = tuple(e.a.chosen), e.b.chosen[-1]
    larger = [x for x in memory["nums"] if x > gone]
    rest = e.a.rest
    return f"Take the {gone} back, so {rest} {'is' if rest == 1 else 'are'} missing again. " + (f"Next: {larger[0]}." if larger else "No other number is left here" + (", so go back." if path else ". Done.")), scene(path, still_missing=rest)


explain(
    "Combination Sum", "board", ("combinations", "extend"),
    plain="With a few given numbers, each as often as you like: in which ways can you reach a certain sum?",
    slow="Trying every count for every number: with 15 numbers and a target of 40, that is hundreds of billions of combinations.",
    idea="Keep adding numbers and note how much is still missing. If nothing is missing, that is an answer. If the next number is too large, stop: because of the sorting, all later ones are too large as well. That cuts off most of the tree.",
    recipe=dict(keep="The numbers chosen so far, and what is still missing.", start="Nothing chosen, the whole target is missing.", step="Take a number that is not smaller than the last one, and go on with what is missing. Then take it back.",
                why="Always going on with the same or larger numbers gives each combination exactly one order: 2 2 3, never 2 3 2.", answer="The nodes where nothing is missing."),
    time="O(number of tree nodes)", space="O(target) for the depth", legend={**LEGEND, "bad": "too large"},
    why=intro("Cut the tree where it is hopeless.",
              ("Reach 7 with 2, 3, 6 and 7. Begin with a 2: then 5 is missing. It is the same question again, only with a smaller number.", small_tree({0: "a", 1: "now"}, ["7", "5", "4", "0"])),
              ("Each node shows what is missing. After the 2 comes 5, after a 3 comes 4, and the 7 itself leaves 0: an answer at once.", small_tree({3: "good"}, ["7", "5", "4", "0"])),
              ("In the branch of the 3, no 2 may follow. Otherwise 3 2 2 would be found, and that is the same as 2 2 3. So the numbers never go down.", small_tree({0: "a", 2: "now"}, ["7", "5", "4", "0"]),
               ask("We took a 3, and 4 is missing. The numbers are 2, 3, 6, 7. Which may be tried next?", "only 3", ("2 and 3", "A 2 after a 3 would give a combination that exists already."), ("3, 6 and 7", "6 is larger than 4, so it and all others are hopeless."))),
              label="The key insight"),
    notes={"cpp": "extend is called with i, not i + 1: the same number may be used again.", "java": "extend is called with i, not i + 1: the same number may be used again.", "python": "extend is called with i, not i + 1: the same number may be used again."},
    blocks={
        "start": text("Sort, and begin with nothing", "Sorting makes it possible to stop early."),
        "found": text("Nothing missing?", "Then the chosen numbers reach the target exactly."),
        "loop": text("Try the numbers, but stop in time", "Begins with the last number used. As soon as one is too large, all later ones are too.", None, "Without break the answer would still be right, but every hopeless number would be tried."),
        "choose": text("Choose", "Adds the number to the list."),
        "deeper": text("Go on with what is missing", "The same question with a smaller target. The same number may be used again."),
        "undo": text("Take it back", "Makes room for the next number."),
        "io": text("Read the input", "Reads the numbers and the target. Prints EMPTY if there is no answer."),
    },
    frames={"start>": coin_open, "found": coin_found, "loop": coin_loop, "choose": coin_choose, "deeper": lambda e: MERGE, "undo": coin_undo,
            "start": lambda e: (f"All possibilities are tried: {plural(len(e.result), 'combination')}." if e.result else "All possibilities are tried. There is no combination: EMPTY.", scene(()))},
    cases=[
        case("Example", "Two answers.", [2, 3, 6, 7], 7),
        case("No answer", "The smallest number is too large already.", [2], 1),
        case("Even numbers only", "7 cannot be reached with 4 and 6.", [6, 4], 7),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Letter Combinations of a Phone Number
# ═════════════════════════════════════════════════════════════════════════════

PHONE = ["", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"]


def phone_row(path):
    d = memory["digits"]
    k = len(path)
    return grid("d", [list(d), [PHONE[int(x)] for x in d]], "the digits and their letters", heads=["digit", "letters"], tones={(r, c): "now" if c == k - 1 else "out" for c in range(k) for r in (0, 1)})


def phone_open(e):
    d = e.a.digits
    total = 1
    for x in d:
        total *= len(PHONE[int(x)])
    plan(lambda p: [p + (c,) for c in PHONE[int(d[len(p)])]] if len(p) < len(d) else [], bare, total, show_results=str)
    memory["digits"] = d
    return f"{plural(len(d), 'digit')}, so {plural(len(d), 'letter')} to choose, one after the other. That makes {' · '.join(str(len(PHONE[int(x)])) for x in d)}{f' = {total}' if len(d) > 1 else ''} words.", scene((), phone_row(()))


def phone_choose(e):
    path = tuple(e.a.chosen)
    visit(path)
    digit = memory["digits"][len(path) - 1]
    return (f"Digit {digit} stands for {', '.join(PHONE[int(digit)])}. Take {path[-1]}: {said(path, '')}.", scene(path, phone_row(path)),
            ask(f"The word so far is {said(path[:-1], '')}. The next digit is {digit}. Which letters are possible?", ", ".join(PHONE[int(digit)]), (", ".join(PHONE[int(digit) + 1 if digit != "9" else 8]), f"Those belong to {int(digit) + 1 if digit != '9' else 8}.")) if len(path) == 2 and path[-1] == PHONE[int(digit)][0] else None)


def phone_full(e):
    if not e.returned:
        return MERGE
    path = tuple(e.a.chosen)
    visit(path, "good")
    memory["out"] = list(e.a.out)
    return f"One letter for each digit: {said(path, '')} is a word. Write it down.", scene(path, phone_row(path), now="good", fresh=True)


def phone_undo(e):
    path, gone = tuple(e.a.chosen), e.b.chosen[-1]
    row = PHONE[int(memory["digits"][len(path)])]
    rest = row[row.index(gone) + 1:]
    return f"Take the {gone} back. " + (f"Next letter: {rest[0]}." if rest else "It was the last letter of this digit" + (", so go back to the digit before." if path else ". Done.")), scene(path, phone_row(path))


explain(
    "Letter Combinations of a Phone Number", "board", ("combinations", "extend"),
    plain="On old phones, each digit stands for three or four letters. Which words can a row of digits mean?",
    slow="One loop per digit, nested in each other, works only if you know the number of digits beforehand.",
    idea="Go through the digits one by one. For each digit, try every one of its letters, go on with the next digit, and take the letter back. The recursion replaces the nested loops, however many digits there are.",
    recipe=dict(keep="The letters chosen so far. Their number tells which digit is next.", start="No letter.", step="Try each letter of the current digit.", why="Each word is one way from the start of the tree to a leaf.", answer="The leaves: one letter for every digit."),
    time="O(number of words · digits)", space="O(digits) besides the answers", legend=LEGEND,
    why=intro("Nested loops without knowing how many.",
              ("The digit 2 can be a, b or c. For two digits you could write two nested loops. For three digits, three. But what if the number changes?", small_tree({0: "now"}, "·abc")),
              ("Think of it as a tree instead: each digit is a level, each letter a branch. After a, the digit 3 comes: d, e or f.", small_tree({0: "a", 1: "now"}, "·abc"), ask("How many words does 2 3 4 have?", 27, (9, "Three digits with three letters each: 3 · 3 · 3."), (6, "Multiply, do not add."))),
              ("A function that handles ONE digit and then calls itself for the next one walks through the whole tree, whatever its depth.", small_tree({1: "good", 2: "good", 3: "good"}, "·abc")),
              label="The key insight"),
    notes={"cpp": "digits[...] - '0' turns the character into its number.", "java": "A StringBuilder can be extended and shortened without building new strings.", "python": "chosen is a list of letters, because strings cannot be changed in Python."},
    blocks={
        "start": text("Begin with no letter", "The recursion begins at the first digit."),
        "full": text("One letter for each digit?", "Then the word is complete."),
        "loop": text("The letters of this digit", "The number of chosen letters tells which digit is next."),
        "choose": text("Choose", "Appends the letter."),
        "deeper": text("The next digit", "The same for the rest of the digits."),
        "undo": text("Take it back", "Removes the letter, so that the next one can stand there."),
        "io": IO,
    },
    frames={"start>": phone_open, "full": phone_full, "loop": lambda e: MERGE, "choose": phone_choose, "deeper": lambda e: MERGE, "undo": phone_undo,
            "start": lambda e: (f"All {len(e.result)} words are written down.", scene((), phone_row(())))},
    cases=[
        case("Example", "Three letters times three letters.", "23"),
        case("Four letters", "7 and 9 have four letters.", "7"),
        case("Twice the same digit", "The letters may repeat.", "44"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Generate Parentheses
# ═════════════════════════════════════════════════════════════════════════════

def pair_open(e):
    n = e.a.n

    def kids(p):
        opened, closed = p.count("("), p.count(")")
        return ([p + ("(",)] if opened < n else []) + ([p + (")",)] if closed < opened else [])

    def count(p):
        return 1 if len(p) == 2 * n else sum(map(count, kids(p)))

    plan(kids, bare, count(()), height=34, show_results=str)
    memory["n"] = n
    return f"{plural(2 * n, 'place')}: {plural(n, 'opening bracket')} and {plural(n, 'closing one')}. Two rules are enough: never more than {n} opening, and never more closing than opening.", scene((), opened=0, closed=0)


def pair_full(e):
    v = e.a
    path = tuple(v.text)
    if not path:
        return MERGE
    done = e.returned
    visit(path, "good" if done else None)
    if done:
        memory["out"] = list(v.out)
        return f"{v.text}: all {2 * v.n} places are filled. Write it down.", scene(path, now="good", fresh=True, opened=v.opened, closed=v.closed)
    can_open, can_close = v.opened < v.n, v.closed < v.opened
    if can_open and can_close:
        then = f"Both are possible: another (, because only {v.opened} of {v.n} {"is" if v.opened == 1 else "are"} used, or a ), because {plural(v.opened - v.closed, 'bracket')} {'is' if v.opened - v.closed == 1 else 'are'} open. First the (."
    elif can_open:
        then = "Everything is closed, so only a ( can follow."
    else:
        then = "No opening one is left, so only a ) can follow."
    right = "( or )" if can_open and can_close else "only (" if can_open else "only )"
    return (f"{v.text} so far. {then}", scene(path, opened=v.opened, closed=v.closed),
            ask(f"{v.text} so far, with n = {v.n}. What can come next?", right, *[(o, w) for o, w in (("( or )", f"A ) would close something that is not open." if not can_close else "No opening one is left."), ("only (", f"Something is open, so a ) is allowed, too." if can_open else "No opening one is left."), ("only )", "There are opening ones left.")) if o != right]))


explain(
    "Generate Parentheses", "board", ("parentheses", "extend"),
    plain="Write down all correct ways to arrange n pairs of brackets.",
    slow="Building all rows of ( and ) and testing each: for n = 10 that is a million rows, and only 16,796 are correct.",
    idea="Do not build wrong rows in the first place. A row stays correct as long as two rules hold: at most n times (, and at no moment more ) than (. So before each bracket, look which of the two is allowed.",
    recipe=dict(keep="The text so far, and how many are opened and closed.", start="An empty text.", step="Add a ( if some are left. Add a ) if something is open.",
                why="As long as both rules hold, the row can always be completed. So the tree has no dead ends at all.", answer="The leaves, with 2n brackets."),
    time="O(n · number of answers)", space="O(n) besides the answers", legend=LEGEND,
    why=intro("Never step into a dead end.",
              ("What can a correct row begin with? Only with (. A ) would close something that was never opened.", board(graph=graph([(.5, 0, "start"), (.25, 1, "("), (.75, 1, ")")], [(0, 1, None), (0, 2, None)], {1: "good", 2: "bad"}, height=80))),
              ("After (, both are possible. After (( as well. But after ( ) only a ( again: everything is closed.", board(graph=graph([(.5, 0, "start"), (.25, 1, "("), (.75, 1, ")")], [(0, 1, None), (0, 2, None)], {1: "now", 2: "bad"}, height=80))),
              ("So counting is enough: how many are open, how many are left? No row ever has to be thrown away.", board(graph=graph([(.5, 0, "start"), (.25, 1, "("), (.75, 1, ")")], [(0, 1, None), (0, 2, None)], {1: "good", 2: "out"}, height=80)),
               ask("n = 3, and the text so far is ( ( ). What can come next?", "( or )", ("only )", "Only two opening ones are used, a third is allowed."), ("only (", "One bracket is still open, so ) is allowed, too."))),
              label="The key insight"),
    notes={"cpp": "text + \"(\" builds a new string, so nothing has to be undone.", "java": "text + \"(\" builds a new string, so nothing has to be undone.", "python": "text + \"(\" builds a new string, so nothing has to be undone."},
    blocks={
        "start": text("Begin with an empty text", "Nothing is opened, nothing is closed."),
        "full": text("Complete?", "With 2n brackets, the row is finished, and the two rules make sure that it is correct."),
        "open": text("Another opening one", "Allowed as long as fewer than n are used.", "It is tried first, because ( comes before ) in the order of the answers."),
        "close": text("A closing one", "Allowed only if something is open.", None, "Without this rule, rows like ) ( would appear."),
        "io": IO,
    },
    frames={"start>": pair_open, "full": pair_full, "open": lambda e: MERGE, "close": lambda e: MERGE,
            "start": lambda e: (f"The tree is finished: {plural(len(e.result), 'row')}, and not a single wrong one was built.", scene((), opened=0, closed=0))},
    cases=[
        case("Example", "Three pairs, five answers.", 3),
        case("Two pairs", "Side by side, or one inside the other.", 2),
        case("One pair", "One answer.", 1),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Palindrome Partitioning
# ═════════════════════════════════════════════════════════════════════════════

def cut_row(path, piece=None):
    """The text with its pieces in turn blue and purple; the piece being tested in yellow."""
    s = memory["s"]
    tones, k = {}, 0
    for n, p in enumerate(path):
        tones.update({k + i: "ab"[n % 2] for i in range(len(p))})
        k += len(p)
    if piece:
        tones.update({k + i: piece[1] for i in range(len(piece[0]))})
    return grid("s", list(s), "s, and how it is cut", cols=range(len(s)), tones=tones)


def cut_open(e):
    s = e.a.s

    def kids(p):
        if p and p[-1].endswith("#"):
            return []
        k = sum(map(len, p))
        return [p + (s[k:j] + ("" if s[k:j] == s[k:j][::-1] else "#"),) for j in range(k + 1, len(s) + 1)]

    def count(p):
        return 1 if sum(map(len, p)) == len(s) else sum(count(q) for q in kids(p) if not q[-1].endswith("#"))

    plan(kids, bare, count(()), show_results=str)
    memory["s"] = s
    return f"Cut {s} into pieces that read the same in both directions. First question: how long is the first piece?", scene((), cut_row(()))


def cut_check(e):
    v = e.a
    path, piece = tuple(v.chosen), v.piece
    if piece == piece[::-1]:
        return MERGE
    dead = path + (piece + "#",)
    visit(dead, "bad")
    return (f"{piece} reversed is {piece[::-1]}. Not the same, so it cannot be a piece.", scene(dead, cut_row(path, (piece, "bad")), now="bad"),
            ask(f"Is {piece} a palindrome?", "no", ("yes", f"Reversed it is {piece[::-1]}.")))


def cut_choose(e):
    v = e.a
    path = tuple(v.chosen)
    visit(path)
    piece = path[-1]
    rest = memory["s"][v.end:]
    return f"{piece} {'is a single letter, and that is always a palindrome' if len(piece) == 1 else 'reads the same in both directions'}. Cut it off. " + (f"Left: {rest}." if rest else "Nothing is left."), scene(path, cut_row(path))


def cut_full(e):
    if not e.returned:
        return MERGE
    path = tuple(e.a.chosen)
    visit(path, "good")
    memory["out"] = list(e.a.out)
    return f"The end is reached, and every piece is a palindrome: {said(path, ' | ')}. An answer.", scene(path, cut_row(path), now="good", fresh=True)


def cut_undo(e):
    path, gone = tuple(e.a.chosen), e.b.chosen[-1]
    start = sum(map(len, path))
    longer = start + len(gone) < len(memory["s"])
    return f"Take the piece {gone} back. " + (f"Try a longer one: {memory['s'][start:start + len(gone) + 1]}." if longer else "It reached to the end, so there is no longer one" + (". Go back." if path else ". Done.")), scene(path, cut_row(path))


explain(
    "Palindrome Partitioning", "board", ("partitions", "extend"),
    plain="Cut a word into pieces so that every piece reads the same forwards and backwards. Find all ways to do it.",
    slow="Trying all 8192 ways to cut a word with 14 letters and testing every piece of each: the same beginnings are tested again and again.",
    idea="Decide only about the FIRST piece: 1 letter, 2 letters, 3 letters ... If it is no palindrome, everything that begins with it is hopeless and is never built. If it is one, the rest of the word is the same problem again.",
    recipe=dict(keep="The pieces cut off so far, and where the rest begins.", start="No piece.", step="Try every length for the next piece. Only palindromes go on.", why="Every way to cut has exactly one first piece. So nothing is missed and nothing appears twice.",
                answer="The nodes where the word is used up."),
    time="O(n · 2^n)", space="O(n) besides the answers", legend={**LEGEND, "b": "every second piece", "bad": "no palindrome", "a": "the choices that lead here, or a piece"},
    why=intro("Only ask about the first piece.",
              ("a a b: where to cut? There are two gaps, so 4 ways. For 14 letters there are 8192. Better decide step by step.", board(grid("s", list("aab"), "s", cols=range(3)))),
              ("The first piece can be a, aa or aab. a and aa read the same in both directions. aab does not, so forget it, and everything behind it.", board(grid("s", list("aab"), "s", cols=range(3), tones={0: "a", 1: "a"}))),
              ("After cutting off a, the rest is ab: a smaller word, and the same question. That is all the recursion does.", board(grid("s", list("aab"), "s", cols=range(3), tones={0: "a", 1: "b", 2: "b"})),
               ask("The rest is b b. Which first pieces are possible?", "b and bb", ("only b", "bb reads the same in both directions, too."), ("only bb", "A single letter is always a palindrome."))),
              label="The key insight"),
    notes={"cpp": "equal compares the piece with itself, read from the back.", "java": "StringBuilder.reverse turns the piece around.", "python": "piece[::-1] is the piece read from the back."},
    blocks={
        "start": text("Begin with no piece", "The recursion begins at the first letter."),
        "full": text("Everything cut?", "Then all pieces are palindromes, because no others were ever added."),
        "loop": text("Every length", "The next piece begins at start and can end anywhere behind it. Short ones first."),
        "check": text("A palindrome?", "If not, skip it together with everything that would come behind.", None, "Without the test, all 2^(n-1) ways would be printed."),
        "mirror": text("Compare with the mirror image", "A palindrome is equal to itself read backwards."),
        "choose": text("Cut it off", "Adds the piece to the list."),
        "deeper": text("The rest of the word", "The same question for what comes behind this piece."),
        "undo": text("Take it back", "Removes the piece and tries a longer one."),
        "io": IO,
    },
    frames={"start>": cut_open, "full": cut_full, "loop": lambda e: MERGE, "check": cut_check, "choose": cut_choose, "deeper": lambda e: MERGE, "undo": cut_undo,
            "start": lambda e: (f"All lengths are tried at every place: {plural(len(e.result), 'way')}.", scene((), cut_row(())))},
    cases=[
        case("Example", "Two ways.", "aab"),
        case("Everything fits", "The whole word is a palindrome, too.", "aba"),
        case("No long pieces", "Only single letters.", "abc"),
        case("One letter", "One way.", "z"),
    ])
