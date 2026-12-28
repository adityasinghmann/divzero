"""Graphs of things that wait for each other, and searches that go round by round: words, courses, letters, groups."""
from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import forget, memory, names, remember, ring

# ═════════════════════════════════════════════════════════════════════════════
# Word Ladder
# ═════════════════════════════════════════════════════════════════════════════

PLACES = {
    "hit": (.02, .5), "hot": (.22, .5), "dot": (.45, .08), "lot": (.45, .92), "dog": (.72, .08), "log": (.72, .92), "cog": (.98, .5),
    "a": (.1, .5), "b": (.5, .1), "c": (.9, .5),
}


def close(a, b):
    return sum(x != y for x, y in zip(a, b)) == 1


def ladder(v, now=None, path=(), waiting=None, height=160, **extra):
    count = memory["count"]
    points = memory["points"]
    links = [(i, j) for i, a in enumerate(points) for j, b in enumerate(points) if i < j and close(a, b)]
    line = [w for w, _ in v.waiting] if waiting is None else waiting
    tones = {i: "now" if w == now else "good" if w in path else "a" if w in line else "c" if w in count else None for i, w in enumerate(points)}
    steps = [{a, b} for a, b in zip(path, path[1:])]
    marks = {k: "good" if {points[i], points[j]} in steps else None for k, (i, j) in enumerate(links)}
    return board(line_up("queue", "waiting, first come first served", line, 5),
                 graph=graph([(*PLACES[w], w) for w in points], [(i, j, None) for i, j in links], tones, marks,
                             {i: f"word {count[w]}" for i, w in enumerate(points) if w in count}, height=height), **extra)


def ladder_start(e):
    v = e.a
    memory.update(count={v.begin: 1}, came={v.begin: None}, points=[v.begin] + sorted(v.unused))
    return [(f"Every word is a point. Two words are linked when they differ in exactly one letter. We want the shortest way from {v.begin} to {v.end}.",
             ladder(v, waiting=[])),
            (f"{v.begin} is word 1 of the sequence. Put it into the queue.", ladder(v, v.begin))]


def ladder_change(e):
    if not e.alone:
        return MERGE
    v, count = e.a, memory["count"]
    new = [w for w, _ in v.waiting][len(memory["before"]):]
    for w in new:
        count[w] = v.count + 1
        memory["came"][w] = v.word
    others = [w for w in memory["points"] if close(w, v.word) and w not in new]
    if not new:
        return f"Take {v.word}. The words one letter away ({names(others)}) have a number already, reached at least as fast. Nothing new.", ladder(v, v.word)
    known = f" {names(others)} {'has a number' if len(others) == 1 else 'have numbers'} already." if others else ""
    return (f"Take {v.word}, word {v.count}. One letter away and still unused: {names(new)}. {'That is' if len(new) == 1 else 'Those are'} word {v.count + 1}, so into the queue.{known}",
            ladder(v, v.word),
            ask(f"{v.word} is word {v.count}. Which number do its unused neighbours get?", v.count + 1,
                (v.count, "That is the number of the word itself. They come one step later."),
                (v.count + 2, "They are one letter away, so exactly one step later.")))


def ladder_goal(e):
    if not e.returned:
        return MERGE
    v, path = e.a, []
    word = v.end
    while word:
        path.insert(0, word)
        word = memory["came"][word]
    return (f"The next word in the queue is {v.end}: the goal, with number {e.result}. Words leave the queue in order of distance, so no shorter way exists. In green: {' → '.join(path)}.",
            ladder(v, None, path, answer=e.result))


def words_map(tones, hidden=(), subs=None, **extra):
    points = [(.02, .5, "hot"), (.35, .1, "dot"), (.35, .9, "lot"), (.68, .1, "dog"), (.68, .9, "log"), (.98, .5, "cog")]
    links = [(0, 1, None), (0, 2, None), (1, 2, None), (1, 3, None), (2, 4, None), (3, 4, None), (3, 5, None), (4, 5, None)]
    return board(graph=graph(points, links, {**tones, **{i: "hide" for i in hidden}},
                             {k: "hide" for k, (i, j, _) in enumerate(links) if i in hidden or j in hidden}, subs, height=150), **extra)


explain(
    "Word Ladder", "board", "ladder_length",
    plain="Turn one word into another. Each move changes one letter, and every word on the way must be in the dictionary. How many words does the shortest way have?",
    slow="Trying every sequence of changes explodes. Comparing every word with every other one to find the links takes 12.5 million comparisons for 5000 words.",
    idea="Words are points, and a change of one letter is a link. Walk outward from the first word in rounds: all words 1 change away, then 2 changes, and so on. The round "
         "that reaches the last word is the shortest way. The links are found by trying all 26 letters in each place.",
    recipe=dict(graph="Each word is a point. Words that differ in one letter are linked.",
                memory="The words not used yet, and a queue of words with their number in the sequence.",
                step="Take a word. Change each letter to a–z. Each result that is still unused gets the next number and joins the queue.",
                why="The queue hands out words in order of distance. So the first time the goal comes out is the shortest way.",
                answer="The number of the last word when it leaves the queue, or 0 if the queue runs dry."),
    time="O(words · length² · 26)", space="O(words · length)",
    legend={"now": "current word", "a": "waiting", "c": "finished", "good": "the shortest way"},
    why=intro("Where the graph hides in a word game.",
              ("Which words can follow hot? Only those that differ in one letter. In this dictionary: dot and lot. Draw a link to each.",
               words_map({0: "now", 1: "a", 2: "a"}, hidden=(3, 4, 5))),
              ("Do that for every word. The puzzle has become a map, and the question is: what is the shortest way from hot to cog?",
               words_map({0: "now", 5: "good"})),
              ("All steps cost the same, so go outward in rounds. Round 1 reaches dot and lot, round 2 dog and log, round 3 cog.",
               words_map({0: "now", 1: "a", 2: "a", 3: "c", 4: "c", 5: "good"}, subs={0: "start", 1: "round 1", 2: "round 1", 3: "round 2", 4: "round 2", 5: "round 3"}),
               ask("hot to cog takes 3 changes. How many words does the sequence have, both ends included?", 4,
                   (3, "That is the number of changes. There is one word more than changes."), (5, "Count: hot, one of dot and lot, one of dog and log, cog."))),
              ("One trick is left: finding the links fast. Do not compare hot with 5000 words. Try a to z in each of its 3 places, ?ot h?t ho?, and ask a hash set. That is only 78 tries.",
               words_map({0: "now", 1: "a", 2: "a"}, tries="3 · 26 = 78")),
              label="The key insight"),
    notes={"cpp": "unused.erase(other) returns 1 if the word was there. It checks and removes in one go.",
           "java": "unused.remove(other) returns true if the word was there. It checks and removes in one go.",
           "python": "The helper changes() keeps the search itself short. ascii_lowercase is the string a to z."},
    blocks={
        "start": text("The first word waits", "The first word has number 1. It is removed from the dictionary, so nobody comes back to it."),
        "take": text("Take the next word", "The word that has waited longest. It is never further away than those behind it."),
        "goal": text("Is it the goal?", "If so, its number is the answer.",
                     "All words with smaller numbers have left the queue before, and the goal was not among them."),
        "change": text("Try every change", "Replaces each letter by a to z. A result that is still unused joins the queue and is crossed out.",
                       "The first visit to a word is the fastest one, so nobody needs a second.",
                       "Without crossing words out, hot and dot would send each other into the queue forever."),
        "none": text("No way", "The queue ran dry before the goal came out."),
        "io": text("Read the input", "Reads both words and the dictionary, and prints the length."),
    },
    frames={
        "start": forget(ladder_start),
        "take": remember("waiting", "word"),
        "goal": ladder_goal,
        "change": ladder_change,
        "none": lambda e: (f"The queue is empty and {e.b.end} never came out: no way leads there. The answer is 0.", ladder(e.b, answer=0)),
    },
    cases=[
        case("Example", "Two ways are equally short. The search finds one of them.", "hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]),
        case("Goal missing", "The last word is not in the dictionary, so nothing can end there.", "hit", "cog", ["hot", "dot", "dog", "lot", "log"]),
        case("One letter", "Every word is linked with every other one.", "a", "c", ["a", "b", "c"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Course Schedule and Course Schedule II
# ═════════════════════════════════════════════════════════════════════════════

PLANS = {
    (5, 5): [(.02, .5), (.3, .08), (.3, .92), (.6, .5), (.95, .5)],          # 0 opens 1 and 2, both open 3, 3 opens 4
    (4, 4): [(.04, .5), (.38, .5), (.78, .06), (.78, .94)],                  # 0, then the circle 1 2 3
    (2, 2): [(.2, .5), (.8, .5)],
    (5, 4): [(.45, .92), (.04, .08), (.45, .08), (.04, .92), (.95, .5)],     # 1 opens 2, 3 opens 0, both open 4
    (4, 3): [(.05, .5), (.35, .5), (.65, .5), (.95, .5)],
}


def plan(v, now=None, opened=(), drawn=None, waiting=None, stuck=(), order=None, title="ready to take", **extra):
    """drawn: how many arrows are shown (all of them unless said). stuck: courses that never became ready."""
    ready = (list(getattr(v, "ready", [])) if waiting is None else waiting)
    taken = memory["taken"]
    tones = {c: "now" if c == now else "bad" if c in stuck else "good" if c in taken else "a" if c in ready else None for c in range(v.n)}
    marks = {i: "hide" if drawn is not None and i >= drawn else "now" if before == now and now is not None else "out" if before in taken
             else "bad" if before in stuck and course in stuck else None for i, (course, before) in enumerate(v.rules)}
    subs = {c: "done" if c in taken else f"needs {v.missing[c]}" if v.missing[c] else "ready" for c in range(v.n)}
    rows = [line_up("ready", title, sorted(ready) if order is not None else ready, 5, {k: "a" for k in range(min(5, len(ready)))})]
    if order is not None:
        rows.append(line_up("order", "the order", order, v.n, {k: "good" for k in range(len(order))}))
    return board(*rows, graph=graph([(x, y, c) for c, (x, y) in enumerate(PLANS[v.n, len(v.rules)])], [(before, course, None) for course, before in v.rules],
                                    tones, marks, subs, height=150, directed="all"), **extra)


def plan_graph(step_by_step):
    """The arrows, one after the other or all at once."""
    def frame(e):
        v = e.a
        if not hasattr(e.b, "missing"):
            memory.clear()
            memory["taken"] = []
        if not e.alone and step_by_step and hasattr(v, "before"):
            done = memory["arrows"] = memory.get("arrows", 0) + 1
            course, before = v.rules[done - 1]
            return (f"Rule ({course}, {before}): course {course} needs course {before} first. Draw the arrow {before} → {course}. Course {course} now needs {plural(v.missing[course], 'other course')}.",
                    plan(v, drawn=done, waiting=[]))
        if not e.alone:
            return MERGE
        if step_by_step:
            return None
        return (f"An arrow points from a course to the ones it opens. The first rule ({v.rules[0][0]}, {v.rules[0][1]}) is the arrow {v.rules[0][1]} → {v.rules[0][0]}. "
                "Below each course: how many others it still needs.", plan(v, waiting=[], order=[]))
    return frame


def plan_ready(numbered):
    def frame(e):
        v = e.a
        kw = dict(order=[]) if numbered else {}
        if not v.ready:
            return "Which courses need nothing? None. Every course waits for another one, so nobody can start.", plan(v, **kw)
        return (f"Which courses need nothing? {names(v.ready)}. {'It' if len(v.ready) == 1 else 'They'} can be taken at once.", plan(v, **kw),
                ask("Which courses can be taken right at the start?", names(v.ready),
                    (names([c for c in range(v.n) if v.missing[c]][:len(v.ready)]), "That one has an arrow coming in. It needs another course first.")))
    return frame


def plan_open(numbered):
    def frame(e):
        if not e.alone:
            return MERGE
        v, c = e.a, e.a.course
        memory["taken"].append(c)
        before = list(memory["before"])
        new = [x for x in v.ready if x not in before]
        less = [x for x in v.opens[c] if x not in new]
        kw = dict(order=v.order) if numbered else dict(done=v.done)
        said = f"Take course {c}" + (f", the smallest of {names(sorted(before + [c]))}. " if numbered and before else ". ")
        if not v.opens[c]:
            said += "It opens nothing."
        else:
            said += f"Its {plural(len(v.opens[c]), 'arrow')} are done: " if len(v.opens[c]) > 1 else "Its arrow is done: "
            parts = []
            if new:
                parts.append(f"{names(new)} {'need' if len(new) > 1 else 'needs'} nothing more and {'are' if len(new) > 1 else 'is'} ready")
            if less:
                parts.append(", ".join(f"{x} still needs {v.missing[x]}" for x in less))
            said += "; ".join(parts) + "."
        q = None
        if numbered and before:
            q = ask(f"Ready are {names(sorted(before + [c]))}. Which one comes next?", c, (sorted(before)[-1], "Several could be taken, but the task wants the smallest number first."))
        elif v.opens[c]:
            x = v.opens[c][0]
            q = ask(f"Course {c} is done. How many courses does {x} still need?", v.missing[x], (v.missing[x] + 1, f"The arrow from {c} is done, so one less."))
        return said, plan(v, c, **kw), q
    return frame


def plan_done(e):
    v = e.b
    left = [c for c in range(v.n) if c not in memory["taken"]]
    if not left:
        return f"All {v.n} courses are done. The answer is true.", plan(v, waiting=[], done=v.done, answer="true")
    return (f"Nothing is ready any more, but {names(left)} {'are' if len(left) > 1 else 'is'} not done. They wait for each other in a circle, so nobody can begin. The answer is false.",
            plan(v, waiting=[], stuck=left, done=v.done, answer="false"))


def plan2_done(e):
    v = e.b
    left = [c for c in range(v.n) if c not in memory["taken"]]
    if not left:
        return f"All courses are in the order: {' '.join(map(str, v.order))}. Every arrow points from an earlier course to a later one.", plan(v, waiting=[], order=v.order, answer=" ".join(map(str, v.order)))
    return (f"Nothing is ready, but {names(left)} {'are' if len(left) > 1 else 'is'} missing from the order. They wait for each other in a circle, so the answer is EMPTY.",
            plan(v, waiting=[], stuck=left, order=v.order, answer="EMPTY"))


THREE = [(.1, .5, "math"), (.5, .5, "physics"), (.9, .5, "rockets")]
PLAN_LEGEND = {"now": "being taken", "a": "ready", "good": "done", "bad": "stuck in a circle", "out": "used arrow"}

explain(
    "Course Schedule", "board", "can_finish",
    plain="Some courses can only be taken after others. Is there any order in which you can finish them all?",
    slow="Trying all orders is hopeless: 20 courses already have 2,432,902,008,176,640,000 of them.",
    idea="Do what a real student does. Take any course that needs nothing. That may free others, so take those next. If you run out of courses, everything works. If some are left "
         "but none is free, they wait for each other in a circle.",
    recipe=dict(graph="Each course is a point. An arrow a → b says: a must come before b.",
                memory="For each course, how many needed courses are still missing. And a queue of courses that need none.",
                step="Take a ready course. For every course it opens, lower the number by 1. At 0 that course is ready too.",
                why="A course is taken only when all it needs is done. And if any course can still be taken, the queue has one.",
                answer="Were all n courses taken?"),
    time="O(courses + rules)", space="O(courses + rules)", legend=PLAN_LEGEND,
    why=intro("Why counting is enough to find a circle.",
              ("To launch rockets you need physics, and for physics you need math. An arrow says what has to come first.",
               board(graph=graph(THREE, [(0, 1, None), (1, 2, None), (2, 0, None)], edge_tones={2: "hide"}, height=100, directed="all"))),
              ("Math needs nothing, so take it. Then physics needs nothing any more, and after that rockets. Everything can be finished.",
               board(graph=graph(THREE, [(0, 1, None), (1, 2, None), (2, 0, None)], {0: "good", 1: "now"}, {2: "hide", 0: "good"}, {0: "1st", 1: "2nd", 2: "3rd"}, height=100, directed="all"))),
              ("Now suppose math needed rockets. Then each of the three waits for another one. Nobody can be first.",
               board(graph=graph(THREE, [(0, 1, None), (1, 2, None), (2, 0, None)], {0: "bad", 1: "bad", 2: "bad"}, {0: "bad", 1: "bad", 2: "bad"}, height=100, directed="all")),
               ask("Which of these three could be taken first now?", "none", ("math", "Math now needs rockets first."), ("rockets", "Rockets still needs physics."))),
              ("So there is no need to look for circles at all. Keep taking courses that need nothing. What is left at the end is a circle, or hangs behind one.",
               board(graph=graph(THREE, [(0, 1, None), (1, 2, None), (2, 0, None)], {0: "bad", 1: "bad", 2: "bad"}, {0: "bad", 1: "bad", 2: "bad"}, {0: "needs 1", 1: "needs 1", 2: "needs 1"}, height=100, directed="all"), taken=0, left=3)),
              label="The key insight"),
    notes={"cpp": "auto [course, before] unpacks a pair. Mind the order: the input gives the later course first.",
           "java": "ArrayDeque is the usual queue in Java. A list of lists holds the arrows.",
           "python": "deque removes from the front in one step. list.pop(0) would move all others every time."},
    blocks={
        "graph": text("Draw the arrows", "opens[a] lists the courses that a opens. missing[b] counts the arrows that come into b.",
                      None, "The input says (course, needed course). Turning the arrows around by mistake is the classic error here."),
        "ready": text("Who can start?", "Courses with no arrow coming in go into the queue."),
        "take": text("Take a ready course", "Counts it as done. If the queue is empty, stop."),
        "open": text("What does it open?", "Every course behind it needs one less. When a number drops to 0, that course is ready.",
                     "Every arrow is used exactly once. That is why even 10,000 rules are no problem."),
        "done": text("Were all taken?", "True if every course was taken. Otherwise the rest is stuck in a circle or behind one."),
        "io": text("Read the input", "Reads the courses and rules, and prints true or false."),
    },
    frames={"graph": plan_graph(True),
            "ready": lambda e: plan_ready(False)(e) if hasattr(e.a, "done") else MERGE,
            "take": remember("ready", "course"), "open": plan_open(False), "done": plan_done},
    cases=[
        case("Example", "Course 3 needs two others, so it has to wait for both.", 5, [(1, 0), (2, 0), (3, 1), (3, 2), (4, 3)]),
        case("A circle", "1, 2 and 3 wait for each other. Course 0 alone is not enough.", 4, [(1, 0), (2, 1), (3, 2), (1, 3)]),
        case("Stuck at once", "Two courses that need each other.", 2, [(1, 0), (0, 1)]),
    ])


explain(
    "Course Schedule II", "board", "find_order",
    plain="Some courses can only be taken after others. Print an order that works. If there are several, print the one with the smallest numbers first.",
    slow="Trying all orders is hopeless. Looking through all courses for the smallest free one, again and again, takes 25 million looks for 5000 courses.",
    idea="Take courses that need nothing, as in Course Schedule. When several are ready, take the smallest number. A heap hands out the smallest one without searching.",
    recipe=dict(graph="Each course is a point. An arrow a → b says: a must come before b.",
                memory="How many needed courses are missing for each one. And a heap of the ready ones, smallest on top.",
                step="Take the smallest ready course and write it down. Every course it opens needs one less. At 0 it joins the heap.",
                why="The smallest course that is allowed now gives the smallest order. Taking it never blocks another one.",
                answer="The courses in the order they were taken, if all of them were. Otherwise EMPTY."),
    time="O((courses + rules) · log courses)", space="O(courses + rules)", legend=PLAN_LEGEND,
    why=intro("Why sorting by number is not enough, and a plain queue is not either.",
              ("Three courses, one rule: 2 must come before 0. Sorted by number would be 0 1 2, but 0 is not allowed before 2.",
               board(line_up("order", "the order", [0, 1, 2], 3, {0: "bad"}), graph=graph([(.15, .5, 2), (.5, .5, 0), (.85, .5, 1)], [(0, 1, None)], {1: "bad"}, height=70, directed="all"))),
              ("Ready at the start are 1 and 2. Both would work. The task wants the smaller number first, so 1.",
               board(line_up("order", "the order", [1], 3, {0: "good"}), graph=graph([(.15, .5, 2), (.5, .5, 0), (.85, .5, 1)], [(0, 1, None)], {0: "a", 2: "now"}, height=70, directed="all")),
               ask("1 and 2 are ready, 0 waits for 2. Which one comes first?", 1, (0, "0 has to wait for 2."), (2, "Allowed, but 1 is smaller."))),
              ("Then 2, and only then 0. The order is 1 2 0. At every moment: of all that is ready, the smallest. That is exactly what a heap gives you.",
               board(line_up("order", "the order", [1, 2, 0], 3, {0: "good", 1: "good", 2: "good"}), graph=graph([(.15, .5, 2), (.5, .5, 0), (.85, .5, 1)], [(0, 1, None)], {0: "good", 1: "good", 2: "good"}, height=70, directed="all"))),
              label="The key insight"),
    notes={"cpp": "priority_queue gives the LARGEST by default. greater<int> turns it around.",
           "java": "PriorityQueue gives the smallest first. That is what we need here.",
           "python": "heapq works on a plain list. The list built here is in rising order, so it is a valid heap already."},
    blocks={
        "graph": text("Draw the arrows", "opens[a] lists the courses that a opens. missing[b] counts the arrows that come into b."),
        "ready": text("Who can start?", "Courses with no arrow coming in go into the heap."),
        "take": text("Take the smallest ready course", "The heap hands it out. It is the next one in the order.",
                     None, "With a plain queue the order would still be valid, but not always the smallest one."),
        "open": text("What does it open?", "Every course behind it needs one less. At 0 it joins the heap."),
        "done": text("Is the order complete?", "If some courses are missing, they are stuck in a circle and there is no order at all."),
        "io": text("Read the input", "Reads the courses and rules, and prints the order or EMPTY."),
    },
    frames={"graph": plan_graph(False), "ready": lambda e: plan_ready(True)(e) if hasattr(e.a, "order") else MERGE,
            "take": remember("ready", "course"), "open": plan_open(True), "done": plan2_done},
    cases=[
        case("Small ones wait", "Course 0 has the smallest number, but it needs 3.", 5, [(0, 3), (2, 1), (4, 0), (4, 2)]),
        case("Backwards", "The only possible order is the numbers in reverse.", 4, [(0, 1), (1, 2), (2, 3)]),
        case("A circle", "Two courses that need each other.", 2, [(1, 0), (0, 1)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Alien Dictionary
# ═════════════════════════════════════════════════════════════════════════════

ALPHABETS = {
    "efrtw": dict(w=(.02, .5), e=(.26, .5), r=(.5, .5), t=(.74, .5), f=(.98, .5)),
    "abz": dict(b=(.15, .5), a=(.5, .5), z=(.85, .5)),
    "xz": dict(z=(.25, .5), x=(.75, .5)),
    "abc": dict(a=(.15, .5), b=(.5, .5), c=(.85, .5)),
}


def differ(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)


def alien(v, pair=None, now=None, stuck=(), order="", bad=None, **extra):
    words, wide = v.words, max(map(len, v.words))
    letters = sorted(set("".join(words)))
    links = []
    for a, b in zip(words, words[1:]):
        i = differ(a, b)
        if i is not None and (a[i], b[i]) not in links:
            links.append((a[i], b[i]))
    tones = {}
    if pair is not None:
        i = differ(words[pair], words[pair + 1])
        tones = {(r, c): "out" for r in range(len(words)) for c in range(wide) if r not in (pair, pair + 1) or (i is not None and c > i)}
        if i is not None:
            tones.update({(r, c): "base" for r in (pair, pair + 1) for c in range(i)})
            tones.update({(pair, i): "a", (pair + 1, i): "b"})
        elif bad:
            tones.update({(pair, c): "bad" for c in range(len(words[pair + 1]), len(words[pair]))})
    ready = list(getattr(v, "ready", []))
    at = ALPHABETS["".join(letters)]
    fresh = pair is not None and i is not None and (words[pair][i], words[pair + 1][i])
    marks = {k: "hide" if y not in v.after[x] else "now" if (x, y) == fresh or x == now else "out" if x in order else "bad" if x in stuck and y in stuck else None for k, (x, y) in enumerate(links)}
    nodes = {k: "now" if x == now else "bad" if x in stuck else "good" if x in order else "a" if x in ready else None for k, x in enumerate(letters)}
    return board(grid("words", [list(w) + [None] * (wide - len(w)) for w in words], "the words, in the alien order", tones=tones),
                 line_up("order", "the alphabet", order, len(letters), {k: "good" for k in range(len(order))}),
                 graph=graph([(*at[x], x) for x in letters], [(letters.index(x), letters.index(y), None) for x, y in links], nodes, marks,
                             {k: f"needs {v.missing[x]}" if v.missing[x] and x not in order else None for k, x in enumerate(letters)}, height=80, directed="all"), **extra)


def alien_compare(e):
    v = e.a
    if not hasattr(v, "pair") or e.alone:
        return MERGE
    k = memory["pairs"] = memory.get("pairs", -1) + 1
    a, b = v.words[k], v.words[k + 1]
    if e.returned:
        return (f"{a} stands before {b}, but {b} is just the beginning of {a}. The shorter one has to come first, in every alphabet. The answer is INVALID.",
                alien(v, k, bad=True, answer="INVALID"))
    i = differ(a, b)
    if i is None:
        return f"{a} and {b}: the shorter word comes first, as it should. No letters differ, so we learn nothing.", alien(v, k)
    same = f"The first {'letter is' if i == 1 else str(i) + ' letters are'} equal. Then" if i else "The first letters differ:"
    rest = " What follows does not count." if max(len(a), len(b)) > i + 1 else ""
    again = b[i] in e.b.after[a[i]]
    return (f"{a} before {b}. {same} {a[i]} against {b[i]}. So {a[i]} comes before {b[i]}{', which we knew already' if again else ''}: arrow {a[i]} → {b[i]}.{rest}", alien(v, k),
            ask(f"{a} stands before {b}. What does that tell you?", f"{a[i]} before {b[i]}", (f"{b[i]} before {a[i]}", f"The word with {a[i]} comes first, so {a[i]} is the earlier letter."),
                *([(f"{a[0]} before {b[-1]}", "Only the first place where the words differ counts.")] if (a[0], b[-1]) not in ((a[i], b[i]), (b[i], a[i])) and a[0] != b[-1] else [])))


def alien_open(e):
    if not e.alone:
        return MERGE
    v, x = e.a, e.a.letter
    before = memory["before"]
    new = [y for y in v.ready if y not in before]
    said = f"Take {x}" + (f", the smallest of {names(sorted(before + [x]))}. " if before else ". ")
    if not v.after[x]:
        said += "No arrow leaves it."
    elif new:
        said += f"{names(new)} {'needs' if len(new) == 1 else 'need'} nothing more now."
    else:
        said += "What comes after it still waits for others."
    return said, alien(v, now=x, order=v.order)


def alien_done(e):
    v = e.b
    if e.result != "INVALID":
        return f"Every letter has its place. The alphabet is {e.result}.", alien(v, order=v.order, answer=e.result)
    left = [x for x in v.after if x not in v.order]
    return f"{names(left)} {'are' if len(left) > 1 else 'is'} left, and each waits for the other: {' before '.join([*left[::-1], left[-1]])}. No alphabet can do that, so the answer is INVALID.", alien(v, stuck=left, order=v.order, answer="INVALID")


def two_words(a, b, i, edges, tones=None, **extra):
    marks = {**{(r, c): "base" for r in (0, 1) for c in range(i)}, **{(r, c): "out" for r in (0, 1) for c in range(i + 1, 3)}, (0, i): "a", (1, i): "b"}
    return board(grid("w", [list(a), list(b)], tones=marks),
                 graph=graph([(.05, .5, "b"), (.35, .5, "c"), (.65, .5, "r"), (.95, .5, "t")], [(2, 3, None), (0, 1, None)], tones, edges, height=60, directed="all"), **extra)


explain(
    "Alien Dictionary", "board", "alphabet",
    plain="You get words from an alien dictionary, in the right order. The aliens use our letters, but in another order. Work out their alphabet.",
    slow="Trying every order of the letters means 26! possibilities, a number with 27 digits.",
    idea="Two words that stand next to each other tell you one thing: at the first place where they differ, the letter of the upper word comes first. Each such fact is an arrow between two letters. "
         "Then line up the letters so that all arrows point forward, exactly as with courses.",
    recipe=dict(graph="Each letter is a point. An arrow x → y says: x comes before y in the alphabet.",
                memory="How many letters still have to come before each one, and a heap of the letters that need none.",
                step="First collect the arrows from neighbouring words. Then keep taking the smallest letter that needs nothing.",
                why="Neighbouring words are enough. What two distant words tell follows from the words between them.",
                answer="The letters in the order they were taken. If some are left over, INVALID."),
    time="O(all letters in the words)", space="O(different letters)",
    legend={"now": "being taken, or a new arrow", "a": "comes first, or ready", "b": "comes later", "good": "placed", "bad": "impossible", "base": "equal", "out": "says nothing, or used already"},
    why=intro("What a pair of words really tells you.",
              ("In an English dictionary, car stands before cat. The first two letters are equal, so the third decides: r comes before t. Draw it as an arrow.",
               two_words("car", "cat", 2, {1: "hide"})),
              ("Letters after that place say nothing. From bus before cab we learn that b comes before c. We learn nothing about u and a, or s and b.",
               two_words("bus", "cab", 0, {}),
               ask("dog stands before dig. What do you learn?", "o before i", ("i before o", "The word with o stands first."), ("d before g", "Only the first place where they differ counts."))),
              ("Once all arrows are drawn, the rest is Course Schedule II with letters instead of courses: keep taking the smallest letter that nothing has to come before.",
               two_words("bus", "cab", 0, {}, {0: "good", 1: "good", 2: "good", 3: "now"}, alphabet="b c r t")),
              label="The key insight"),
    notes={"cpp": "set.insert returns a pair. Its second part says whether the arrow is new, so no arrow counts twice.",
           "java": "Set.add returns false if the arrow was known already, so no arrow counts twice.",
           "python": "first_difference() returns the first pair of different letters, or None."},
    blocks={
        "letters": text("Collect the letters", "Every letter that occurs needs a place, even if no arrow touches it.",
                        None, "Forgetting letters without arrows is a common mistake. They would be missing from the answer."),
        "compare": text("Compare neighbouring words", "The first different letters give one arrow. If a word stands before its own beginning, the list is wrong.",
                        "Only the first difference decides the order of two words.",
                        "Without the check for a known arrow, one fact would count twice, and the letter would wait forever."),
        "ready": text("Who can be first?", "Letters with no arrow coming in go into the heap."),
        "take": text("Take the smallest one", "Of all letters that may come next, the smallest in our alphabet."),
        "open": text("What does it open?", "Every letter behind it needs one less. At 0 it joins the heap."),
        "done": text("Is every letter placed?", "If some are left, their arrows go round in a circle and no alphabet fits."),
        "io": text("Read the input", "Reads the words and prints the alphabet."),
    },
    frames={
        "letters": forget(lambda e: ("The words, exactly as the aliens sort them. Below: every letter that occurs, still without an order.", alien(e.a)) if hasattr(e.a, "missing") else MERGE),
        "compare": alien_compare,
        "ready": lambda e: MERGE if not hasattr(e.a, "order") else
            (f"All pairs are done. Letters that nothing has to come before: {names(e.a.ready)}.", alien(e.a)) if e.a.ready else
            ("All pairs are done. Is there a letter that nothing has to come before? No. Every letter waits for another one.", alien(e.a)),
        "take": remember("ready", "letter"),
        "open": alien_open,
        "done": alien_done,
    },
    cases=[
        case("Example", "Four pairs of neighbours, four arrows, one alphabet.", ["wrt", "wrf", "er", "ett", "rftt"]),
        case("A free letter", "z is never compared with anything, so it only goes by our own alphabet.", ["zb", "za"]),
        case("A contradiction", "z before x, and x before z.", ["z", "x", "z"]),
        case("Wrong order", "A word stands before its own beginning.", ["abc", "ab"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Is Graph Bipartite
# ═════════════════════════════════════════════════════════════════════════════

SEATS = {
    (4, 4): [(.25, .05), (.75, .05), (.75, .95), (.25, .95)],
    (5, 5): ring(5),
    (5, 3): [(.05, .2), (.3, .8), (.55, .2), (.78, .8), (.98, .2)],
}


def pair_up(v, now=None, bad=None, waiting=None, **extra):
    tones = {i - 1: "bad" if bad and i in bad else "now" if i == now else {0: None, 1: "a", 2: "c"}[v.group[i]] for i in range(1, v.n + 1)}
    marks = {k: "bad" if bad and {a, b} == set(bad) else "now" if now in (a, b) else None for k, (a, b) in enumerate(v.edges)}
    return board(line_up("queue", "waiting", v.waiting if waiting is None else waiting, 5),
                 graph=graph([(x, y, i + 1) for i, (x, y) in enumerate(SEATS[v.n, len(v.edges)])], [(a - 1, b - 1, None) for a, b in v.edges], tones, marks,
                             {i - 1: f"group {'?AB'[v.group[i]]}" for i in range(1, v.n + 1) if v.group[i]}, height=160), **extra)


def pair_begin(e):
    v = e.a
    if e.alone or not v.waiting:
        return MERGE
    if v.start == 1:
        return "Begin with vertex 1. Nothing has a group yet, so either one is fine. Say group A.", pair_up(v, 1)
    return (f"The queue is empty, but vertex {v.start} has no group. It belongs to a separate part, which no edge has reached. Again the choice is free: group A.", pair_up(v, v.start))


def pair_look(e):
    v = e.a
    if e.returned:
        return (f"Vertex {v.u} is in group {'?AB'[v.group[v.u]]}, and so is its neighbour {v.v}. But an edge must join different groups. Every step was forced, so there is no other way. The answer is false.",
                pair_up(v, bad=(v.u, v.v), answer="false"))
    if not e.alone:
        return MERGE
    new = list(v.waiting)[len(memory["before"]):]
    old = [x for x in v.linked[v.u] if x not in new]
    mine, other = "?AB"[v.group[v.u]], "?BA"[v.group[v.u]]
    if not new:
        return f"Take {v.u}, group {mine}. {'Its neighbour ' + names(old) + ' is' if len(old) == 1 else 'Its neighbours ' + names(old) + ' are'} in group {other} already. That fits.", pair_up(v, v.u)
    return (f"Take {v.u}, group {mine}. {names(new)} must be on the other side: group {other}." + (f" {names(old)} is there already." if len(old) == 1 else ""), pair_up(v, v.u),
            ask(f"Vertex {v.u} is in group {mine}. Which group does its neighbour {new[0]} get?", f"group {other}", (f"group {mine}", "An edge must join different groups.")))


def teams(given, extra_link=False):
    points = [(.1, .9, 1), (.37, .1, 2), (.64, .9, 3), (.95, .9, 4)]
    tones = {i: {"A": "a", "B": "c"}[t] for i, t in enumerate(given)}
    return board(graph=graph(points, [(0, 1, None), (1, 2, None), (2, 3, None), (0, 2, None)], {**tones, **({0: "bad", 2: "bad"} if extra_link else {})},
                             {3: "bad" if extra_link else "hide"}, {i: f"team {t}" for i, t in enumerate(given)}, height=110))


explain(
    "Is Graph Bipartite", "board", "two_groups",
    plain="Split the points into two groups so that no two points of the same group are linked. Is that possible?",
    slow="Every point can go left or right. For 100 points that is 2^100 ways to split them, far too many to try.",
    idea="Put one point into group A. Then you have no choice left: all its neighbours must go to B, their neighbours to A, and so on. Follow the edges and fill in what is forced. "
         "If some edge ends up with both ends in one group, it is impossible.",
    recipe=dict(graph="The graph is given: points and edges without a direction.",
                memory="The group of each point (none, A or B), and a queue of points whose neighbours are unchecked.",
                step="Take a point. Neighbours without a group get the other one. A neighbour in the same group ends it: false.",
                why="After the first point, every group is forced. So a conflict cannot be repaired by choosing better.",
                answer="True if no edge ever had both ends in one group."),
    time="O(points + edges)", space="O(points + edges)",
    legend={"now": "current vertex", "a": "group A", "c": "group B", "bad": "conflict"},
    why=intro("Why there is nothing to try out.",
              ("Two teams, and linked people refuse to be on the same one. Put 1 into team A. It does not matter which: the team names could be swapped.",
               teams("A")),
              ("Now 2 must be in B. So 3 must be in A. So 4 must be in B. One free choice, and everything else follows.",
               teams("ABAB"),
               ask("1 is in A, and the chain is 1 – 2 – 3 – 4. Which team gets 4?", "B", ("A", "The teams alternate: A, B, A, B."))),
              ("When can it fail? Link 1 and 3 as well. Both are forced into A, yet now they refuse each other. The circle 1, 2, 3 has an odd number of points, so A and B cannot alternate.",
               teams("ABAB", extra_link=True)),
              label="The key insight"),
    notes={"cpp": "3 - group[u] turns 1 into 2 and 2 into 1. That is the other group.",
           "java": "3 - group[u] turns 1 into 2 and 2 into 1. That is the other group.",
           "python": "3 - group[u] turns 1 into 2 and 2 into 1. That is the other group."},
    blocks={
        "graph": text("Who is linked to whom?", "Each edge is entered at both ends. group 0 means: no group yet."),
        "begin": text("Start in every separate part", "A vertex that no edge has reached so far starts a new part, with a free choice.",
                      None, "Starting only at vertex 1 would miss conflicts in parts that are not connected to it."),
        "take": text("Take the next vertex", "It has a group already. Its neighbours are still unchecked."),
        "look": text("Look at its neighbours", "No group yet: put it into the other one. The same group: impossible, stop.",
                     "Both ends of every edge are looked at, so no conflict can hide."),
        "done": text("No conflict", "Every vertex has a group and every edge was fine."),
        "io": text("Read the input", "Reads the graph and prints true or false."),
    },
    frames={
        "graph": lambda e: ("Split these points into two groups, A and B. No edge may stay inside a group.", pair_up(e.a, waiting=[])) if hasattr(e.a, "waiting") else MERGE,
        "begin": pair_begin,
        "take": remember("waiting", "u"),
        "look": pair_look,
        "done": lambda e: ("Every vertex has a group, and every edge joins A with B. The answer is true.", pair_up(e.b, answer="true")),
    },
    cases=[
        case("Example", "A circle of four. Opposite corners belong together.", 4, [(1, 2), (2, 3), (3, 4), (4, 1)]),
        case("A circle of five", "An odd number cannot alternate.", 5, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)]),
        case("Separate parts", "The second part needs its own start.", 5, [(1, 2), (3, 4), (4, 5)]),
    ])
