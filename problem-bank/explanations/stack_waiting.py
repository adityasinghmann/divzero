"""Stacks of things that wait until something larger (or smaller) comes along."""
from board import ask, board, grid, intro, marks
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening
from stack_draw import pile


def begin(**more):
    memory.clear()
    memory.update(at=None, **more)


def pointer(width, i, name):
    """One word under the bars, which glides along."""
    before, memory["at"] = memory.get("at"), i
    return marks(width, {name: i}, {name: before} if before is not None else None, {name: "now"}, name="here")


# ═════════════════════════════════════════════════════════════════════════════
# Daily Temperatures
# ═════════════════════════════════════════════════════════════════════════════

def weather(e, i=None, tones=None, wait_tones=None, stack_tones=None, **values):
    v = e.a
    t = v.temperatures
    waiting = {k: "a" for k in v.stack}
    answered = [w if w or memory["done"].get(k) else None for k, w in enumerate(v.wait)]
    return board(grid("t", t, "temperatures (blue: still waiting for a warmer day)", cols=range(len(t)), tones={**waiting, **({i: "now"} if i is not None else {}), **(tones or {})}, look="bars"), pointer(len(t), i, "today"),
                 *pile([(k, t[k]) for k in v.stack], memory["size"], "the waiting days (top on the right)", stack_tones, heads=["day", "degrees"]),
                 grid("wait", answered, "days to wait", cols=range(len(t)), tones=wait_tones), **values)


def deepest(values, leaves):
    """How high the stack gets. leaves(top, x): x sends the top away."""
    stack, most = [], 0
    for x in values:
        while stack and leaves(stack[-1], x):
            stack.pop()
        stack.append(x)
        most = max(most, len(stack))
    return most


def day_start(e):
    begin(size=max(4, deepest(e.a.temperatures, lambda a, b: a < b) + 1), done={})
    return "Go through the days. A day that has not seen a warmer one yet waits on the stack.", weather(e)


def day_warmer(e):
    v = e.a
    d, i = v.day, v.i
    t = v.temperatures
    memory["done"][d] = True
    next_ = f" Is day {v.stack[-1]} below it colder than {t[i]}, too? {t[v.stack[-1]]}: {'yes, it is next.' if t[v.stack[-1]] < t[i] else 'no. So nobody further down is either.'}" if v.stack else " The stack is empty now."
    return (f"Day {i} has {t[i]} degrees. On top waits day {d} with {t[d]}: here is its warmer day! It has waited {i} - {d} = {plural(i - d, 'day')}, and leaves the stack.{next_}", weather(e, i, {d: "good"}, {d: "good"}),
            ask(f"Day {i} is warmer than day {d}, which is on top. What is the answer for day {d}?", i - d, (i, "That is the number of the day, not how long it took."), (t[i] - t[d], "That is how much warmer it is. We count days."), (i - d + 1, "From day to day: subtract the two numbers.")))


def day_push(e):
    v = e.a
    i, t = v.i, v.temperatures
    below = e.b.stack
    if not below:
        said = f"Day {i}, {t[i]} degrees. Nobody is waiting. It begins to wait itself."
    else:
        said = f"Day {i}, {t[i]} degrees. The top has {t[below[-1]]}, that is not colder. So day {i} lies down on top and waits. The stack goes down from left to right: {', '.join(str(t[k]) for k in v.stack)}."
    return said, weather(e, i, stack_tones={len(v.stack) - 1: "now"})


def day_done(e):
    v = e.b
    left = v.stack
    for k in left:
        memory["done"][k] = True
    return f"No more days. {'Day' if len(left) == 1 else 'Days'} {names(left)} never saw a warmer one, so {'its answer stays' if len(left) == 1 else 'their answers stay'} 0. Each day went onto the stack once and off at most once.", weather(e, None, None, {k: "good" for k in left})


def queue_of(heights, tones, **values):
    return board(grid("b", heights, "people in a queue, looking to the right", cols=range(len(heights)), tones=tones, look="bars"), **values)


explain(
    "Daily Temperatures", "board", "waiting_days",
    plain="For each day: after how many days does it get warmer?",
    slow="Looking ahead from each day: up to 5 billion steps for 100,000 days, if it only gets colder.",
    idea="Turn it around: do not search for each day, let the days wait. When a new day comes, it answers all waiting days that are colder. Those are on top of the stack, because the waiting days always get colder towards the top.",
    recipe=dict(keep="A stack of days that still wait for a warmer one, the coldest on top.", start="Nobody waits. All answers are 0.", step="As long as the top is colder than today: take it off and write its answer. Then today lies down on top.",
                why="If the top is not colder than today, nobody below is either, because they are at least as warm as the top.", answer="The waiting times. Who is left on the stack keeps 0."),
    time="O(n)", space="O(n)", legend={"now": "today", "a": "still waiting", "good": "answered now", "out": "cannot see further", "b": "the first taller one", "bad": "hidden"},
    why=intro("Who can still see to the right?",
              ("People in a queue look to the right. Each one asks: who is the first person taller than me?", queue_of([5, 3, 2, 4, 6], {})),
              ("5, 3 and 2 have come so far. Nobody has an answer yet. Notice: whoever waits gets smaller from left to right. If somebody taller had come, the smaller one would have an answer already.", queue_of([5, 3, 2, 4, 6], {0: "a", 1: "a", 2: "a"})),
              ("Now 4 comes. It is taller than 2: an answer for 2. Taller than 3: an answer for 3. But not taller than 5, so 5 goes on waiting. And we did not have to look any further.", queue_of([5, 3, 2, 4, 6], {0: "a", 1: "good", 2: "good", 3: "now"}),
               ask("9, 7, 4 and 1 are waiting. 5 comes. Who gets an answer?", "4 and 1", ("only 1", "5 is larger than 4, too."), ("7, 4 and 1", "5 is not larger than 7."))),
              ("The answers always come from the right end of the waiting ones: the last one who came is asked first. That is a stack.", queue_of([5, 3, 2, 4, 6], {0: "a", 3: "a", 4: "now"})),
              label="The key insight"),
    notes={"cpp": "The stack holds day numbers, not temperatures. The temperature can be looked up, the distance could not.", "java": "The stack holds day numbers, not temperatures. The temperature can be looked up, the distance could not.",
           "python": "The stack holds day numbers, not temperatures. The temperature can be looked up, the distance could not."},
    blocks={
        "start": text("Nobody waits", "All answers are 0, for the days that will never see a warmer one.", "The while loop inside the for loop is not slow: each day is taken off at most once in the whole run."),
        "warmer": text("An answer for the top", "Today is warmer than the day on top. The answer is the distance between them."),
        "push": text("Today waits", "Everybody colder is gone. So today is the coldest one and lies on top.", None, "Without taking off the colder ones first, the stack would not be sorted any more."),
        "done": text("The answers", "Who still waits keeps the 0."),
        "io": text("Read the input", "Reads the temperatures and prints the waiting times."),
    },
    frames={"start": opening("stack")(day_start), "warmer": day_warmer, "push": day_push, "done": day_done},
    cases=[
        case("Example", "One warm day can answer several others.", [50, 60, 70, 45, 40, 55, 80, 65]),
        case("Only colder", "Everybody waits until the end.", [90, 70, 50]),
        case("Equally warm", "Equal is not warmer.", [30, 30]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Next Greater Element in a Circular Array
# ═════════════════════════════════════════════════════════════════════════════

def circle(e, tones=None, answer_tones=None, stack_tones=None, i=None, **values):
    v = e.a
    nums = v.nums
    known = [a if a != -1 or memory.get("end") else None for a in v.answer]
    if i is not None:
        values["round"] = "1" if v.step < v.n else "2 (nobody new waits)"
    return board(grid("nums", nums, "nums (blue: still waiting for something larger)", cols=range(len(nums)), tones={**{k: "a" for k in v.stack}, **({i: "now"} if i is not None else {}), **(tones or {})}, look="bars"), pointer(len(nums), i, "here"),
                 *pile([(k, nums[k]) for k in v.stack], memory["size"], "who is waiting (top on the right)", stack_tones, heads=["place", "number"]),
                 grid("answer", known, "answer", cols=range(len(nums)), tones=answer_tones), **values)


def circle_start(e):
    begin(size=max(4, deepest(e.a.nums, lambda a, b: a < b) + 1))
    return "The numbers stand in a circle: after the last one comes the first one again. So go round twice. In the first round, everybody lines up to wait. The second round only brings answers.", circle(e)


def circle_larger(e):
    v, b = e.a, e.b
    k = b.stack[-1]
    x, y = v.nums[k], v.nums[v.i]
    second = v.step >= v.n
    return (f"{y} at place {v.i} is larger than {x}, which waits on top. So the answer for place {k} is {y}." + (" It lies behind the end of the list, that is why the second round is needed." if second and k >= v.i else ""), circle(e, {k: "good"}, {k: "good"}, i=v.i),
            ask(f"Here is {y}. On top waits {x}. What happens?", f"{x} gets the answer {y}", (f"{y} lies down on top", f"Not yet: first everybody smaller than {y} has to leave."), (f"{y} gets the answer {x}", f"{x} is smaller. We look for something larger.")))


def circle_push(e):
    v = e.a
    x = v.nums[v.i]
    below = e.b.stack
    if v.step >= v.n:
        if v.stack and v.nums[v.stack[-1]] == x and v.stack[-1] == v.i:
            return f"Second round, place {v.i}: {x} meets itself again. Nothing on the way was larger, so nobody else will be either.", circle(e, i=v.i)
        return f"Second round, place {v.i}: {x}. The top waits for more than {v.nums[v.stack[-1]]}, so {x} is no help. It has had its turn to line up and does not wait again.", circle(e, i=v.i)
    return (f"Place {v.i}: {x}. " + (f"The top, {v.nums[below[-1]]}, is not smaller. " if below else "") + (f"So {x} waits as well." if below else f"Nobody is waiting, so {x} is the first."), circle(e, i=v.i, stack_tones={len(v.stack) - 1: "now"}))


def circle_done(e):
    memory["end"] = True
    left = [k for k, a in enumerate(e.result) if a == -1]
    return f"Two rounds are enough: everybody has seen the whole circle. Still waiting: {names([e.b.nums[k] for k in left])}. Nothing is larger, so the answer is -1.", circle(e, {k: "good" for k in left}, {k: "good" for k in left})


def ring_row(tones, **values):
    return board(grid("r", [3, 8, 4, 1, 3, 8, 4, 1], "the same circle, written down twice", cols=[0, 1, 2, 3, 0, 1, 2, 3], tones=tones, look="bars"), **values)


explain(
    "Next Greater Element in a Circular Array", "board", "next_greater",
    plain="For each number in a circle: which is the first larger number when you go on to the right, and around the end if necessary?",
    slow="Going round from each number: up to 10 billion steps for 100,000 numbers.",
    idea="The same waiting stack as in Daily Temperatures. The circle needs only one more thought: walk along the list twice. In the second round, the numbers at the beginning can answer those that still wait at the end.",
    recipe=dict(keep="A stack of places that still wait for something larger, the smallest on top.", start="All answers are -1.", step="As long as the top is smaller than the number here: take it off, the number is its answer. In the first round, the place then waits itself.",
                why="After two rounds, each number has seen the whole circle once. More cannot come.", answer="The answers. Whoever still waits keeps -1: these are the largest numbers."),
    time="O(n)", space="O(n)", legend={"now": "here", "a": "still waiting", "good": "answered now", "out": "second copy", "b": "around the end"},
    why=intro("Unroll the circle.",
              ("3 8 4 1 in a circle. For 3 it is easy: 8. But for 4? To the right there is only 1, then the list ends, and it goes on with 3 and 8.", ring_row({2: "now", 3: "a", 4: "out", 5: "out", 6: "out", 7: "out"})),
              ("Write the list down twice, one after the other. Now \"around the end\" is just \"further right\". From 4: 1, 3, 8. The answer is 8.", ring_row({2: "now", 3: "a", 4: "a", 5: "good", 6: "out", 7: "out"}),
               ask("And for the 1 at place 3?", 3, (8, "3 comes earlier, and it is larger than 1."), (-1, "Around the end there is something larger."))),
              ("And for 8? In the second copy it meets itself. So it has seen the whole circle, and nothing was larger: -1. That is why two copies are enough. We do not even have to write them down: place % 4 gives the same.", ring_row({1: "now", 2: "a", 3: "a", 4: "a", 5: "good"})),
              label="The key insight"),
    notes={"cpp": "step % n turns the steps 0 to 2n - 1 into places, twice around.", "java": "step % n turns the steps 0 to 2n - 1 into places, twice around.", "python": "step % n turns the steps 0 to 2n - 1 into places, twice around."},
    blocks={
        "start": text("Twice around", "All answers are -1. The steps go from 0 to 2n - 1, and step % n is the place."),
        "larger": text("An answer for the top", "The number here is larger than the one on top. It is the first larger one, otherwise the top would have left before."),
        "push": text("Wait, but only in the first round", "In the second round everybody has waited already.", None, "Pushing again would do no harm to the answers, but the stack would hold every place twice."),
        "done": text("The answers", "Only the largest numbers are left. Their answer is -1."),
        "io": text("Read the input", "Reads the numbers and prints the answers."),
    },
    frames={"start": opening("stack")(circle_start), "larger": circle_larger, "push": circle_push, "done": circle_done},
    cases=[
        case("Example", "The last 1 finds the 2 in the second round.", [1, 2, 1]),
        case("Four numbers", "4 and 1 have to look around the end.", [3, 8, 4, 1]),
        case("All equal", "Equal is not larger.", [5, 5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Largest Rectangle in Histogram
# ═════════════════════════════════════════════════════════════════════════════

def bars(e, i=None, tones=None, area=None, stack_tones=None, shown=None, **values):
    v = e.a
    h = v.heights
    n = len(h)
    stack = v.stack if shown is None else shown
    return board(grid("h", h, "heights, with an extra 0 at the end (blue: may still grow to the right)", cols=range(n), tones={**{k: "a" for k in stack}, **({i: "now"} if i is not None else {}), **(tones or {})}, look="bars", area=area), pointer(n, i, "here"),
                 *pile([(k, h[k]) for k in stack], memory["size"], "bars that can still grow (top on the right)", stack_tones, heads=["place", "height"]), best=v.best, **values)


def hist_start(e):
    begin(size=max(4, deepest(e.a.heights, lambda a, b: a >= b) + 1), record=(0, 0, 0))
    return "Imagine for each bar: a rectangle of exactly this height, as wide as possible. How far does it reach? The extra bar of height 0 at the end will finish all of them.", bars(e)


def hist_close(e):
    v, b = e.a, e.b
    k = b.stack[-1]
    i, h = v.i, v.height
    width = i - v.left
    size = h * width
    better = v.best > b.best
    if better:
        memory["record"] = v.left, i - 1, h
    left = f"On the left, the next lower bar is at place {v.stack[-1]}" if v.stack else "On the left there is no lower bar any more"
    right = "The bar here is just as high. It will wait for both of them, so this one can be closed. " if v.heights[i] == h and i < len(v.heights) - 1 else f"The bar here has height {v.heights[i]}, " + (f"not higher than {h}. " if v.heights[i] == h else f"lower than {h}. ")
    return (f"{right}The rectangle of height {h} ends before place {i}. {left}. It reaches from {v.left} to {i - 1}: {h} · {width} = {size}." + (" A new record!" if better else ""), bars(e, i, {k: "good"}, (v.left, i - 1, h) if h else None, size=size),
            ask(f"The rectangle of height {h} reaches from place {v.left} to place {i - 1}. How large is it?", size, (h * (width + 1), f"Place {i} is lower and does not belong to it."), (h, "It is wider than one bar.") if width > 1 else (0, "The bar itself counts.")) if h else None)


def hist_push(e):
    v = e.a
    i = v.i
    h = v.heights[i]
    if i == len(v.heights) - 1:
        return MERGE
    below = e.b.stack
    said = f"Place {i}, height {h}. " + (f"The top is lower ({v.heights[below[-1]]}), so its rectangle goes on through this bar. " if below else "Nothing is open. ")
    return said + "The rectangle of this bar begins. We do not know yet where it ends, so it waits.", bars(e, i, stack_tones={len(v.stack) - 1: "now"})


def hist_done(e):
    a, b, h = memory["record"]
    e.a.best = e.result
    return f"Every bar has been closed once. The largest rectangle has height {h}, from place {a} to place {b}: {h} · {b - a + 1} = {e.result}." if e.result else "All heights are 0, so there is no rectangle.", bars(e, None, None, (a, b, h) if e.result else None, shown=[], answer=e.result)


def skyline(tones, area=None, **values):
    return board(grid("h", [2, 1, 5, 6, 2, 3], "a histogram", cols=range(6), tones=tones, look="bars", area=area), **values)


explain(
    "Largest Rectangle in Histogram", "board", "largest_rectangle",
    plain="Bars of different heights stand side by side. How large is the largest rectangle that fits into them?",
    slow="Trying every beginning and every end: 5 billion pairs for 100,000 bars.",
    idea="The best rectangle is exactly as high as one of its bars. So ask each bar: how wide is a rectangle of YOUR height? It reaches to the next lower bar on both sides. A stack with rising heights knows both: the lower one on the left lies right below on the stack, and the lower one on the right is the bar that throws it off.",
    recipe=dict(keep="A stack of bars whose rectangle is not finished, lower ones below.", start="An empty stack, and an extra bar of height 0 at the end.", step="As long as the top is not lower than the bar here: its rectangle ends. Compute it. Then this bar waits.",
                why="Everything between the bar below on the stack and the top was higher than the top. Otherwise it would still be there.", answer="The largest area seen."),
    time="O(n)", space="O(n)", legend={"now": "the bar here", "a": "still open", "good": "its rectangle is computed", "bad": "too low", "c": "decides the height"},
    why=intro("Every rectangle has a lowest bar.",
              ("Which rectangle is the largest? You could try very many. But each good one touches the top of some bar, otherwise it could still grow upwards.", skyline({}, (0, 5, 1))),
              ("So there are only 6 candidates, one for each bar. Take the 5 at place 2: how wide can a rectangle of height 5 be? To the right, 6 is high enough, but 2 is too low.", skyline({2: "c", 4: "bad"}, (2, 3, 5))),
              ("To the left, 1 is too low. So it reaches from place 2 to 3: 5 · 2 = 10. All it takes is the next lower bar on each side.", skyline({2: "c", 1: "bad", 4: "bad"}, (2, 3, 5), size=10),
               ask("Now the 2 at place 4. Lower are only the 1 at place 1 and nothing on the right. How large is its rectangle?", 8, (4, "It also reaches to the left, over 5 and 6."), (10, "From place 2 to 5 there are 4 bars: 2 · 4."))),
              ("Keep the bars in a pile, rising. When a lower bar comes, it ends the rectangles of all higher ones on top. And right below each one lies its lower neighbour on the left.", skyline({1: "a", 2: "a", 3: "a", 4: "now"}, (2, 3, 5))),
              label="The key insight"),
    notes={"cpp": "heights is passed by value, because a 0 is appended. The area needs long long.", "java": "copyOf makes room for one more bar, which is 0 by itself. The area needs long.", "python": "The 0 at the end is lower than everything, so it empties the stack."},
    blocks={
        "start": text("An extra bar at the end", "Its height 0 ends every rectangle, so nothing is left on the stack.", None, "Without it, bars that are never followed by a lower one would be forgotten."),
        "close": text("A rectangle ends", "The bar on top cannot go on. Its rectangle reaches from right behind the bar below it on the stack to right before this one.",
                      "With >=, equal bars are closed too early once. But the last one of them gets the full width."),
        "push": text("This bar begins to wait", "Everything on the stack is lower now, so the heights still rise."),
        "done": text("The record", "Every bar has had its turn."),
        "io": text("Read the input", "Reads the heights and prints the largest area."),
    },
    frames={"start": opening("best")(hist_start), "close": hist_close, "push": hist_push, "done": hist_done},
    cases=[
        case("Example", "5 and 6 together make 10.", [2, 1, 5, 6, 2, 3]),
        case("Equal bars", "The last one of them gets the full width.", [3, 3, 3]),
        case("Only rising", "The extra 0 closes everything.", [2, 4]),
        case("A hole", "A bar of height 0 separates the two sides.", [4, 0, 3, 3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Remove K Digits
# ═════════════════════════════════════════════════════════════════════════════

def digits(e, i=None, tones=None, kept=None, num_tones=None, **values):
    v = e.a
    n = len(v.num)
    kept = v.kept if kept is None else kept
    return board(grid("num", list(v.num), "num", cols=range(n), tones={**({k: "out" for k in range(i)} if i is not None else {}), **({i: "now"} if i is not None and i < n else {}), **(num_tones or {})}),
                 *pile(kept, n, "kept: the digits that stay (top on the right)", tones), **{"still to remove": v.k, **values})


def digit_start(e):
    begin(i=0, removed=[])
    v = e.a
    return f"{plural(v.k, 'digit')} of {v.num} must go. The digits on the left count most. So whenever a digit is larger than the next one, removing it makes the number smaller.", digits(e)


def digit_drop(e):
    v, b = e.a, e.b
    gone = b.kept[-1]
    memory["removed"].append(gone)
    return (f"{gone} stands before {v.digit}, and {v.digit} is smaller. Without the {gone}, a {v.digit} moves to its place, and the number gets smaller. Remove {gone}. {plural(v.k, 'digit')} still to remove.", digits(e, memory["i"]),
            ask(f"Kept so far: {''.join(b.kept)}. Now comes {v.digit}. What is best?", f"remove the {gone}", (f"remove the {v.digit}", f"Then the larger {gone} would stay at the more important place."), ("remove nothing", f"{gone} before {v.digit} makes the number larger than necessary.")))


def digit_push(e):
    v = e.a
    i = memory["i"]
    memory["i"] += 1
    below = e.b.kept
    if not below:
        said = f"{v.digit} is the first digit now. Keep it."
    elif v.k == 0:
        said = f"Nothing may be removed any more, so {v.digit} simply stays."
    else:
        said = f"{below[-1]} before {v.digit} is in order, because it is not larger. Keep {v.digit}."
    return said, digits(e, i, {len(v.kept) - 1: "now"})


def digit_cut(e):
    v = e.a
    if not v.k:
        return MERGE
    n = len(e.b.kept)
    return (f"All digits are read, but {plural(v.k, 'digit')} must still go. The kept digits never go down, so the last ones are the largest. Cut them off: {''.join(v.kept) or 'nothing'} is left.", digits(e, len(v.num), {k: "bad" for k in range(n - v.k, n)}, e.b.kept),
            ask(f"Kept: {''.join(e.b.kept)}. {plural(v.k, 'digit')} must still go. Which?", "from the end", ("from the beginning", "Then larger digits would move to the front.")))


def digit_zeros(e):
    v = e.b
    text_ = "".join(v.kept)
    zeros = len(text_) - len(text_.lstrip("0"))
    if not text_:
        said = "Nothing is left. The task wants a 0 then."
    elif zeros:
        said = f"{text_} begins with {plural(zeros, 'zero')}. Leading zeros are not written: {e.result}."
    else:
        said = f"No zeros at the front. The smallest number is {e.result}."
    return said, digits(e, len(v.num), {k: "out" if k < zeros and e.result != "0" else "good" for k in range(len(text_))}, answer=e.result)


def num_row(tones, **values):
    return board(grid("n", list("1432219"), "num", cols=range(7), tones=tones), **values)


explain(
    "Remove K Digits", "board", "smallest",
    plain="Cross out exactly k digits of a number, so that the rest, in the same order, is as small as possible.",
    slow="Trying all ways to choose the digits: for 100 digits and k = 50, there are about 10^29 of them.",
    idea="The first digits count most. If a digit is larger than the one after it, crossing it out puts something smaller in its place: always worth it, and the earlier the better. So keep a stack of digits that never goes down. A smaller digit throws out the larger ones before it, as long as k allows.",
    recipe=dict(keep="The digits that stay, never going down, and how many may still be removed.", start="Nothing kept.", step="As long as k > 0 and the last kept digit is larger than the new one: remove it. Then keep the new one.",
                why="Two numbers of the same length are decided by the first place where they differ. A smaller digit further left beats everything behind it.", answer="The kept digits, without the last k if some are still to remove, and without leading zeros."),
    time="O(n)", space="O(n)", legend={"now": "this digit", "bad": "has to go", "good": "the answer", "out": "done", "a": "smaller"},
    why=intro("Where does the number first go down?",
              ("1432219: cross out one digit. Which one? The number should get as small as possible.", num_row({})),
              ("Compare: without the 4 it is 132219. Without the 9 it is 143221. The first is smaller, because its second digit is 3 instead of 4. What happens on the left decides.", num_row({1: "bad"}, without_4="132219", without_9="143221")),
              ("Why the 4? It is the first digit with something smaller right behind it. Crossing out the 1 before it would make things worse: then 4 would be in front.", num_row({1: "bad", 2: "a"}),
               ask("1 2 5 3 9: cross out one digit. Which one?", 5, (9, "It is the largest, but it stands at the end, where it matters least."), (1, "Then the number would begin with 2."))),
              ("After that, the same again: 1 3 2 2 1 9. The 3 is larger than the 2 behind it, so it goes. Then a 2, because of the 1. That makes 1219.", num_row({1: "bad", 2: "bad", 3: "bad"}, answer=1219)),
              label="The key insight"),
    notes={"cpp": "A string can be used as a stack: push_back, pop_back, back.", "java": "A StringBuilder can be used as a stack. setLength cuts digits off at the end.", "python": "lstrip(\"0\") removes the zeros at the front, and or \"0\" helps if nothing is left."},
    blocks={
        "start": text("Nothing kept yet", "The loop goes through the digits from the left, where they count most."),
        "drop": text("Remove the larger one before", "The new digit is smaller than the last kept one. So the last one goes, as long as k allows."),
        "push": text("Keep this digit", "Everything larger before it is gone, or nothing may be removed any more."),
        "cut": text("Still something to remove?", "Then the kept digits never go down, and the last ones are the best to lose.", None, "For a number like 12345, nothing would be removed at all."),
        "zeros": text("Leading zeros", "They are not written. If nothing is left, the answer is 0."),
        "io": text("Read the input", "Reads the number as text, because it can have 100,000 digits."),
    },
    frames={"start": opening("kept")(digit_start), "drop": digit_drop, "push": digit_push, "cut": digit_cut, "zeros": digit_zeros},
    cases=[
        case("Example", "Three digits are thrown out by smaller ones.", "1432219", 3),
        case("Leading zeros", "The 1 goes, and zeros come to the front.", "10200", 1),
        case("Never going down", "The digits at the end have to go.", "12345", 2),
        case("Everything goes", "Nothing is left.", "10", 2),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Asteroid Collision
# ═════════════════════════════════════════════════════════════════════════════

def rock(x):
    return f"{x}→" if x > 0 else f"←{-x}"


def space(e, i=None, tones=None, sky_tones=None, stack=None, **values):
    v = e.a
    a = v.asteroids
    return board(grid("sky", [rock(x) for x in a], "asteroids: size and direction", cols=range(len(a)), tones={**({k: "out" for k in range(i)} if i is not None else {}), **({i: "now"} if i is not None and i < len(a) else {}), **(sky_tones or {})}),
                 *pile([rock(x) for x in (v.stack if stack is None else stack)], max(4, len(a)), "the ones that are left so far (top on the right)", tones), **values)


def rock_start(e):
    begin(i=0)
    return "Add the asteroids one by one from the left. Those that fly to the right → can only be hit by a later one that flies to the left ←.", space(e)


def rock_crash(e):
    v = e.a
    i, x, top = memory["i"], v.x, v.top
    n = len(e.b.stack)
    if top < -x:
        end, tones, sky = f"{-x} is larger. The {top} explodes, and ← {-x} flies on.", {n - 1: "bad"}, {}
    elif top == -x:
        end, tones, sky = "Equal sizes: both explode.", {n - 1: "bad"}, {i: "bad"}
    else:
        end, tones, sky = f"{top} is larger. The ← {-x} explodes, and nothing else changes.", {n - 1: "good"}, {i: "bad"}
    result = "only the ← survives" if top < -x else "both explode" if top == -x else "only the → survives"
    return (f"← {-x} flies towards the top, {top} →. They meet. {end}", space(e, i, tones, sky, e.b.stack),
            ask(f"{top} → and ← {-x} meet. What is left?", result, *[(o, why) for o, why in (("only the ← survives", f"{-x} is not larger than {top}."), ("only the → survives", f"{top} is not larger than {-x}."), ("both explode", "That happens only for equal sizes.")) if o != result][:2]))


def rock_push(e):
    v = e.a
    i, x = memory["i"], v.x
    memory["i"] += 1
    below = e.b.stack
    if not v.alive:
        return MERGE
    if x > 0:
        said = f"{x} → flies to the right. Everything before it is further left, so it hits nobody now. It waits for what comes."
    elif not below:
        said = f"← {-x} flies to the left, and nobody is in its way any more. It stays."
    else:
        said = f"← {-x} flies to the left, and so does the one before it. They never meet. It stays."
    return said, space(e, i, {len(v.stack) - 1: "now"}), ask(f"The top is {rock(below[-1])}. Now comes {rock(x)}. Do they meet?", "no", ("yes", "They fly apart, or in the same direction. Only → before ← meets.")) if below else None


def sky(cells, tones=None, **values):
    return board(grid("s", list(cells) + [None] * (4 - len(cells)), "asteroids", cols=range(4), tones=tones), **values)


explain(
    "Asteroid Collision", "board", "collide",
    plain="Asteroids fly along a line at the same speed, some to the right, some to the left. When two meet, the smaller one explodes. Which ones are left?",
    slow="Playing it through in time, second by second, and searching for all pairs that meet: up to 5 billion steps for 100,000 asteroids.",
    idea="Only one pattern leads to a crash: → before ←. So add the asteroids from left to right. A new ← meets the LAST → first, then the one before it, and so on, until it explodes or nobody is left in its way. The last one first: a stack.",
    recipe=dict(keep="The asteroids that are left so far.", start="An empty stack.", step="A new ← fights the top as long as the top flies →. If it survives, or if the new one flies →, it goes on top.",
                why="All other crashes to the left have been settled. So the stack is always peaceful: first only ←, then only →.", answer="What is on the stack at the end."),
    time="O(n)", space="O(n)", legend={"now": "this asteroid", "bad": "explodes", "good": "survives", "out": "done", "a": "never meet"},
    why=intro("Who can meet at all?",
              ("← 3 and 5 →: they fly apart. 5 → and 8 →: same direction, same speed. No crash in either case.", sky(["←3", "5→", "8→"], {0: "a", 1: "a", 2: "a"})),
              ("Only → followed by ← meets: 5 → and ← 4. The 4 is smaller and explodes.", sky(["5→", "←4"], {0: "good", 1: "bad"}), ask("7 → stands before ← 7. What happens?", "both explode", ("7 → survives", "For equal sizes, both explode."), ("they never meet", "→ before ← always meets."))),
              ("What if several are in the way? 9 →, 2 →, 3 →, and then ← 6. It meets the nearest one first: the 3, then the 2. Then the 9, and there it explodes.", sky(["9→", "2→", "3→", "←6"], {0: "good", 1: "bad", 2: "bad", 3: "bad"})),
              ("The nearest one is always the last one added. So a stack is the right tool: the new ← only talks to the top.", sky(["9→", "2→", "3→", "←6"], {2: "bad", 3: "now"})),
              label="The key insight"),
    notes={"cpp": "alive becomes false when the new asteroid explodes. That also ends the loop.", "java": "An ArrayList is used as a stack here, because the answer is needed from the bottom to the top.", "python": "alive becomes False when the new asteroid explodes. That also ends the loop."},
    blocks={
        "start": text("An empty sky", "The loop adds one asteroid after the other. A fight is only possible if the new one flies left and the top flies right."),
        "crash": text("Two of them meet", "The smaller one explodes, or both if they are equal. If the new one survives, it goes on to the next.", None, "Without testing for equal sizes, one of two equal asteroids would survive."),
        "push": text("It stays", "Whoever is still alive goes on top."),
        "done": text("After all crashes", "First only asteroids that fly left, then only those that fly right. They never meet."),
        "io": text("Read the input", "Reads the asteroids, and prints what is left, or EMPTY."),
    },
    frames={"start": opening("stack")(rock_start), "crash": rock_crash, "push": rock_push,
            "done": lambda e: (f"All asteroids are added. What is left: {', '.join(rock(x) for x in e.result)}." if e.result else "All asteroids are added. Nothing is left: EMPTY.", space(e, len(e.b.asteroids), {k: "good" for k in range(len(e.b.stack))}))},
    cases=[
        case("Example", "One asteroid clears two others away, and then explodes.", [10, 2, 4, -5]),
        case("Equal sizes", "Nothing is left.", [8, -8]),
        case("They never meet", "First left, then right.", [-2, -1, 1, 2]),
        case("Everything is swept away", "The last one is the largest.", [3, 5, -6]),
    ])
