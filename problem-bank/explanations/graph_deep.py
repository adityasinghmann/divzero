"""Walks that go as deep as they can before they turn back: bridges, strong components, Euler paths."""
from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import forget, memory, names

# ═════════════════════════════════════════════════════════════════════════════
# Critical Connections
# ═════════════════════════════════════════════════════════════════════════════

SERVERS = {
    (4, 4): [(.05, .1), (.55, .5), (.05, .9), (.95, .5)],
    (6, 7): [(.06, .1), (.06, .9), (.32, .5), (.68, .5), (.94, .1), (.94, .9)],
    (3, 2): [(.1, .5), (.5, .5), (.9, .5)],
    (3, 3): [(.2, .1), (.8, .1), (.5, .95)],
}
NTH = ["", "1st", "2nd", "3rd", "4th", "5th", "6th", "7th"]


def rack(v, now=None, source=None, cable=None, tone="now", looks=(), found=None, **extra):
    n = v.n
    low = getattr(v, "low", None)
    walked = {frozenset((x, v.source[x])) for x in range(1, n + 1) if v.source[x]}
    found = [frozenset(c) for c in (getattr(v, "found", []) if found is None else found)]
    marks = {}
    for k, (a, b) in enumerate(v.cables):
        c = frozenset((a, b))
        marks[k] = tone if cable and c == frozenset(cable) else "bad" if c in found else "good" if c in walked else "c" if v.number[a] and v.number[b] else None
    line = [(x, came) for x, came in v.waiting][::-1][:6]
    cells = {(0, x - 1): "now" for x in (now,) if x}
    if low and now:
        cells = {(0, now - 1): "b", (1, now - 1): "now", **{(1, w - 1): "a" for w in looks}}
    rows = [[v.number[x] or None for x in range(1, n + 1)], [low[x] if low else None for x in range(1, n + 1)]]
    grids = [grid("table", rows, "number = when we came here, low = how far back it can get", cols=range(1, n + 1), heads=["number", "low"], tones=cells),
             grid("stack", [[str(line[k][r]) if k < len(line) and line[k][r] else None for k in range(6)] for r in (0, 1)], "still to try, next one on the left", heads=["go to", "from"])]
    return board(*grids, graph=graph([(x, y, i + 1) for i, (x, y) in enumerate(SERVERS[n, len(v.cables)])], [(a - 1, b - 1, None) for a, b in v.cables],
                                     {i - 1: "now" if i == now else "a" if i in looks else "good" if v.number[i] and not low else None for i in range(1, n + 1)}, marks,
                                     {i - 1: (f"low {low[i]}" if low else f"no. {v.number[i]}") if v.number[i] else None for i in range(1, n + 1)}, height=165), **extra)


def rack_take(e):
    v = e.a
    if e.alone or not v.number[v.v] or v.number[v.v] and len(v.order) > len(e.b.order):
        return MERGE
    return (f"Next on the list: from {v.came} to {v.v}. But {v.v} has a number already, we got there another way. So the cable {v.came} – {v.v} is an extra one (orange). Extra cables will matter later.",
            rack(v, cable=(v.came, v.v), tone="c"))


def rack_enter(e):
    if not e.alone:
        return MERGE
    v = e.a
    new = [w for w in v.linked[v.v] if not v.number[w]]
    said = f"Go to {v.v}. " + (f"We came from {v.came}, so that cable is part of our walk (green). " if v.came else "The walk starts here. ")
    said += f"It is the {NTH[v.number[v.v]]} server we meet: number {v.number[v.v]}. "
    said += f"From here we could go to {names(new)}." if new else "No new server is linked to it, so we take the next one from the list."
    return said, rack(v, v.v)


def rack_back(e):
    v = e.a
    if not hasattr(v, "low") or not hasattr(v, "w"):
        return MERGE
    if not e.alone or e.b.v != v.v:
        return MERGE
    if memory.get("shown") == v.v:
        return MERGE
    memory["shown"] = v.v
    s = v.source[v.v]
    looks = [w for w in v.linked[v.v] if w != s]
    first = "Now go through the servers backwards, last one first. How far back does each one get WITHOUT the cable it was reached by? " if not memory.get("told") else ""
    memory["told"] = True
    if not looks:
        said = f"{first}Server {v.v} has no other cable, so it only gets to itself: low stays {v.low[v.v]}."
    else:
        said = f"{first}Server {v.v} has {'another cable' if len(looks) == 1 else 'other cables'} to {names(looks)}. The smallest of its own number {v.number[v.v]} and their low {names([v.low[w] for w in looks])} is {v.low[v.v]}."
    return (said, rack(v, v.v, looks=looks),
            ask(f"Server {v.v} has number {v.number[v.v]}. Without the cable to {s} it is linked to {', '.join(f'{w} (low {v.low[w]})' for w in looks)}. What is its low?", v.low[v.v],
                (v.number[v.v], "It gets further back over another cable."), (v.number[s], f"That is the number of {s}. Its cable must not be used.")) if looks and not first else None)


def rack_decide(e):
    v = e.a if e.b.v == e.a.v else e.b
    x, s = e.b.v, e.b.source[e.b.v]
    if e.b.low[x] == e.b.number[x]:
        return (f"Low equals its number, {e.b.low[x]}. So neither {x} nor anything found after it gets around the cable {s} – {x}. Cut it, and {x} is cut off. The cable is critical.",
                rack(e.b, x, cable=(s, x), tone="bad", found=e.a.found),
                ask(f"Server {x} has number {e.b.number[x]} and low {e.b.low[x]}. Is the cable {s} – {x} critical?", "yes", ("no", f"Without this cable, {x} gets back to nobody who came before it.")))
    return (f"Low {e.b.low[x]} is smaller than its number {e.b.number[x]}: there is a second way back to the part before it. The cable {s} – {x} can go without harm.",
            rack(e.b, x, cable=(s, x), tone="now"),
            ask(f"Server {x} has number {e.b.number[x]} and low {e.b.low[x]}. Is the cable {s} – {x} critical?", "no", ("yes", f"{x} also gets back over another cable, to number {e.b.low[x]}.")))


def house(tones, marks, subs=None, **extra):
    return board(graph=graph([(.05, .1, 1), (.05, .9, 2), (.4, .5, 3), (.9, .5, 4)], [(0, 1, None), (1, 2, None), (0, 2, None), (2, 3, None)], tones, marks, subs, height=130), **extra)


explain(
    "Critical Connections", "board", "critical",
    plain="Computers are joined by cables. Which cables are so important that the network falls apart if just that one is cut?",
    slow="Cut each cable in turn and check whether everything is still connected: 20,000 cables times a walk through the whole network, 600 million steps.",
    idea="A cable is harmless if it is part of a circle, because then there is another way around. So walk through the network once and number the servers in the order you meet them. "
         "Then compute for each server how far back it gets without the cable you came by. If it cannot get back at all, that cable is critical.",
    recipe=dict(graph="Servers and cables, usable in both directions.",
                memory="number: when we first met the server. low: the smallest number that it, or anything found after it, can reach without the cable we came by.",
                step="Walk deep first and give out numbers. Then, last server first: low = the smallest of its own number and the low of its other neighbours.",
                why="A deep walk leaves no cable between two different branches. So every extra cable leads back to a server on our way.",
                answer="Each cable whose far end has low = number."),
    time="O(servers + cables)", space="O(servers + cables)",
    legend={"now": "current server or cable", "good": "the walk", "c": "extra cable", "a": "its other neighbours", "bad": "critical", "b": "its number"},
    why=intro("What makes a cable critical.",
              ("Cut the cable 1 – 2. Is that bad? No: from 1 you still get to 2 through 3. The three form a circle, and in a circle there is always another way around.",
               house({0: "now", 1: "now"}, {0: "bad", 1: "good", 2: "good"})),
              ("Now cut 3 – 4. Server 4 is gone, there is no other way. That cable is in no circle. So critical means: not part of any circle.",
               house({3: "bad"}, {3: "bad"}),
               ask("Which of these cables is critical: 1 – 3 or 3 – 4?", "3 – 4", ("1 – 3", "1 and 3 are still connected through 2."))),
              ("How to see that in one walk? Number the servers as you meet them: 1, 2, 3, 4. Then ask each one: without the cable I came by, can I or anyone behind me get back to a smaller number?",
               house({0: "good", 1: "good", 2: "good", 3: "good"}, {0: "good", 1: "good", 3: "good", 2: "c"}, {0: "no. 1", 1: "no. 2", 2: "no. 3", 3: "no. 4"})),
              ("Server 3 can: its extra cable (orange) leads to number 1. So 2 – 3 is safe, and 1 – 2 as well. Server 4 cannot. Its cable is the critical one.",
               house({2: "good", 3: "bad"}, {0: "good", 1: "good", 2: "c", 3: "bad"}, {0: "no. 1", 1: "no. 2", 2: "back to 1", 3: "stuck at 4"})),
              label="The key insight"),
    notes={"cpp": "No recursion: a line of 10,000 servers would nest 10,000 calls. A list used as a stack has no such limit.",
           "java": "No recursion: a line of 10,000 servers could end in a StackOverflowError. A stack of our own has no such limit.",
           "python": "No recursion: Python stops after 1000 nested calls. A list used as a stack has no such limit."},
    blocks={
        "graph": text("Who is linked to whom?", "Each cable is entered at both ends. The list of places to try starts with server 1."),
        "take": text("Where next?", "Takes the LAST entry of the list, so the walk goes on from the newest server. A server that has a number is skipped.",
                     "Taking the last entry makes the walk go deep.",
                     "Taking the first entry would be a walk in rounds. Then extra cables could join two branches, and low would be wrong."),
        "enter": text("Number the server", "Gives out the next number, notes where we came from, and adds the neighbours without a number to the list."),
        "back": text("How far back does it get?", "Last server first: takes the smallest low of all neighbours except the one we came from.",
                     "Going backwards, everything found later is finished already. Earlier servers still have low = number, which is just what we want.",
                     "Without leaving out the cable we came by, everybody would get back, and no cable would ever be critical."),
        "decide": text("Is the cable critical?", "low = number means: no way back except over this cable."),
        "done": text("Sort the result", "By the smaller server, then by the larger one."),
        "io": text("Read the input", "Reads the cables and prints the critical ones, or EMPTY."),
    },
    frames={
        "graph": forget(lambda e: ("The network. We walk through it, starting at server 1, and always go on from the newest server we found.", rack(e.a)) if hasattr(e.a, "waiting") else MERGE),
        "take": rack_take, "enter": rack_enter, "back": rack_back, "decide": rack_decide,
        "done": lambda e: (f"{'Critical, in red: ' + names(f'{a} – {b}' for a, b in e.result) + '.' if e.result else 'Every server has a second way back, so no cable is critical. The answer is EMPTY.'}",
                           rack(e.b, answer=", ".join(f"{a} {b}" for a, b in e.result) or "EMPTY")),
    },
    cases=[
        case("Example", "Three servers in a circle, and one that hangs on a single cable.", 4, [(1, 2), (2, 3), (3, 1), (2, 4)]),
        case("Two circles", "Only the cable between them is critical.", 6, [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 6), (6, 4)]),
        case("A line", "Without a circle, every cable is critical.", 3, [(1, 2), (2, 3)]),
        case("A circle", "Every cable can be replaced by the way around.", 3, [(1, 2), (2, 3), (1, 3)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Count Strongly Connected Components
# ═════════════════════════════════════════════════════════════════════════════

STREETS = {
    (5, 5): [(.05, .1), (.05, .9), (.4, .5), (.7, .5), (.97, .5)],
    (4, 5): [(.05, .5), (.35, .5), (.65, .5), (.95, .5)],
    (3, 2): [(.1, .5), (.5, .5), (.9, .5)],
}
HUES = [None, "a", "c", "b", "good", "base"]


def town(v, now=None, waiting=None, used=(), **extra):
    second = hasattr(v, "group")
    line = (v.waiting if waiting is None else waiting)[::-1]
    line = [x if isinstance(x, int) else f"{'↩' if x[1] else ''}{x[0]}" for x in line]
    done = {x: k + 1 for k, x in enumerate(v.finished)}
    if second:
        tones = {i - 1: "now" if i == now else HUES[v.group[i]] for i in range(1, v.n + 1)}
        subs = {i - 1: f"group {v.group[i]}" if v.group[i] else None for i in range(1, v.n + 1)}
        marks = {k: "now" if (a, b) in used else HUES[v.group[a]] if v.group[a] == v.group[b] else None for k, (a, b) in enumerate(v.edges)}
        row = {k: HUES[v.group[x]] for k, x in enumerate(v.finished)}
    else:
        tones = {i - 1: "now" if i == now else "base" if i in done else "a" if v.seen[i] else None for i in range(1, v.n + 1)}
        subs = {i - 1: f"left {NTH[done[i]]}" if i in done else None for i in range(1, v.n + 1)}
        marks = {k: "now" if (a, b) in used else None for k, (a, b) in enumerate(v.edges)}
        row = {}
    return board(line_up("finished", "order of leaving", v.finished, v.n, row), line_up("stack", "still to do, next one on the left (↩ = leave)", line, 6),
                 graph=graph([(x, y, i + 1) for i, (x, y) in enumerate(STREETS[v.n, len(v.edges)])], [(a - 1, b - 1, None) for a, b in v.edges], tones, marks, subs, height=150, directed="all"), **extra)


def town_enter(e):
    v = e.a
    if not v.seen[v.v] or e.b.seen[v.v]:
        return MERGE
    new = [w for w in v.ahead[v.v] if not v.seen[w]]
    old = [w for w in v.ahead[v.v] if v.seen[w]]
    said = f"Walk 1, arrive at {v.v}. "
    if new:
        said += f"First put a note on the list to leave {v.v} later, then {names(new)} on top: {'that comes' if len(new) == 1 else 'those come'} first."
    elif old:
        said += f"The arrow leads to {names(old)}, which we have seen. So the next thing to do is to leave {v.v}."
    else:
        said += f"No arrow leads on. So the next thing to do is to leave {v.v}."
    return said, town(v, v.v)


def town_leave(e):
    v = e.a
    if len(v.finished) == len(e.b.finished):
        return MERGE
    return (f"Leave {v.v}: everything that can be reached from it is done. It is the {NTH[len(v.finished)]} to be left, so write it down.", town(v, v.v),
            ask(f"All arrows out of {v.v} are done. When does {v.v} get its place in the order of leaving?", "now", ("it had one on arrival", "The order is about leaving, not about arriving.")) if len(v.finished) == 1 else None)


def town_new(e):
    v = e.a
    g = v.groups
    first = f"Walk 2 goes against the arrows, and the one that was left LAST starts: {v.start}. " if g == 1 else f"Next in reverse order without a group: {v.start}. "
    return (first + f"Vertex {v.start} opens group {g}. Who can reach it?", town(v, v.start, groups=g),
            ask("Which vertex starts the second walk?", v.start, (v.finished[0], "That one was left first. We go through the order from the end.")) if g == 1 and v.n > 1 else None)


def town_flood(e):
    """The step for one whole group, when its flood has ended."""
    v, g = e.a, e.a.groups
    mine = [i for i in range(1, v.n + 1) if v.group[i] == g]
    if v.waiting or memory.get("told") == g or not all(v.group[w] for x in mine for w in v.back[x]):
        return MERGE
    memory["told"] = g
    outside = sorted({w for x in mine for w in v.back[x] if v.group[w] != g})
    used = [(a, b) for a, b in v.edges if a in mine and b in mine]
    if len(mine) > 1:
        said = f"Against the arrows we get from {v.start} to {names([x for x in mine if x != v.start])}. They can reach {v.start}, and {v.start} can reach them. So they form group {g}."
    else:
        said = f"Nobody new can reach {v.start}, so it is alone in group {g}."
    if outside:
        said += f" The arrow from {names(outside)} comes out of a finished group. It does not count."
    return (said, town(v, used=used, groups=g),
            ask(f"Going against the arrows from {v.start}, how many vertices get into group {g}?", len(mine), (len(mine) + 1, "Vertices that have a group already do not count again."), (len(mine) - 1, f"{v.start} itself counts too.")))


def lanes(tones, marks=None, subs=None, **extra):
    return board(graph=graph([(.05, .1, 1), (.05, .9, 2), (.38, .5, 3), (.95, .5, 4)], [(0, 1, None), (1, 2, None), (2, 0, None), (2, 3, None)], tones, marks, subs, height=140, directed="all"), **extra)


explain(
    "Count Strongly Connected Components", "board", "components",
    plain="In a town of one-way streets, two places belong together if you can drive from each one to the other. How many such groups are there?",
    slow="Start a drive at every place and note where it can get to: 10,000 drives through 50,000 streets are 500 million steps.",
    idea="Two walks are enough. The first follows the arrows and notes the order in which places are LEFT, that is, when everything behind them is done. The second starts with the place that was left last "
         "and goes against the arrows. Everything it reaches is one group. Then the next, and so on. This is Kosaraju's algorithm.",
    recipe=dict(graph="Places, and arrows that work in one direction only.", memory="The order in which places are left, and later the group of each place.",
                step="Walk 1: go deep along the arrows and note when a place is left. Walk 2: in reverse order, flood against the arrows.",
                why="The place left last lies in a group that no other unfinished group leads to. Against the arrows, the flood cannot leak out.",
                answer="The number of floods in the second walk."),
    time="O(vertices + edges)", space="O(vertices + edges)",
    legend={"now": "current vertex, or arrows inside the group", "a": "on the way, or group 1", "base": "left", "c": "group 2", "b": "group 3", "bad": "too many", "good": "left last"},
    why=intro("Why the second walk goes backwards.",
              ("1, 2 and 3 form a circle: each can reach the others. 4 can be reached, but there is no way back. So there are two groups: {1, 2, 3} and {4}.",
               lanes({0: "a", 1: "a", 2: "a", 3: "c"}, {0: "a", 1: "a", 2: "a"})),
              ("Follow the arrows from 1, and you get to all four. Too many! The walk leaks out of the group over the arrow 3 → 4.",
               lanes({0: "now", 1: "bad", 2: "bad", 3: "bad"}, {3: "bad"})),
              ("Now go AGAINST the arrows from 1: to 3, then to 2, and that is all. The arrow 3 → 4 cannot be used in this direction. Exactly the group!",
               lanes({0: "now", 1: "a", 2: "a"}, {0: "a", 1: "a", 2: "a"}),
               ask("Going against the arrows from 1, can you get to 4?", "no", ("yes", "You would need an arrow from 4 back to the others."))),
              ("But it matters who starts. Against the arrows from 4 you would get everywhere. So 1, 2 or 3 has to start, not 4. How do we know?",
               lanes({0: "bad", 1: "bad", 2: "bad", 3: "now"}, {3: "bad"})),
              ("Walk 1 tells us. Going along the arrows, 4 is a dead end and is left early. The start of it all, here 1, is left last. So: go through the order of leaving from its end.",
               lanes({0: "good", 3: "base"}, None, {3: "left 1st", 0: "left last"})),
              label="The key insight"),
    notes={"cpp": "The flag leaving says why an entry is on the list: to enter a vertex, or to leave it.",
           "java": "A negative number on the stack means: leave this vertex. That saves a second stack.",
           "python": "The flag leaving says why an entry is on the list: to enter a vertex, or to leave it."},
    blocks={
        "graph": text("Arrows in both directions", "ahead has the arrows as given, back has them turned around."),
        "take": text("Take the next thing to do", "Always the last entry, so the walk goes deep. Starting at every vertex makes sure that none is missed."),
        "leave": text("Leave a vertex", "Everything behind it is done. Write it down in the order of leaving."),
        "enter": text("Arrive at a vertex", "First add the note to leave it again, then its new neighbours. They lie on top, so they are done before.",
                      None, "Writing a vertex down on arrival gives a different order, and the groups come out wrong."),
        "again": text("Second walk, from the end", "Goes through the order of leaving backwards. Vertices with a group are skipped."),
        "new": text("Open a new group", "This vertex has no group yet, so nobody so far belongs together with it."),
        "flood": text("Flood against the arrows", "Everybody who can reach this vertex and has no group yet joins.",
                      "They can reach the start. And since the start was left last, the start can reach them as well."),
        "done": text("Count the groups", "One for each flood of the second walk."),
        "io": text("Read the input", "Reads the graph and prints the number of groups."),
    },
    frames={
        "graph": forget(lambda e: ("One-way streets between places. Walk 1 follows the arrows, starting at vertex 1.", town(e.a, waiting=[])) if hasattr(e.a, "finished") else MERGE),
        "take": lambda e: MERGE, "leave": town_leave, "enter": town_enter, "again": lambda e: MERGE, "new": town_new,
        "flood": town_flood,
        "done": lambda e: (f"Every vertex has a group. There {'are' if e.result != 1 else 'is'} {plural(e.result, 'component')}.", town(e.b, waiting=[], answer=e.result)),
    },
    cases=[
        case("Example", "A circle of three, followed by two vertices with no way back.", 5, [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5)]),
        case("Two pairs", "The arrow 2 → 3 leads over, but none leads back.", 4, [(1, 2), (2, 1), (2, 3), (3, 4), (4, 3)]),
        case("One-way only", "No circle at all, so everyone is alone.", 3, [(1, 2), (2, 3)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Reconstruct Itinerary
# ═════════════════════════════════════════════════════════════════════════════

AIRPORTS = {
    "JFK KUL NRT": dict(JFK=(.5, .1), KUL=(.1, .85), NRT=(.9, .85)),
    "ATL JFK SFO": dict(JFK=(.1, .15), ATL=(.9, .15), SFO=(.5, .92)),
    "JFK LHR MUC SFO SJC": dict(JFK=(.05, .5), MUC=(.28, .5), LHR=(.51, .5), SFO=(.74, .5), SJC=(.96, .5)),
}


def trip(v, here=None, ticket=None, **extra):
    towns = sorted({x for t in v.tickets for x in t})
    spots = AIRPORTS[" ".join(towns)]
    used = memory["used"]
    marks = {k: "now" if k == ticket else "good" if k in memory["settled"] else "a" if k in used else None for k in range(len(v.tickets))}
    size = len(v.tickets) + 1
    return board(line_up("path", "path: where we are, from the start", v.path, size, {len(v.path) - 1: "now"} if v.path else {}),
                 line_up("route", "route, written from the end", v.route, size, {k: "good" for k in range(len(v.route))}),
                 graph=graph([(*spots[t], t) for t in towns], [(towns.index(a), towns.index(b), None) for a, b in v.tickets], {k: "now" if t == here else None for k, t in enumerate(towns)}, marks,
                             height=80 if len(towns) == 5 else 150, directed="all"), **extra)


def trip_fly(e):
    if e.alone:
        return MERGE
    v = e.a
    here, to = v.path[-2], v.path[-1]
    k = next(i for i, t in enumerate(v.tickets) if t == (here, to) and i not in memory["used"])
    memory["used"].append(k)
    choices = sorted(e.b.flights[here])
    return (f"At {here}. " + (f"There are tickets to {names(choices)}. Take the first in the alphabet: {to}." if len(set(choices)) > 1 else f"The only ticket left goes to {to}. Take it.") + " The ticket is used up.",
            trip(v, to, k),
            ask(f"You are at {here} with tickets to {names(choices)}. Which one is tried first?", to, *[(c, f"{to} comes first in the alphabet.") for c in choices if c != to][:2]) if len(set(choices)) > 1 else None)


def trip_stuck(e):
    v = e.a
    here = v.route[-1]
    left = len(v.tickets) - len(memory["used"])
    if v.path:
        k = next(i for i in reversed(memory["used"]) if v.tickets[i] == (v.path[-1], here) and i not in memory["settled"])
        memory["settled"].add(k)
    if len(v.route) == 1:
        said = f"{here} has no ticket left. " + (f"But {plural(left, 'ticket')} {'are' if left > 1 else 'is'} unused! No harm done: a dead end can only be the END of the trip. So write {here} down as the last stop and go back one step." if left
                                              else f"All tickets are used, so {here} is the end of the trip. Write the route down from its end, and go back one step.")
    else:
        said = f"{here} has no ticket left either. Write it down in front of {v.route[-2]}" + (", and go back one step." if v.path else ". That was the start.")
    return said, trip(v, v.path[-1] if v.path else None), ask(f"No ticket leaves {here} any more. Where in the route does {here} belong?", "at the end", ("at the start", "Nobody can fly on from there. So it comes after everything else.")) if len(v.route) == 1 and left else None


def triangle(path, tones, marks, **extra):
    return board(line_up("r", "the trip", path, 4), graph=graph([(.5, .1, "JFK"), (.1, .85, "KUL"), (.9, .85, "NRT")], [(0, 1, None), (0, 2, None), (2, 0, None)], tones, marks, height=130, directed="all"), **extra)


explain(
    "Reconstruct Itinerary", "board", "itinerary",
    plain="Someone gives you a pile of plane tickets. Put them in order: start at JFK, use every ticket once. If several orders work, take the one that comes first in the alphabet.",
    slow="Try an order, and when it gets stuck with tickets left over, go back and try another. In a bad case that means trying an enormous number of orders.",
    idea="Always fly to the first airport in the alphabet, until no ticket is left where you are. Such a dead end can only be the END of the trip. Write it down from the back, step back, and go on "
         "from there. Read the notes in reverse at the end. This is Hierholzer's algorithm.",
    recipe=dict(graph="Airports are points, and each ticket is an arrow that can be used once.",
                memory="path: the way from JFK to where we are. route: the end of the trip, already certain, written from the back.",
                step="Is there a ticket from here? Fly to the first airport in the alphabet. If not, move this airport from the path to the route.",
                why="Where we get stuck, no ticket is left. So whatever is still missing must come BEFORE this airport in the trip.",
                answer="The route, read from its end."),
    time="O(tickets · log tickets)", space="O(tickets)",
    legend={"now": "current airport, or the ticket just used", "a": "used, place not yet certain", "good": "certain", "bad": "stuck"},
    why=intro("What to do about dead ends.",
              ("Three tickets: JFK to KUL, JFK to NRT, and NRT to JFK. In the alphabet, KUL comes before NRT. So fly to KUL first?",
               triangle(["JFK", "KUL"], {1: "now"}, {0: "now"})),
              ("Stuck! No ticket leaves KUL, and two are unused. The obvious fix is to undo it and try NRT. With many tickets, all that undoing takes forever.",
               triangle(["JFK", "KUL"], {1: "bad"}, {0: "bad"}, unused=2)),
              ("Look again: nothing leaves KUL. So wherever KUL stands in the trip, nothing can follow. It must be the LAST stop. We have not made a mistake, we have found the end!",
               triangle([None, None, None, "KUL"], {1: "good"}, {0: "good"}),
               ask("No ticket leaves KUL. Which place in the trip can KUL have?", "only the last", ("only the second", "After KUL the trip would have to go on, but it cannot."), ("any", "Every place but the last needs a flight that leaves."))),
              ("So keep KUL as the end and go back to JFK. The other two tickets make a round trip: JFK, NRT, JFK. Put it in front. Nothing was undone, and every ticket was touched once.",
               triangle(["JFK", "NRT", "JFK", "KUL"], {0: "good", 1: "good", 2: "good"}, {0: "good", 1: "good", 2: "good"})),
              label="The key insight"),
    notes={"cpp": "The tickets are sorted backwards, so the first airport in the alphabet is the last one in each list, and pop_back is instant.",
           "java": "A PriorityQueue hands out the first airport in the alphabet. addFirst writes the route from the back, so no reversing is needed.",
           "python": "The tickets are sorted backwards, so the first airport in the alphabet is the last one in each list, and pop() is instant."},
    blocks={
        "sort": text("Sort the tickets", "For each airport, a list of where its tickets go, ready to hand out the first one in the alphabet."),
        "look": text("Where are we?", "The last airport on the path. When the path is empty, everything is written down."),
        "fly": text("Fly on", "If a ticket is left here, take the first one in the alphabet. It is removed, so it cannot be used twice."),
        "stuck": text("Stuck: write it down", "No ticket leaves here any more, so this airport goes to the back of the trip. Go back one step.",
                      "Everything that is still unused starts at an airport further up the path. It will be put in front of this one."),
        "done": text("Turn the route around", "It was written from the end, so the reverse is the trip."),
        "io": text("Read the input", "Reads the tickets and prints the airports in order."),
    },
    frames={
        "sort": forget(lambda e: memory.update(used=[], settled=set()) or (("Each ticket is an arrow and can be used once. We stand at JFK.", trip(e.a, "JFK")) if hasattr(e.a, "route") else MERGE)),
        "look": lambda e: MERGE, "fly": trip_fly, "stuck": trip_stuck,
        "done": lambda e: (f"Every ticket is used. Read the route from its end: {' '.join(e.result)}.", trip(e.b, answer=" ".join(e.result))),
    },
    cases=[
        case("A dead end", "KUL comes first in the alphabet, but nothing leaves it.", ["JFK KUL", "JFK NRT", "NRT JFK"]),
        case("Round trips", "Every airport is visited twice.", ["JFK SFO", "JFK ATL", "SFO ATL", "ATL JFK", "ATL SFO"]),
        case("One way", "Only one order is possible.", ["MUC LHR", "JFK MUC", "SFO SJC", "LHR SFO"]),
    ])
