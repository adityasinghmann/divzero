"""Graphs with lengths: shortest ways and the cheapest network."""
from math import inf

from board import ask, board, graph, grid, intro, show
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import forget, memory, names

# ═════════════════════════════════════════════════════════════════════════════
# Network Delay Time
# ═════════════════════════════════════════════════════════════════════════════

NETS = {
    5: [(.03, .5), (.4, .06), (.4, .94), (.72, .5), (.98, .5)],
    4: [(.3, .5), (.05, .5), (.6, .5), (.95, .5)],
    3: [(.1, .5), (.5, .5), (.9, .5)],
}


def net(v, now=None, used=(), stale=False, waiting=None, done=False, **extra):
    line = sorted(v.waiting if waiting is None else waiting)[:6]
    final = memory["final"]
    tones = {i - 1: "now" if i == now else "good" if i in final else "bad" if done and v.best[i] == inf else "a" if v.best[i] < inf else None for i in range(1, v.n + 1)}
    marks = {k: used[(a, b)] if (a, b) in used else "out" if a in final and a != now else None for k, (a, b, _) in enumerate(v.edges)}
    row = [[t for _, t in line], [d for d, _ in line]]
    return board(grid("heap", [r + [None] * (6 - len(r)) for r in row], "waiting, earliest first", heads=["node", "time"],
                      tones={(r, k): "bad" for k, (d, t) in enumerate(line) for r in (0, 1) if d > v.best[t]}),
                 graph=graph([(x, y, i + 1) for i, (x, y) in enumerate(NETS[v.n])], [(a - 1, b - 1, w) for a, b, w in v.edges], tones, marks,
                             {i - 1: f"time {show(v.best[i])}" if v.best[i] < inf else "not yet" for i in range(1, v.n + 1)}, height=165, directed="all"), **extra)


def net_take(e):
    if hasattr(e.a, "now") and not e.alone:
        memory["best"] = list(e.a.best)
    return MERGE


def net_stale(e):
    v = e.a
    if v.now <= v.best[v.u]:
        return MERGE
    return (f"Next is node {v.u} at time {v.now}. But node {v.u} was reached at time {v.best[v.u]} already. This is an old entry from before the better way was found. Throw it away.",
            net(v, v.u, time=v.now),
            ask(f"The heap hands out node {v.u} at time {v.now}, but its best time is {v.best[v.u]}. What now?", "ignore it", ("set it back", f"Time {v.best[v.u]} is better and was used already.")))


def net_relax(e):
    if not e.alone:
        return MERGE
    v, before = e.a, memory["best"]
    memory["final"].add(v.u)
    parts, used = [], {}
    for to, w in v.arrows[v.u]:
        t = v.now + w
        used[(v.u, to)] = "now" if t < before[to] else "bad"
        parts.append(f"{to} at {v.now} + {w} = {t}" + (", the first way there" if before[to] == inf else f", better than {before[to]}" if t < before[to] else f", no better than {before[to]}"))
    said = f"Take node {v.u} at time {v.now}. Nobody waits with an earlier time, so {v.now} is final. "
    said += "It sends the signal to " + "; ".join(parts) + "." if parts else "It has no arrows going out."
    q = None
    if v.arrows[v.u]:
        to, w = v.arrows[v.u][0]
        q = ask(f"The signal is at node {v.u} at time {v.now}. The arrow {v.u} → {to} takes {w}. Best time for {to} so far: {show(before[to])}. What is it after this step?", v.best[to],
                *([(v.now + w, f"That way takes longer than the {before[to]} known so far.")] if v.now + w >= before[to] else []),
                *([(before[to], f"{v.now} + {w} is earlier.")] if v.now + w < before[to] < inf else []), (w, f"The signal does not start at {v.u}. It gets there at time {v.now} first."))
    return said, net(v, v.u, used, time=v.now), q


def net_done(e):
    v = e.b
    lost = [i for i in range(1, v.n + 1) if v.best[i] == inf]
    if lost:
        return f"The heap is empty, and node {names(lost)} never got the signal. The answer is -1.", net(v, done=True, answer=-1)
    last = v.best.index(e.result, 1)
    return f"Every node has its final time. The last one to hear the signal is node {last}, at time {e.result}.", net(v, last, answer=e.result)


def detour(tones, marks, subs):
    return board(graph=graph([(.08, .5, "A"), (.5, .08, "B"), (.92, .5, "C")], [(0, 2, 7), (0, 1, 2), (1, 2, 3)], tones, marks, subs, height=130, directed="all"))


explain(
    "Network Delay Time", "board", "last_arrival",
    plain="A signal starts at one node and spreads along the arrows. Each arrow takes some time. When has everyone heard it?",
    slow="Following every possible route takes forever, because the number of routes explodes. Updating all times again and again until nothing changes takes up to n · edges steps: 500 million here.",
    idea="Watch the signal as it spreads. The next node to hear it is always the one with the earliest time on the list. Its time is final, so from there compute when its neighbours would hear it. "
         "Always take the earliest, never look back. This is Dijkstra's algorithm.",
    recipe=dict(graph="Nodes, and arrows that take a certain time.", memory="The best time known for each node, and a heap of (time, node), earliest on top.",
                step="Take the earliest entry. For each arrow out of that node: is its time plus the arrow earlier than what we know? Then write it down and add it to the heap.",
                why="All other ways start with a later entry and only get longer. So the earliest entry can never be beaten.",
                answer="The largest of the best times. If some node was never reached, -1."),
    time="O(edges · log edges)", space="O(nodes + edges)",
    legend={"now": "current node, or a better way", "a": "waiting", "good": "final", "bad": "not better, or out of date", "out": "used already"},
    why=intro("Why the earliest entry is always final.",
              ("A signal starts at A. The arrow straight to C takes 7. Is that when C hears it?", detour({0: "now"}, {0: "now"}, {0: "time 0", 2: "time 7?"})),
              ("Not so fast. B hears it at time 2, and passes it on: 2 + 3 = 5. The detour is quicker. So a time written next to a node may still improve.",
               detour({0: "good", 1: "now"}, {1: "good", 2: "now"}, {0: "time 0", 1: "time 2", 2: "time 5"}),
               ask("Straight takes 7. Via B it is 2 + 3. When does C hear the signal?", 5, (7, "The way via B is quicker."), (3, "The signal has to reach B first, at time 2."))),
              ("When is a time certain? After A, the list says: B at 2, C at 7. B is the earliest. Any other way to B would have to pass C first, at 7. Too late! So B at 2 is final.",
               detour({0: "good", 1: "good", 2: "a"}, {1: "good"}, {0: "final", 1: "final", 2: "time 7"})),
              ("That is the whole rule: the earliest entry on the list is final. Take it, let it improve its neighbours, repeat. It works because no arrow takes less than no time.",
               detour({0: "good", 1: "good", 2: "good"}, {1: "good", 2: "good"}, {0: "final", 1: "final", 2: "time 5"})),
              label="The key insight"),
    notes={"cpp": "priority_queue gives the largest first. greater<> turns it around. Pairs are compared by time first.",
           "java": "The comparator orders the entries by time. For very large numbers, use Integer.compare instead of a - b.",
           "python": "Tuples are compared by their first part, the time. inf is larger than every number."},
    blocks={
        "graph": text("Who sends to whom?", "arrows[u] lists all arrows that leave u, with their time."),
        "start": text("The signal starts", "Time 0 at the start, and no time known anywhere else."),
        "take": text("Take the earliest entry", "The heap hands out the smallest time."),
        "stale": text("Is it out of date?", "A better way may have been found after this entry was added. Then skip it.",
                      "Finding and removing the old entry inside the heap would be slow. Skipping it later costs nothing.",
                      "The answer would still be right, but nodes would be handled many times over."),
        "relax": text("Pass the signal on", "For each arrow: if this way is earlier than the best time so far, write it down and add an entry."),
        "done": text("Who was last?", "The largest time is when everyone has heard it."),
        "io": text("Read the input", "Reads the arrows and the start, and prints the time."),
    },
    frames={
        "graph": lambda e: MERGE,
        "start": forget(lambda e: memory.update(final=set()) or (f"The signal starts at node {e.a.start}, at time 0. Every number on an arrow is the time it takes. The heap holds one entry: node {e.a.start} at time 0.", net(e.a))),
        "take": net_take, "stale": net_stale, "relax": net_relax, "done": net_done,
    },
    cases=[
        case("A quicker detour", "The straight arrow to 2 takes 7. Going through 3 is quicker.", 5, [(1, 2, 7), (1, 3, 2), (3, 2, 3), (2, 4, 1), (3, 4, 8), (4, 5, 2)], 1),
        case("Example", "Only one way to each node.", 4, [(2, 1, 1), (2, 3, 1), (3, 4, 1)], 2),
        case("Out of reach", "No arrow leads to node 3.", 3, [(1, 2, 1), (3, 2, 4)], 1),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Rounds over all edges: Cheapest Flights and Negative Cycle Detection
# ═════════════════════════════════════════════════════════════════════════════

AIR = {
    4: [(.05, .5), (.45, .06), (.45, .94), (.95, .5)],
    3: [(.1, .9), (.5, .08), (.9, .9)],
}


def table(rows, rounds, heads, cols, title, row=None, cell=None, reads=None, extra_tones=None):
    """One row for each round. Rows still to come are empty."""
    tones = {(r, c): "base" for r in range(len(rows)) for c, x in enumerate(rows[r]) if x is not None and r < (row if row is not None else 0)}
    tones.update({k: t for k, t in (((row, cell), "now"), ((reads or (None, None)), "a")) if k[0] is not None and k[1] is not None})
    tones.update(extra_tones or {})
    return grid("table", rows + [[None] * len(cols)] * (rounds - len(rows)), title, cols=cols, heads=heads, tones=tones)


def air(v, flight=None, cell=None, reads=None, bad=False, waiting=True, done=False, extra_tones=None, marks=None, formula=None, now=None, links=(), **extra):
    rows = [list(r) for r in memory["rows"]]
    r = len(rows) - 1
    marks = marks or {k: ("bad" if bad else "now") if k == flight else None for k in range(len(v.flights))}
    return board(table(rows, v.k + 2, [f"≤ {i}" if i else "0" for i in range(v.k + 2)], range(v.n), "cheapest price to each city with at most this many flights", r, cell, reads, extra_tones),
                 links=links, formula=formula, now=now,
                 graph=graph([(x, y, i) for i, (x, y) in enumerate(AIR[v.n])], [(a, b, p) for a, b, p in v.flights],
                             {i: "good" if i == v.src else "c" if i == v.dst else None for i in range(v.n)}, marks, {v.src: "start", v.dst: "goal"}, height=150, directed="all"), **extra)


def air_start(e):
    if not hasattr(e.a, "cost"):
        return MERGE
    memory["rows"] = [list(e.a.cost)]
    return (f"From city {e.a.src} to city {e.a.dst} {'with at most ' + plural(e.a.k, 'stop') if e.a.k else 'without any stop'}. That means at most {plural(e.a.k + 1, 'flight')}. With 0 flights we can only be at the start, for 0.",
            air(e.a, stops=e.a.k))


def air_round(e):
    v = e.a
    if not hasattr(v, "after") or (hasattr(e.b, "flight") and e.b.flight == v.flight):
        return MERGE
    memory["rows"].append(list(v.after))
    memory["f"] = -1
    return (f"Round {v.flight}: which prices are possible with at most {plural(v.flight, 'flight')}? Copy the row above first, because fewer flights are fine too.", air(v, stops=v.k))


def air_fly(e):
    if e.alone:
        return MERGE
    v = e.a
    f = memory["f"] = memory["f"] + 1
    memory["rows"][-1] = list(v.after)
    r = len(memory["rows"]) - 1
    a, b, p = v.a, v.b, v.price
    if v.cost[a] == inf:
        if v.after[a] == inf:
            return MERGE
        memory["traps"] = memory.get("traps", 0) + 1
        return (f"Flight {a} → {b}: city {a} was only reached in this round, and in the row above it is still ∞. So this flight has to wait for the next round." if memory["traps"] > 1 else
                f"Flight {a} → {b}. Careful! City {a} was reached in this very round. In the row above it is still ∞. Going on from it now would be two flights in one round. So: not yet.",
                air(v, f, reads=(r - 1, a), bad=True, stops=v.k),
                ask(f"In round {v.flight} we just reached city {a}. May the flight {a} → {b} start from there in the same round?", "no", ("yes", "That would be one flight more than this round allows.")))
    total, old = v.cost[a] + p, e.b.after[b]
    better = total < old
    return (f"Flight {a} → {b} for {p}: {v.cost[a]} from the row above, plus {p}, makes {total}. " + (f"{'City ' + str(b) + ' was not reachable before' if old == inf else 'Better than ' + str(old)}, so write {total}." if better else f"Not better than {old}, so nothing changes."),
            air(v, f, b, (r - 1, a), bad=not better, stops=v.k, links=[(("table", r - 1, a), ("table", r, b), "a")], now=("table", r, b),
                formula=f"min( {show(old)} , {v.cost[a]}@a + {p} ) = {min(total, old)}@now"),
            ask(f"City {a} costs {v.cost[a]} in the row above, and the flight {a} → {b} costs {p}. City {b} so far: {show(old)}. What stands there now?", min(total, old),
                (max(total, old) if max(total, old) < inf else p, "Take the smaller of the two." if max(total, old) < inf else f"Add the {v.cost[a]} it takes to get to city {a}."),
                *([(v.after[a] + p, f"That uses the price of city {a} from this round. Read the row above.")] if v.after[a] != v.cost[a] else [])))


def air_done(e):
    v, rows = e.b, memory["rows"]
    r = len(rows) - 1
    if e.result == -1:
        return f"City {v.dst} is still ∞ after {plural(v.k + 1, 'flight')}. There is no such route: -1.", air(v, extra_tones={(r, v.dst): "bad"}, answer=-1)
    way, at, k = [], v.dst, r  # back through the rows: where did each price come from?
    while k and at != v.src:
        if rows[k][at] == rows[k - 1][at]:
            k -= 1
            continue
        f = next(i for i, (a, b, p) in enumerate(v.flights) if b == at and rows[k - 1][a] + p == rows[k][at])
        way.append(f)
        at, k = v.flights[f][0], k - 1
    towns = [v.src] + [v.flights[f][1] for f in way[::-1]]
    return (f"{'Both' if v.k == 1 else 'All ' + str(v.k + 1)} rounds are done. City {v.dst} costs {e.result}. In green, the route: {' → '.join(map(str, towns))}." if v.k else f"One round is all we have: no stops means one flight. City {v.dst} costs {e.result}.",
            air(v, extra_tones={(r, v.dst): "good"}, marks={f: "good" for f in way}, answer=e.result))


def hops(rows, marks, tones=None, **extra):
    return board(grid("t", rows, "price with at most this many flights", cols=["S", "M", "G"], heads=["0", "≤ 1", "≤ 2"], tones=tones),
                 graph=graph([(.08, .5, "S"), (.5, .08, "M"), (.92, .5, "G")], [(0, 2, 500), (0, 1, 100), (1, 2, 100)], {0: "good", 2: "c"}, marks, height=110, directed="all"), **extra)


explain(
    "Cheapest Flights Within K Stops", "board", "cheapest",
    plain="Find the cheapest route from one city to another, but with at most k stops on the way. A route with more stops does not count, even if it is cheaper.",
    slow="Following every route of up to k + 1 flights explodes. And taking the cheapest city first, as in Dijkstra's algorithm, goes wrong: a cheap way with many stops can hide a dearer one with few.",
    idea="Work in rounds. After round r, the table holds the cheapest prices with at most r flights. One more round means: look at every flight once and see whether it makes some city cheaper. "
         "k stops are k + 1 flights, so do k + 1 rounds.",
    recipe=dict(graph="Cities, and one-way flights with a price.", memory="The cheapest price of each city with at most r flights. One row for each round.",
                step="Copy the row. Then for every flight a → b: price of a in the OLD row plus the flight. Cheaper? Write it into the new row.",
                why="A cheapest route with r flights is a cheapest route with r - 1 flights plus one more. All of those are in the row above.",
                answer="The price of the goal after k + 1 rounds."),
    time="O(k · flights)", space="O(cities)",
    smaller="The program keeps only two rows: cost is the row above and the copy is the new one.",
    legend={"now": "this flight, or the new price", "a": "read from the row above", "good": "start, or the best route", "c": "goal", "bad": "no use", "base": "finished rows"},
    why=intro("Why the number of flights has to be part of the table.",
              ("From S to G: straight for 500, or through M for 100 + 100 = 200. Of course you take the 200, if you are allowed to stop.",
               hops([[None] * 3] * 3, {1: "good", 2: "good"})),
              ("With no stop allowed, only 500 counts. So the best price depends on how many flights you may take. Make one row for each number of flights. With 0 flights you are at S.",
               hops([[0, inf, inf], [None] * 3, [None] * 3], {0: "good"}, {(0, 0): "now"})),
              ("With one flight you get to M for 100 or to G for 500. Both start from the row above.",
               hops([[0, inf, inf], [0, 100, 500], [None] * 3], {0: "now", 1: "now"}, {(0, 0): "a", (1, 1): "now", (1, 2): "now"})),
              ("With two flights: M costs 100 in the row above, plus 100 for M → G. That is 200, cheaper than 500. Always read the row above: that is what counts the flights.",
               hops([[0, inf, inf], [0, 100, 500], [0, 100, 200]], {2: "now"}, {(1, 1): "a", (2, 2): "now"}, now=("t", 2, 2)),
               ask("Row ≤ 1 says M costs 100. The flight M → G costs 100. What does G cost with at most 2 flights?", 200, (500, "The way through M is cheaper."), (100, "That is only the last flight. Getting to M costs 100 too."))),
              label="The key insight"),
    notes={"cpp": "NEVER is 10^9: large enough to mean unreachable, small enough that adding a price does not overflow.",
           "java": "clone() copies the array. Without it, both names would mean the same row.",
           "python": "cost[:] makes a copy. after = cost would only give the same row a second name."},
    blocks={
        "start": text("Zero flights", "The start costs 0, and nothing else can be reached."),
        "round": text("One more flight is allowed", "k stops mean k + 1 flights, so there are k + 1 rounds. Each begins with a copy of the prices.",
                      None, "Without the copy, one round could use several flights in a row, and the limit of k stops would be broken."),
        "fly": text("Try every flight", "Price of the departure city in the old row, plus the flight. If that is cheaper, write it into the new row."),
        "finish": text("The new row takes over", "What was new becomes the row above for the next round."),
        "done": text("Read the goal", "The price of the goal, or -1 if it was never reached."),
        "io": text("Read the input", "Reads the flights, both cities and k, and prints the price."),
    },
    frames={"start": forget(air_start), "round": air_round, "fly": air_fly, "finish": lambda e: MERGE, "done": air_done},
    cases=[
        case("Example", "0 → 1 → 2 → 3 would cost only 400, but it has two stops.", 4, [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)], 0, 3, 1),
        case("One more stop", "The same flights with two stops allowed: now 400 counts.", 4, [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)], 0, 3, 2),
        case("No stops", "Only a direct flight counts.", 3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 0),
        case("Too far", "The goal needs one stop, but none is allowed.", 3, [(0, 1, 100), (1, 2, 100)], 0, 2, 0),
    ])


LOOPS = {
    3: [(.15, .1), (.85, .1), (.5, .92)],
    4: [(.05, .5), (.35, .5), (.65, .5), (.95, .5)],
}


def loop(v, edge=None, cell=None, reads=None, bad=False, marks=None, tones=None, formula=None, now=None, extra_tones=None, **extra):
    rows = [list(r) for r in memory["rows"]]
    r = len(rows) - 1
    return board(table(rows, v.n + 1, ["start"] + [f"round {i}" for i in range(1, v.n + 1)], range(1, v.n + 1), "the cheapest total found for each node", r, cell, reads, extra_tones),
                 formula=formula, now=now,
                 graph=graph([(x, y, i + 1) for i, (x, y) in enumerate(LOOPS[v.n])], [(a - 1, b - 1, w) for a, b, w in v.edges], tones or {},
                             marks or {k: ("bad" if bad else "now") if k == edge else None for k in range(len(v.edges))}, height=140, directed="all"), **extra)


def loop_round(e):
    v = e.a
    if not hasattr(v, "changed") or (hasattr(e.b, "round") and e.b.round == v.round):
        return MERGE
    memory["rows"].append(list(memory["rows"][-1]))
    memory["f"] = -1
    return MERGE


def loop_relax(e):
    if e.alone:
        return MERGE
    v = e.a
    f = memory["f"] = memory["f"] + 1
    old, total = e.b.cost[v.v], e.b.cost[v.u] + v.w
    memory["rows"][-1] = list(v.cost[1:])
    r = len(memory["rows"]) - 1
    if total < old:
        memory["came"][v.v] = f
        memory["last"] = v.v
    sign = f"+ {v.w}" if v.w >= 0 else f"− {-v.w}"
    return (f"Round {v.round}, {v.u} → {v.v}: {e.b.cost[v.u]} {sign} = {total}. " + (f"Below {old}, so node {v.v} gets {total}." if total < old else f"Not below {old}, so nothing changes."),
            loop(v, f, v.v - 1, (r, v.u - 1) if v.u != v.v else None, bad=total >= old, changed="yes" if v.changed else "no", now=("table", r, v.v - 1),
                 formula=f"min( {old} , {e.b.cost[v.u]}@a {sign.replace('−', '-')} ) = {min(old, total)}@now"),
            ask(f"Node {v.u} has {e.b.cost[v.u]}, and {v.u} → {v.v} weighs {v.w}. Node {v.v} has {old}. What does it get?", min(old, total), (max(old, total), "Keep the smaller of the two."), (v.w, f"Add what node {v.u} has.")))


def loop_calm(e):
    v = e.a
    if not e.returned:
        if v.round == v.n:
            return MERGE
        return f"Something changed in round {v.round}, so go through all edges once more. Every round lets the numbers travel at least one edge further.", loop(v, changed="yes")
    return (f"Round {v.round} changed nothing, so no later round will either. Around a negative circle the numbers would fall forever. So there is none: false.", loop(v, changed="no", answer="false"))


def loop_done(e):
    v, came = e.b, memory["came"]
    x = memory["last"]
    for _ in range(v.n):
        x = v.edges[came[x]][0]
    circle, at = [], x
    while not circle or at != x:
        circle.append(came[at])
        at = v.edges[came[at]][0]
    circle.reverse()
    total = " ".join([str(v.edges[circle[0]][2])] + [f"{'+' if v.edges[k][2] >= 0 else '−'} {abs(v.edges[k][2])}" for k in circle[1:]]) + f" = {sum(v.edges[k][2] for k in circle)}"
    way = " → ".join(str(v.edges[k][0]) for k in circle) + f" → {v.edges[circle[0]][0]}"
    return (f"Round {v.n} still changed something. Without a negative circle, {plural(v.n - 1, 'round')} would have been enough. So there is one, in red: {way}, with {total}. The answer is true.",
            loop(v, marks={k: "bad" for k in circle}, tones={v.edges[k][0] - 1: "bad" for k in circle}, answer="true"))


def walk(subs, marks, total):
    return board(graph=graph([(.2, .1, 1), (.8, .1, 2), (.5, .92, 3)], [(0, 1, 1), (1, 2, -2), (2, 0, -1)], {k: "bad" for k in marks}, {k: "now" for k in marks}, subs, height=140, directed="all"), total=total)


explain(
    "Negative Cycle Detection", "board", "negative_cycle",
    plain="Every arrow has a weight, and some are negative. Is there a round trip whose weights add up to less than 0?",
    slow="Checking every possible round trip is hopeless: their number explodes with the size of the graph.",
    idea="Give every node the number 0 and let the edges improve them: if the number at the start of an arrow plus its weight is lower than the number at its end, take it. Normally this comes to rest "
         "after at most n - 1 rounds. Around a negative circle it never does. So: does round n still change something?",
    recipe=dict(graph="Nodes, and arrows with weights that may be negative.", memory="One number per node: the cheapest total of any way that ends there. At first 0, the way with no edges.",
                step="One round: go through all edges and improve the end of each one if possible.",
                why="Without a negative circle, a cheapest way visits no node twice, so it has at most n - 1 edges. After n - 1 rounds all are found.",
                answer="False as soon as a round changes nothing. True if round n still changes something."),
    time="O(nodes · edges)", space="O(nodes)",
    legend={"now": "this edge, or the new number", "a": "where the edge starts", "bad": "no improvement, or the circle", "base": "finished rounds"},
    why=intro("What a negative circle does to the numbers.",
              ("Walk around this circle and add up the weights. From 1 to 2: 1. From 2 to 3: 1 - 2 = -1. From 3 back to 1: -1 - 1 = -2.", walk({}, (0, 1, 2), -2)),
              ("Walk around it again and you are at -4. Then -6, then -8. There is no cheapest way: one more turn is always cheaper. Numbers that keep falling give the circle away.",
               walk({}, (0, 1, 2), "-4, -6, -8 ..."),
               ask("One turn adds -2. What is the total after five turns?", -10, (-2, "Each further turn subtracts 2 more."), (-5, "It is 2 less for every turn, not 1."))),
              ("Without such a circle, going in circles never pays. A cheapest way then visits each node at most once: with 3 nodes at most 2 edges. So after 2 rounds everything must be at rest.",
               walk({}, (0, 1), "at most 2 edges")),
              ("Hence the test: do n rounds. If the last one still finds something cheaper, there is a negative circle. Starting with 0 everywhere makes sure that no part of the graph is missed.",
               walk({0: "0", 1: "0", 2: "0"}, (), 0)),
              label="The key insight"),
    notes={"cpp": "long long matters. Around a negative circle the numbers can fall by 10^7 in every round, and 1000 rounds of that do not fit into an int.",
           "java": "long matters. Around a negative circle the numbers can fall by 10^7 in every round, and 1000 rounds of that do not fit into an int.",
           "python": "All nodes start with 0, so no value for infinity is needed."},
    blocks={
        "start": text("Everybody starts at 0", "As if there were a free way into every node.",
                      None, "Starting only at node 1 would miss circles that cannot be reached from there."),
        "round": text("At most n rounds", "Each round goes over all edges. We note whether anything changed."),
        "relax": text("Improve along every edge", "Is the way over this edge cheaper than the best one known for its end? Then take it."),
        "calm": text("Did anything change?", "If not, the numbers are final, and there is no negative circle."),
        "done": text("Still falling after n rounds", "That can only be a negative circle."),
        "io": text("Read the input", "Reads the edges and prints true or false."),
    },
    frames={
        "start": forget(lambda e: memory.update(rows=[[0] * e.a.n], came={}) or ("Every node starts with 0. Now go through the edges again and again. Watch whether the numbers come to rest.", loop(e.a))),
        "round": loop_round, "relax": loop_relax, "calm": loop_calm, "done": loop_done,
    },
    cases=[
        case("Example", "1 - 2 - 1 = -2: every turn is cheaper than the one before.", 3, [(1, 2, 1), (2, 3, -2), (3, 1, -1)]),
        case("Exactly zero", "1 - 2 + 1 = 0. A turn costs nothing, but it saves nothing either.", 3, [(1, 2, 1), (2, 3, -2), (3, 1, 1)]),
        case("Not reachable", "The circle cannot be reached from node 1. It is found anyway.", 4, [(1, 2, 5), (3, 4, -3), (4, 3, 2)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# City With the Fewest Reachable Neighbours
# ═════════════════════════════════════════════════════════════════════════════

ROADS = {4: [(.05, .5), (.4, .5), (.72, .06), (.95, .94)], 3: [(.1, .5), (.5, .5), (.9, .5)]}


def roads(v, tones=None, nodes=None, marks=None, links=(), formula=None, now=None, counts=None, count_tones=None, **extra):
    n = v.n
    rows = [[v.dist[i][j] for j in range(1, n + 1)] for i in range(1, n + 1)]
    counts = counts or []
    return board(grid("dist", rows, "dist: shortest way from row to column", cols=range(1, n + 1), heads=range(1, n + 1), tones=tones or {}),
                 grid("near", counts + [None] * (n - len(counts)), f"cities within {v.limit}", cols=range(1, n + 1), tones=count_tones),
                 links=links, formula=formula, now=now,
                 graph=graph([(x, y, i + 1) for i, (x, y) in enumerate(ROADS[n])], [(a - 1, b - 1, w) for a, b, w in v.roads], nodes, marks, height=130), **extra)


def roads_start(e):
    v = e.a
    if not hasattr(v, "dist"):
        return MERGE
    if len(e.b.__dict__) > 4 and not e.alone:
        return MERGE
    if not e.alone or not hasattr(v, "length"):
        return MERGE
    return ("dist holds the shortest way known between any two cities. So far only the direct roads are in it. ∞ means: no way known yet.",
            roads(v, {(i, i): "out" for i in range(v.n)}))


def road_middle(e):
    v = e.a
    if hasattr(e.b, "k") and e.b.k == v.k:
        return MERGE
    k, n = v.k, v.n
    gain = [(i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1) if v.dist[i][k] + v.dist[k][j] < v.dist[i][j]]
    tones = {(i - 1, i - 1): "out" for i in range(1, n + 1)}
    tones.update({p: "a" for x in range(n) for p in ((x, k - 1), (k - 1, x)) if x != k - 1})
    said = f"From now on, routes may pass through city {k}. For every pair ask: is the way to {k} (blue) plus the way on from {k} shorter? "
    ways = [i for i in range(1, n + 1) if i != k and v.dist[i][k] < inf]
    said += f"{plural(len(gain), 'pair')} will gain." if gain else f"No: only city {ways[0]} has a way to {k}, so nobody passes through." if len(ways) == 1 else "No pair gains anything."
    return said, roads(v, tones, {k - 1: "now"})


def road_shorter(e):
    v = e.a
    if not hasattr(v, "j") or v.dist == e.b.dist or v.i > v.j:
        return MERGE
    i, j, k = v.i, v.j, v.k
    first, second, old = v.dist[i][k], v.dist[k][j], e.b.dist[i][j]
    return (f"{i} to {j} through {k}: {first} + {second} = {first + second}. {'There was no way before' if old == inf else f'Shorter than {old}'}, so write it down. The way back, {j} to {i}, gets the same a little later.",
            roads(v, {(i - 1, k - 1): "a", (k - 1, j - 1): "b", (i - 1, j - 1): "now",}, {i - 1: "a", j - 1: "b", k - 1: "now"},
                  links=[(("dist", i - 1, k - 1), ("dist", i - 1, j - 1), "a"), (("dist", k - 1, j - 1), ("dist", i - 1, j - 1), "b")], now=("dist", i - 1, j - 1),
                  formula=f"{i}→{k}→{j}: {first}@a + {second}@b = {first + second}@now"),
            ask(f"{i} to {k} takes {first}, and {k} to {j} takes {second}. The way from {i} to {j} so far: {show(old)}. What is it now?", first + second,
                (old if old < inf else first, "The way through the middle is shorter." if old < inf else "Add both parts."), (first + second + 1, "Add the two parts once more.")))


def road_count(e):
    v = e.a
    if e.alone or not hasattr(v, "near"):
        return MERGE
    c = v.city
    counts = memory.setdefault("near", [])
    counts.append(v.near)
    others = [j for j in range(1, v.n + 1) if j != c]
    close = [j for j in others if v.dist[c][j] <= v.limit]
    tones = {(c - 1, j - 1): "good" if j in close else "bad" for j in others}
    said = f"City {c}: within {v.limit} {'are' if len(close) != 1 else 'is'} {names(close) if close else 'none'}. That makes {v.near}. "
    said += "The best so far." if c == 1 else f"As few as city {e.b.best}, and on a tie the larger number wins." if v.near == e.b.fewest else f"Fewer than before, so city {c} leads." if v.best == c else f"City {v.best} has fewer."
    return (said, roads(v, tones, {c - 1: "now", **{j - 1: "good" for j in close}}, counts=list(counts), count_tones={v.best - 1: "good"}),
            ask(f"Row {c} says: {', '.join(f'{j} is {show(v.dist[c][j])} away' if v.dist[c][j] < inf else f'{j} is out of reach' for j in others)}. How many are within {v.limit}?", v.near, (v.near + 1, f"Exactly {v.limit} still counts, but anything more does not."), *([(v.near - 1, f"A distance of exactly {v.limit} counts too.")] if v.near else [])))


def tour(rows, tones=None, marks=None, nodes=None, **extra):
    return board(grid("d", rows, "shortest way known", cols="ABC", heads="ABC", tones=tones), graph=graph([(.08, .9, "A"), (.5, .1, "B"), (.92, .9, "C")], [(0, 1, 2), (1, 2, 3), (0, 2, 9)], nodes, marks, height=110), **extra)


explain(
    "City With the Fewest Reachable Neighbours", "board", "quietest",
    plain="Count for each city how many others lie within a given distance. Which city has the fewest? On a tie, take the one with the largest number.",
    slow="For each pair of cities, search all routes between them. There are far too many routes.",
    idea="First compute the shortest way between ALL pairs, then count. For the distances: allow one more city as a stop at a time. For every pair ask whether passing through the new city is shorter. "
         "Three nested loops, one line inside. This is the Floyd-Warshall algorithm.",
    recipe=dict(graph="Cities, and two-way roads with lengths.", memory="A table with the shortest way known from every city to every other one.",
                step="Allow city k as a stop. For every pair (i, j): is i → k → j shorter than what is written there? Then replace it.",
                why="The shortest way through k consists of the best way to k and the best way from k. Both are in the table already.",
                answer="Count the entries up to the limit in each row. The smallest count wins, on a tie the later city."),
    time="O(cities³)", space="O(cities²)",
    legend={"now": "the pair, or the city in between", "a": "way to the middle", "b": "way from the middle", "good": "within the limit, or the best", "bad": "too far", "out": "a city to itself"},
    why=intro("How allowing one stop at a time finds every shortest way.",
              ("Three cities. The table starts with the direct roads: A to C takes 9.", tour([[0, 2, 9], [2, 0, 3], [9, 3, 0]], {(0, 2): "now", (2, 0): "now"}, {2: "now"})),
              ("Now allow B as a stop. A to B is 2, B to C is 3. Together 5, shorter than 9. Both numbers were in the table already, only one addition was needed.",
               tour([[0, 2, 5], [2, 0, 3], [5, 3, 0]], {(0, 1): "a", (1, 2): "b", (0, 2): "now", (2, 0): "now"}, {0: "a", 1: "b"}, {1: "now"}, now=("d", 0, 2)),
               ask("A to B is 2, B to C is 3, and the road from A to C is 9. What is the shortest way from A to C?", 5, (9, "Through B it is shorter."), (3, "That is only the second half."))),
              ("Do this with every city as the stop. Longer routes come by themselves: when a later city is allowed, the parts to and from it may already contain earlier stops.",
               tour([[0, 2, 5], [2, 0, 3], [5, 3, 0]], None, None, {0: "good", 1: "good", 2: "good"})),
              label="The key insight"),
    notes={"cpp": "10^9 means no way. Two of them still fit into an int, so the addition is safe.",
           "java": "1_000_000_000 means no way. Two of them still fit into an int, so the addition is safe.",
           "python": "inf + inf is inf, so unreachable cities need no special case."},
    blocks={
        "start": text("Only direct roads", "0 from a city to itself, the length for each road (in both directions), and infinity for the rest."),
        "middle": text("Allow one more stop", "k runs through all cities. After its turn, the table is right for all routes whose stops are 1 to k.",
                       None, "k must be the OUTER loop. With k inside, pairs would be finished before their parts are known."),
        "shorter": text("Is the way through k shorter?", "Checks every pair (i, j) and keeps the smaller number."),
        "count": text("Count and compare", "Counts the entries within the limit in each row, without the city itself. Not more than the best so far: this city takes the lead.",
                      "Using ≤ instead of < makes a later city win a tie, just as the task wants."),
        "done": text("The winner", "The last city with the smallest count."),
        "io": text("Read the input", "Reads the roads and the limit, and prints the city."),
    },
    frames={
        "start": forget(roads_start), "middle": road_middle, "shorter": road_shorter, "count": road_count,
        "done": lambda e: (f"City {e.result} has the fewest cities within {e.b.limit}: {e.b.fewest}." + (" On a tie the larger number wins." if memory["near"].count(e.b.fewest) > 1 else ""),
                           roads(e.b, nodes={e.result - 1: "good"}, counts=memory["near"], count_tones={e.result - 1: "good"}, answer=e.result)),
    },
    cases=[
        case("Example", "Cities 1 and 4 tie, so 4 wins.", 4, [(1, 2, 3), (2, 3, 1), (2, 4, 4), (3, 4, 1)], 4),
        case("Nobody near", "City 3 has no road. It has 0 cities in reach, and that is the fewest.", 3, [(1, 2, 2)], 10),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Min Cost to Connect All Points
# ═════════════════════════════════════════════════════════════════════════════

def away(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def cables(v, now=None, link=None, moved=(), **extra):
    ps, n = v.points, len(v.points)
    xs, ys = [x for x, _ in ps], [y for _, y in ps]
    wide, tall = max(1, max(xs) - min(xs)), max(1, max(ys) - min(ys))
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    near, tree = memory["near"], memory["tree"]
    marks = {}
    for k, (a, b) in enumerate(pairs):
        if link == (a, b):
            marks[k] = "now"
        elif (a, b) in tree:
            marks[k] = "good"
        elif near.get(b) == a and b in v.outside or near.get(a) == b and a in v.outside:
            marks[k] = "a" if (b if near.get(b) == a and b in v.outside else a) in moved else "out"
        else:
            marks[k] = "hide"
    inside = [i for i in range(n) if i not in v.outside]
    return board(grid("cost", [[f"{x},{y}" for x, y in ps], [v.cost[i] for i in range(n)]], "where each point is, and its cheapest link to the network", cols=range(n), heads=["x,y", "cost"],
                      tones={(1, i): "now" if i == now else "good" if i in inside else "a" if i in moved else None for i in range(n)}),
                 graph=graph([(.5 if len(set(xs)) == 1 else (x - min(xs)) / wide, .5 if len(set(ys)) == 1 else 1 - (y - min(ys)) / tall, i) for i, (x, y) in enumerate(ps)],
                             [(a, b, away(ps[a], ps[b])) for a, b in pairs], {i: "now" if i == now else "good" if i in inside else "a" if i in moved else None for i in range(n)}, marks, height=200 if n > 1 else 60), total=v.total, **extra)


def cable_pick(e):
    v = e.a
    if e.alone:
        return MERGE
    p, near = v.p, memory["near"]
    link = None
    if p in near:
        link = (min(p, near[p]), max(p, near[p]))
        memory["tree"].append(link)
    memory["cost"] = list(v.cost)
    if link is None:
        return "Start the network with point 0. That costs nothing. It does not matter where you start: in the end every point has to be connected.", cables(v, p)
    left = {q: v.cost[q] for q in e.b.outside}
    return (f"Which point outside is cheapest to connect? Point {p}, for {v.cost[p]} (from point {near[p]}). Take it: {e.b.total} + {v.cost[p]} = {v.total}.", cables(v, p, link),
            ask(f"The cheapest links to the points outside cost: {', '.join(f'point {q}: {c}' for q, c in left.items())}. Which point comes next?", f"point {p}",
                *[(f"point {q}", f"It costs {c}. Point {p} is cheaper.") for q, c in left.items() if c > v.cost[p]][:2]))


def cable_update(e):
    v = e.a
    if not e.alone and v.outside:
        return MERGE
    before, p = memory["cost"], v.p
    if not v.outside:
        return MERGE
    moved = [q for q in sorted(v.outside) if v.cost[q] < before[q]]
    for q in moved:
        memory["near"][q] = p
    if not moved:
        return f"Is any point outside closer to the new point {p} than to the rest of the network? No, all links stay as they are.", cables(v, p)
    if len(v.points) - len(v.outside) == 1:
        return f"The network is just point {p} so far. What would it cost to link the others to it? " + "; ".join(f"point {q}: {v.cost[q]}" for q in moved) + ".", cables(v, p, moved=moved)
    parts = [f"{q}: {v.cost[q]}" + (f" instead of {before[q]}" if before[q] < inf else "") for q in moved]
    return (f"Point {p} is part of the network now. Who is closer to it than to the rest? " + "; ".join(f"point {x}" for x in parts) + ".", cables(v, p, moved=moved))


def yard(marks, tones, **extra):
    return board(graph=graph([(.05, .5, "A"), (.3, .5, "B"), (.62, .1, "C"), (.95, .9, "D")], [(0, 1, 2), (0, 2, 6), (1, 2, 4), (1, 3, 9), (2, 3, 7), (0, 3, 11)], tones, {k: marks.get(k, "hide") for k in range(6)}, height=130), **extra)


explain(
    "Min Cost to Connect All Points", "board", "connect_all",
    plain="Connect all points with cables, as cheaply as possible. A cable costs the distance walked along streets: across plus up. Points may be connected through others.",
    slow="Trying every way to connect the points is hopeless: 10 points already allow 100 million different networks.",
    idea="Let one network grow. Start with any point. Again and again, connect the outside point that is cheapest to reach from anywhere in the network. Remember for each outside point its cheapest link, "
         "and only the new point can improve that. This is Prim's algorithm.",
    recipe=dict(graph="The points. Every two of them could be linked, for their distance.", memory="For each point outside: the price of its cheapest link to the network.",
                step="Take the cheapest point outside and pay for its link. Then check whether the others are closer to it.",
                why="The network must be linked to the outside somehow. The cheapest link that does it is never a mistake.",
                answer="The sum of all links that were taken."),
    time="O(points²)", space="O(points)",
    legend={"now": "the new point and its link", "a": "a link that got cheaper", "good": "in the network", "out": "cheapest link so far", "bad": "the dearer link"},
    why=intro("Why being greedy is right for once.",
              ("A and B are connected already. C and D are still outside. Sooner or later some cable must lead from {A, B} to the outside. These are the four candidates.",
               yard({0: "good", 1: "out", 2: "out", 3: "out", 5: "out"}, {0: "good", 1: "good"})),
              ("Take the cheapest one: B to C for 4. Could that be a mistake? Suppose somebody has a perfect network without it.",
               yard({0: "good", 1: "out", 2: "now", 3: "out", 5: "out"}, {0: "good", 1: "good", 2: "now"}),
               ask("Links to the outside cost: A–C 6, B–C 4, B–D 9, A–D 11. Which one do we take?", "B–C", ("A–C", "B–C reaches the same point for less."), ("B–D", "D may become cheaper later, through C."))),
              ("That network also has some cable to the outside, say A to C for 6. Swap it for B to C: everything is still connected, and it is cheaper. So it was not perfect. The cheapest link is always right.",
               yard({0: "good", 1: "bad", 2: "good"}, {0: "good", 1: "good", 2: "good"})),
              ("And after C is in, look again: D now costs only 7 from C instead of 9 from B. So the prices of those outside must be updated each time.",
               yard({0: "good", 2: "good", 4: "now", 3: "out"}, {0: "good", 1: "good", 2: "good", 3: "now"}, total="2 + 4 + 7 = 13")),
              label="The key insight"),
    notes={"cpp": "No heap is needed. Every point is linked with every other one, so a plain search over all points is faster here.",
           "java": "No heap is needed. Every point is linked with every other one, so a plain search over all points is faster here.",
           "python": "min with a key looks for the cheapest point. (cost, number) decides ties by the smaller number."},
    blocks={
        "start": text("Nothing is connected", "Point 0 can join for free. The price of all others is not known yet."),
        "pick": text("Take the cheapest point outside", "Its link is paid, and the point belongs to the network."),
        "update": text("Is the new point closer?", "For every point outside: is the distance to the new point smaller than its cheapest link so far?",
                       "All older points were compared before. Only the new one can bring an improvement.",
                       "Comparing with all points of the network each time would take 1000 times longer for 1000 points."),
        "done": text("Everything is connected", "The sum of all links is the smallest possible one."),
        "io": text("Read the input", "Reads the points and prints the cost."),
    },
    frames={
        "start": forget(lambda e: memory.update(near={}, tree=[]) or MERGE),
        "pick": cable_pick, "update": cable_update,
        "done": lambda e: (f"All points are connected. The cables cost {e.result} together." if len(e.b.points) > 1 else "There is only one point, so no cable is needed: 0.", cables(e.b, answer=e.result)),
    },
    cases=[
        case("Example", "Five points, four cables.", [(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]),
        case("A square", "Three sides are enough. The fourth would only close a circle.", [(0, 0), (0, 3), (3, 0), (3, 3)]),
        case("One point", "Nothing to connect.", [(4, 4)]),
    ])
