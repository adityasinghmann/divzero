"""Heaps that make a choice again and again: medians, jobs and projects."""
import heapq
from collections import Counter

from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening
from heap_draw import begin, heaps, match

# ═════════════════════════════════════════════════════════════════════════════
# Median of a Data Stream
# ═════════════════════════════════════════════════════════════════════════════

def low_value(i):
    return -memory["nums"][i]


def high_value(i):
    return memory["nums"][i]


def half(x):
    return f"{x:.1f}"


def two_view(seen, tones=None, middle=(), out=(), **values):
    nums, low, high = memory["nums"], memory["low"], memory["high"]
    side = {**{i: "a" for i in low}, **{i: "c" for i in high}}
    row = sorted(side, key=lambda i: (nums[i], i in high))
    n = len(nums)
    shown = {**side, **(tones or {})}
    line = {p: "good" if i in middle else shown[i] for p, i in enumerate(row)}
    subs = {**({low[0]: "largest"} if low else {}), **({high[0]: "smallest"} if high else {})}
    return board(grid("nums", nums, "nums", cols=range(n), tones={i: "out" for i in range(seen)} | ({seen: "now"} if 0 <= seen < n else {})),
                 grid("row", [*[nums[i] for i in row], *[None] * (n - len(row))], "all seen so far, in order (only to look at, the program does not have this)", tones=line),
                 grid("out", [*map(half, out), *[None] * (n - len(out))], "medians"),
                 graph=heaps((low, 0, 0.46), (high, 0.54, 1), tones={**shown, **{i: "good" for i in middle}}, subs=subs), **values)


def two_start(e):
    v = e.a
    big = len(v.nums) // 2 > 2
    begin(v.nums, 3 if big else 2, 150 if big else 90, 9 if big else 5, nums=v.nums, low=[], high=[], i=-1)
    return "Two heaps: the left one (blue) gets the smaller half, with its LARGEST number on top. The right one (orange) gets the larger half, with its SMALLEST on top.", two_view(-1)


def two_sort(e):
    v = e.a
    memory["i"] += 1
    i = memory["i"]
    x = v.x
    low = memory["low"]
    half_way = [-memory["nums"][j] for j in low]
    heapq.heappush(half_way, -x)
    joined = match(half_way, [*low, i], low_value)
    memory["low"] = joined
    first = f"{x} arrives. It goes into the left heap first.", two_view(i, {i: "now"}, out=v.out)
    mover = joined[0]
    memory["low"] = match(v.low, joined[1:], low_value)
    memory["high"] = match(v.high, [*memory["high"], mover], high_value)
    m = memory["nums"][mover]
    alone = len(joined) + len(memory["high"]) == 2
    second = (f"Then the largest on the left moves over to the right. That is {x} itself, for there is nobody else yet." if alone else f"Then the largest on the left, {'the ' + str(m) + ' itself' if mover == i else m}, moves over to the right. Now nobody on the left is larger than anybody on the right, whatever {x} was.", two_view(i, {mover: "now"}, out=v.out),
              ask(f"The left heap holds {names(sorted(memory['nums'][j] for j in joined))}. Which one moves to the right?", f"{m}, the largest", *([(f"{min(memory['nums'][j] for j in joined)}, the smallest", "Then a small number would stand in the larger half.")] if min(memory["nums"][j] for j in joined) != m else [("none of them", "We cannot know whether the new one belongs to the left.")])) if len(joined) > 1 else None)
    return [first, second]


def two_balance(e):
    v = e.a
    if len(v.low) == len(e.b.low):
        return MERGE
    mover = memory["high"][0]
    m = memory["nums"][mover]
    memory["high"] = match(v.high, memory["high"][1:], high_value)
    memory["low"] = match(v.low, [*memory["low"], mover], low_value)
    return f"Now the right one has more. The left one should have just as many, or one more. So the smallest on the right, {m}, comes back to the left.", two_view(memory["i"], {mover: "now"}, out=v.out)


def two_median(e):
    v = e.a
    nums = memory["nums"]
    low, high = memory["low"], memory["high"]
    n = len(low) + len(high)
    m = v.out[-1]
    if n % 2:
        return (f"{plural(n, 'number')}, so there is one in the middle: the top of the left heap, {half(m)}.", two_view(memory["i"], None, [low[0]], v.out),
                ask(f"{n} numbers have arrived. Where is the median?", "on top of the left heap", ("on top of the right heap", "The left heap has one more, so the middle is on its side."), ("we must sort first", "The two halves are enough."))) if n > 1 else (f"Only one number, so it is the median: {half(m)}.", two_view(memory["i"], None, [low[0]], v.out))
    a, b = nums[low[0]], nums[high[0]]
    return (f"{n} numbers: two stand in the middle, the two tops. Their mean is ({a} + {b}) / 2 = {half(m)}." if min(a, b) >= 0 else f"{n} numbers: two stand in the middle, the two tops, {a} and {b}. Half of their sum is {half(m)}.", two_view(memory["i"], None, [low[0], high[0]], v.out),
            ask(f"The tops are {a} and {b}, and both heaps have the same size. What is the median?", half(m), (half(a), "With an even count, both middle numbers matter."), (half(b), "With an even count, both middle numbers matter.")) if a != b else None)


def two_done(e):
    return f"All medians: {', '.join(map(half, e.result))}. Each arrival cost only a few steps.", two_view(len(memory["nums"]), None, (), e.result)


def halves(tones, row=(1, 2, 3, 5, 8, 9, 12), **values):
    return board(grid("s", [*row, *[None] * (7 - len(row))], "in order", tones=tones), **values)


explain(
    "Median of a Data Stream", "board", "medians",
    plain="Numbers arrive one by one. After each one: which is in the middle, if you put all of them in order?",
    slow="Keeping a sorted list: each arrival may have to push up to 50,000 numbers aside.",
    idea="The median only needs the middle, not the full order. So keep two halves: the smaller numbers and the larger ones. Of the smaller half you only want the largest, of the larger half only the smallest. Two heaps deliver exactly that.",
    recipe=dict(keep="A heap with the smaller half (largest on top) and one with the larger half (smallest on top).", start="Two empty heaps.", step="Put the number in on the left, move the largest from there to the right. If the right has more now: move its smallest back.",
                why="After that, nobody on the left is larger than anybody on the right, and the sizes differ by one at most. So the middle is on top.", answer="The top of the left heap, or the mean of both tops."),
    time="O(log n) for each number", space="O(n)", legend={"now": "arrives, or changes sides", "a": "the smaller half", "c": "the larger half", "good": "the middle", "out": "seen"},
    why=intro("You need only the middle.",
              ("Seven numbers in order. The median is the one in the middle: 5. The order among the others does not matter at all.", halves({3: "good"})),
              ("So split them: the smaller half on the left, the larger half on the right. You must only know the border: the largest on the left, the smallest on the right.", halves({**{k: "a" for k in range(4)}, **{k: "c" for k in range(4, 7)}}), ask("The left half holds 1, 2, 3 and 5. Which of them do you need for the median?", "only 5, the largest", ("all four", "The order inside the half does not matter."), ("only 1, the smallest", "The middle is where the halves meet."))),
              ("With an even count, two numbers stand in the middle. The median is their mean: (3 + 5) / 2 = 4.", halves({2: "good", 3: "good"}, (1, 2, 3, 5, 8, 9))),
              label="The key insight"),
    notes={"cpp": "A priority_queue has the largest on top. For the right half, greater<> turns it around.", "java": "A PriorityQueue has the smallest on top. For the left half, reverseOrder turns it around.", "python": "heapq has the smallest on top. So the left half stores -x, and its largest number becomes the smallest."},
    blocks={
        "start": text("Two empty heaps", "Left: the largest on top. Right: the smallest on top."),
        "sort": text("In on the left, over to the right", "This way the number ends up on the correct side without any comparison of our own.", None, "Putting it on the right directly could place a small number in the larger half."),
        "balance": text("Even out the sizes", "The left heap has as many as the right one, or one more."),
        "median": text("Read the median", "Odd count: the top on the left. Even count: the mean of both tops."),
        "done": text("All medians", "One for each number that arrived."),
        "io": text("Read the input", "Prints each median with one digit after the point."),
    },
    frames={"start": opening("out")(two_start), "sort": two_sort, "balance": two_balance, "median": two_median, "done": two_done},
    cases=[
        case("Example", "Three numbers, already in order.", [1, 2, 3]),
        case("In any order", "Watch how each one finds its side.", [5, 15, 1, 3, 8]),
        case("Equal and negative", "Both work without any change.", [-2, -2, 4]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Task Scheduler
# ═════════════════════════════════════════════════════════════════════════════

def left_of(i):
    return -memory["left"][i]


def plan_rounds(tasks, n):
    """How many rounds the program will need: only for the size of the picture."""
    heap, rounds = sorted(Counter(tasks).values()), 0
    while heap:
        ran = heap[-(n + 1):]
        heap = sorted(heap[:-(n + 1)] + [c - 1 for c in ran if c > 1])
        rounds += 1
    return rounds


def desk(fresh=None, **values):
    order, rest, letters = memory["order"], memory["rest"], memory["letters"]
    width = memory["n"] + 1
    slots = memory["slots_used"]
    rows = [[*r, *[None] * (width - len(r))] for r in slots] + [[None] * width for _ in range(memory["rounds"] - len(slots))]
    tones = {(r, c): "out" if x == "–" else "a" for r, line in enumerate(rows) for c, x in enumerate(line) if x}
    if fresh is not None and slots:
        tones[len(slots) - 1, len(slots[-1]) - 1] = "now"
    beside = {i: (0.93, k / max(1, min(width, len(letters)) - 1)) for k, i in enumerate(rest)}
    return board(grid("t", rows, f"the timetable, {plural(width, 'slot')} in each round (–: a pause)", heads=[f"round {k + 1}" for k in range(len(rows))], tones=tones),
                 graph=heaps((order, 0, 0.78), tones={**{i: "c" for i in rest}, **({fresh: "now"} if fresh in rest else {})}, subs={i: f"{memory['left'][i]} left" for i in [*order, *rest]}, beside=beside), **values)


def jobs_start(e):
    v = e.a
    count = Counter(v.tasks)
    letters = list(count)
    deep = len(letters).bit_length()
    begin(letters, max(2, deep), {1: 90, 2: 90, 3: 150}[deep], 5 if deep < 3 else 6, letters=letters, left=[count[c] for c in letters], n=v.n, rest=[], slots_used=[], rounds=plan_rounds(v.tasks, v.n))
    memory["order"] = match(v.heap, range(len(letters)), left_of)
    return (f"Count the jobs of each letter and put the letters into a heap, the most frequent one on top. The most frequent one needs the most pauses, so it should run as early as possible. Time goes in rounds of {plural(v.n + 1, 'slot')}.", desk(time=0))


def jobs_round(e):
    v, b = e.a, e.b
    if len(v.heap) == len(b.heap):
        return MERGE
    if not hasattr(b, "ran") or not memory.get("open"):
        memory["open"] = True
        memory["slots_used"].append([])
    order = memory["order"]
    top = order[0]
    letter = memory["letters"][top]
    others = [memory["left"][i] for i in order[1:]]
    memory["left"][top] -= 1
    memory["order"] = match(v.heap, [order[-1], *order[1:-1]] if len(order) > 1 else [], left_of)
    memory["slots_used"][-1].append(letter)
    left = memory["left"][top]
    if left:
        memory["rest"].append(top)
    many = left + 1
    return (f"Slot {len(memory['slots_used'][-1])} of round {len(memory['slots_used'])}: {letter} runs. " + (f"No other waiting letter has more jobs left than {letter} with {many}. " if others else "") + (f"Now {left} {'is' if left == 1 else 'are'} left, and {letter} must wait for the next round." if left else f"That was the last {letter}."), desk(top, time=v.time),
            ask(f"Still waiting: {names([f'{memory['letters'][i]} ({memory['left'][i] + (i == top)})' for i in order])}. Which one should run now?", letter, *[(memory["letters"][i], f"{letter} has more left, so it needs more pauses later.") for i in order[1:] if memory["left"][i] < many][:2]) if any(x < many for x in others) else None)


def jobs_back(e):
    v = e.a
    rest = memory["rest"]
    if not rest or len(v.heap) < len(memory["order"]) + len(rest):
        return MERGE
    memory["order"] = match(v.heap, memory["order"] + rest, left_of)
    came = [memory["letters"][i] for i in rest]
    memory["rest"] = []
    memory["came"] = came
    return MERGE


def jobs_time(e):
    v = e.a
    row = memory["slots_used"][-1]
    pauses = v.n + 1 - len(row)
    ran = len(row)
    memory["open"] = False
    came = memory.pop("came", [])
    if v.heap:
        row += ["–"] * pauses
        back = f"{names(came)} {'goes' if len(came) == 1 else 'go'} back into the heap. " if came else ""
        return (back + f"Something is left to do, so the whole round counts: {plural(v.n + 1, 'unit')}" + (f", {'one' if pauses == 1 else pauses} of them {'a pause' if pauses == 1 else 'pauses'}." if pauses else f"{', no pause needed' if v.n else ''}."), desk(time=v.time),
                ask(f"{plural(ran, 'job')} ran in this round of {v.n + 1}. How much time does the round take?", v.n + 1, (ran, "The next round may not start earlier, or two equal letters would be too close.")) if pauses else None)
    return f"Nothing is left. After the last job nobody has to pause, so this round takes only {plural(ran, 'unit')}.", desk(time=v.time)


def jobs_done(e):
    return f"Done after {plural(e.result, 'unit')} of time.", desk(answer=e.result)


def table(rows, tones=None, **values):
    return board(grid("t", rows, "the timetable", heads=["round 1", "round 2", "round 3"], tones=tones), **values)


explain(
    "Task Scheduler", "board", "shortest_time",
    plain="Each job takes one unit of time. Between two jobs with the same letter there must be at least n units. How fast can everything be done?",
    slow="Trying every order of the jobs: with 20 different jobs there are already more than 2 quintillion.",
    idea="Think in rounds of n + 1 slots. Within a round, each letter runs at most once, so equal letters are always far enough apart. In each round, take the letters with the most jobs left: they need the most rounds. If there are too few letters, the rest of the round is a pause.",
    recipe=dict(keep="A heap with how many jobs each letter has left, the largest on top.", start="Count the letters.", step="Take up to n + 1 letters off the top and run each once. Put back those that have jobs left.",
                why="The most frequent letter decides how many rounds are needed. Whoever leaves it for later only makes pauses at the end.", answer="n + 1 units for each full round, and for the last one only the slots that were used."),
    time="O(n log 26) for n jobs", space="O(26)", legend={"now": "runs now", "a": "waiting, or done", "c": "must wait for the next round", "out": "a pause"},
    why=intro("Rounds instead of single moments.",
              ("AAABBB with n = 2. Between two A there must be at least 2 other units. So plan rounds of 3 slots, and let each letter run once per round.", table([["A", None, None], ["A", None, None], ["A", None, None]], {(r, 0): "now" for r in range(3)})),
              ("Now fill the gaps with B. Two slots stay empty: these are pauses. After the last B nothing has to follow, so it takes 3 + 3 + 2 = 8.", table([["A", "B", "–"], ["A", "B", "–"], ["A", "B", None]], {(0, 2): "out", (1, 2): "out", **{(r, c): "a" for r in range(3) for c in range(2)}}, time="3 + 3 + 2 = 8"),
               ask("How could the pauses be used?", "with a third letter", ("with more A", "Then two A would be too close."), ("with more B", "Then two B would be too close."))),
              ("Why the most frequent first? If A ran only at the end, you would have A – – A – – A there: only pauses between them, and nothing left to fill them.", table([["A", "–", "–"], ["A", "–", "–"], ["A", None, None]], {(0, 1): "out", (0, 2): "out", (1, 1): "out", (1, 2): "out", **{(r, 0): "now" for r in range(3)}})),
              label="The key insight"),
    notes={"cpp": "A priority_queue has the largest on top.", "java": "reverseOrder puts the largest on top.", "python": "heapq has the smallest on top. With -times, the most frequent letter becomes the smallest."},
    blocks={
        "start": text("Count the letters", "Which letter it is does not matter for the time, only how many jobs it has."),
        "round": text("One round", "Up to n + 1 different letters run once each, those with the most jobs left first."),
        "back": text("Back into the heap", "Only now, after the round. So no letter runs twice in the same round.", None, "Putting a letter back at once would let it run again in the next slot."),
        "time": text("How long was the round?", "The full n + 1 units if something is left, otherwise only the jobs that ran."),
        "done": text("The total time", "The sum of all rounds."),
        "io": text("Read the input", "Reads the jobs and n."),
    },
    frames={"start": opening("time")(jobs_start), "round": jobs_round, "back": jobs_back, "time": jobs_time, "done": jobs_done},
    cases=[
        case("Example", "Two pauses cannot be avoided.", "AAABBB", 2),
        case("No pause needed", "There are enough other letters.", "ACABDB", 1),
        case("No waiting time", "n = 0: one job after another.", "AAB", 0),
        case("One letter", "Only pauses between the jobs.", "AA", 3),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Maximize Capital
# ═════════════════════════════════════════════════════════════════════════════

def gain(i):
    return -memory["projects"][i][1]


def most_waiting(k, w, projects):
    """How many projects are in the heap at the same time: only for the size of the picture."""
    waiting, start, most = [], 0, 0
    for _ in range(k):
        while start < len(projects) and projects[start][0] <= w:
            waiting.append(projects[start][1])
            start += 1
        most = max(most, len(waiting))
        if waiting:
            w += waiting.pop(waiting.index(max(waiting)))
    return most


def shop(w, order, fresh=None, picked=None, **values):
    projects = memory["projects"]
    done = memory["done"]
    n = len(projects)
    tones = {}
    for i in range(n):
        tone = "now" if i == fresh else "good" if i == picked else "out" if i in done else "a" if i in order else None
        if tone:
            tones[0, i] = tones[1, i] = tone
    colours = {**({fresh: "now"} if fresh is not None else {}), **({picked: "good"} if picked is not None else {})}
    return board(grid("p", [[p[0] for p in projects], [p[1] for p in projects]], "the projects, cheapest first", heads=["needs", "profit"], tones=tones),
                 graph=heaps((order, 0, 1), tones=colours, beside={picked: (0.95, 0)} if picked is not None else None), capital=w, **{"projects left to do": memory["k"] - len(done)}, **values)


def shop_start(e):
    v = e.a
    deep = most_waiting(v.k, v.w, v.projects).bit_length()
    begin([p[1] for p in v.projects], max(2, deep), 90 if deep < 3 else 140, 5, projects=v.projects, k=v.k, done=[], order=[])
    return f"Sort the projects by what they need. You have {v.w} and may do {plural(v.k, 'project')}. The heap will hold the profits of all projects you can afford, the largest on top.", shop(v.w, [])


def shop_unlock(e):
    v, b = e.a, e.b
    if len(v.profits) == len(b.profits):
        return MERGE
    i = b.start
    need, profit = v.projects[i]
    memory["order"] = match(v.profits, [*memory["order"], i], gain)
    return f"The next project needs {need}, and you have {v.w}: affordable. Its profit of {profit} goes into the heap.", shop(v.w, memory["order"], i)


def shop_stuck(e):
    v = e.a
    if v.profits:
        return MERGE
    if v.start < len(v.projects):
        return f"The heap is empty, and the cheapest project left needs {v.projects[v.start][0]}. You have only {v.w}. No way to earn more, so stop.", shop(v.w, [])
    return "Every project has been done, so there is nothing left to choose. Stop.", shop(v.w, [])


def shop_best(e):
    v, b = e.a, e.b
    order = memory["order"]
    top = order[0]
    need, profit = v.projects[top]
    memory["order"] = match(v.profits, [order[-1], *order[1:-1]] if len(order) > 1 else [], gain)
    memory["done"].append(top)
    offers = sorted((v.projects[i][1] for i in order), reverse=True)
    return (f"Do the affordable project with the largest profit: {profit}. The capital grows from {b.w} to {v.w}." + (" What a project needs is not spent, you only must have it." if len(memory["done"]) == 1 else ""), shop(v.w, memory["order"], None, top),
            ask(f"You can afford projects with the profits {names(offers)}. Which one do you do?", f"the one with {profit}", (f"the one with {offers[-1]}", "More profit is always better: all of them are affordable, and each counts as one project.")) if len(set(offers)) > 1 else None)


def shop_done(e):
    n = len(memory["done"])
    return f"{plural(n, 'project') if n else 'No project'} done. The final capital is {e.result}.", shop(e.result, memory["order"], answer=e.result)


def market(tones, w):
    return board(grid("p", [[0, 1, 1, 3], [1, 2, 3, 9]], "the projects, cheapest first", heads=["needs", "profit"], tones={(r, c): t for c, t in tones.items() for r in (0, 1)}), capital=w)


explain(
    "Maximize Capital", "board", "richest",
    plain="Each project needs a minimum capital and brings a profit. You may do at most k of them, one after another. How rich can you get?",
    slow="Trying every choice of projects in every order: already 20 projects have more than 2 quintillion orders.",
    idea="What a project needs is not spent, so capital only ever grows. That means: a project you can afford now, you can also afford later. So nothing speaks against always doing the most profitable one you can afford. A heap finds it.",
    recipe=dict(keep="A heap with the profits of all affordable projects, the largest on top.", start="The projects, sorted by what they need.", step="Put all newly affordable projects into the heap. Do the one on top.",
                why="With more capital you can afford everything you could afford with less. So the largest profit is never a bad choice.", answer="The capital after k projects, or when nothing is affordable any more."),
    time="O(n log n)", space="O(n)", legend={"now": "affordable now", "a": "in the heap", "good": "chosen", "out": "done", "bad": "too expensive"},
    why=intro("The best one you can afford.",
              ("You have 0, and may do two projects. Only one is affordable: the one that needs 0. So do it, and get 1.", market({0: "good", 1: "bad", 2: "bad", 3: "bad"}, 0)),
              ("Now you have 1, and two more are affordable. Which one? The one with profit 3, because both cost one of your two chances.", market({0: "out", 1: "a", 2: "good", 3: "bad"}, 1),
               ask("Could it be better to take the smaller profit first?", "no, more capital opens more projects", ("yes, to save the large one for later", "The number of projects is limited, so every small one takes the place of a large one."), ("yes, if it needs less", "What it needs is not spent."))),
              ("With 4 you could even afford the project that needs 3. Because the projects are sorted, you only look at the next one: each is looked at once.", market({0: "out", 1: "a", 2: "out", 3: "now"}, 4)),
              label="The key insight"),
    notes={"cpp": "The capital can grow beyond 32 bits, so it is a long long.", "java": "The capital can grow beyond 32 bits, so it is a long.", "python": "heapq has the smallest on top. With -profit, the largest profit becomes the smallest. w -= -profit adds it."},
    blocks={
        "start": text("Sort by what they need", "Then the affordable ones always stand at the front."),
        "unlock": text("What has become affordable?", "The pointer only moves forward, because capital never shrinks."),
        "stuck": text("Nothing affordable?", "Then no project can be done, and it stays that way."),
        "best": text("Do the best one", "The top of the heap has the largest profit."),
        "done": text("The final capital", "After k projects, or earlier if nothing was affordable."),
        "io": text("Read the input", "Reads k, the capital and the projects."),
    },
    frames={"start": opening("start")(shop_start), "unlock": shop_unlock, "stuck": shop_stuck, "best": shop_best, "done": shop_done},
    cases=[
        case("Example", "The first project opens the way to the others.", 2, 0, [(0, 1), (1, 2), (1, 3)]),
        case("One leads to the next", "Each profit makes the next project affordable.", 3, 1, [(1, 2), (3, 4), (2, 1), (7, 9), (20, 50)]),
        case("Too poor", "There is one project, but it needs more.", 1, 0, [(1, 5)]),
        case("Fewer projects than allowed", "Everything gets done.", 4, 5, [(2, 1), (0, 3)]),
    ])
