"""Intervals as bars over a number line, and what happens to them in sorted order."""
import heapq

from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory

INTERVAL = {"now": "looked at now", "a": "still to come", "good": "in the result", "bad": "removed", "out": "done"}


def span(pair):
    return f"{pair[0]}–{pair[1]}"


def ticks(*lists):
    return sorted({x for pairs in lists for pair in pairs for x in pair[:2]})


def bars(name, pairs, title, axis, tones=None, room=None, moves=None, at=None):
    """pairs: [(start, end)]; None leaves a line empty. room: how many lines there are."""
    rows = [list(p[:2]) if p else [None, None] for p in pairs]
    rows += [[None, None]] * ((room or len(rows)) - len(rows))
    return grid(name, rows, title, tones={(r, 0): t for r, t in (tones or {}).items()}, look="spans", axis=axis, at=at,
                moves={(r, 0): (f, 0) for r, f in (moves or {}).items()})


def order_of(before, after):
    """{place now: place before} for a list that has been sorted."""
    free, out = list(range(len(before))), {}
    for r, p in enumerate(after):
        k = next(k for k in free if tuple(before[k]) == tuple(p))
        free.remove(k)
        out[r] = k
    return out


# ═════════════════════════════════════════════════════════════════════════════
# Merge Intervals
# ═════════════════════════════════════════════════════════════════════════════

def join_view(pairs, i, out, tones=None, fresh=None, moves=None, **values):
    n = len(pairs)
    colours = {k: "out" if k < i else "now" if k == i else "a" for k in range(n)} if i is not None else {k: "a" for k in range(n)}
    colours.update(tones or {})
    return board(bars("in", pairs, memory["title"], memory["axis"], colours, moves=moves),
                 bars("out", out, "the result", memory["axis"], {k: "now" if k == fresh else "good" for k in range(len(out))}, n), **values)


def join_sort(e):
    if hasattr(e.b, "out") or not hasattr(e.a, "out"):
        return MERGE
    v, b = e.a, e.b
    memory.clear()
    memory.update(axis=ticks(v.intervals), title="the intervals, sorted by start", i=-1)
    after = join_view(v.intervals, None, [], moves=order_of(b.intervals, v.intervals))
    if [tuple(p) for p in v.intervals] == [tuple(p) for p in b.intervals]:
        return "Sort the intervals by their start. Here they are in order already. Now whatever overlaps stands next to each other.", after
    return "Sort the intervals by their start. Now whatever overlaps stands next to each other, and every interval has to be compared only with the last one of the result.", after


def join_join(e):
    v, b = e.a, e.b
    memory["i"] += 1
    if len(v.out) != len(b.out) or not v.out or not (b.out and v.start <= b.out[-1][1]):
        return MERGE
    old, new = b.out[-1], v.out[-1]
    pair = (v.start, v.end)
    how = "They touch" if v.start == old[1] else "They overlap"
    said = f"{span(pair)} begins at {v.start}, but the last one of the result goes up to {old[1]}. {how}, so they become one. " + (f"It now ends at {new[1]}." if new[1] > old[1] else f"{span(pair)} ends earlier, at {v.end}, so the end stays at {old[1]}.")
    return (said, join_view(v.intervals, memory["i"], v.out, fresh=len(v.out) - 1),
            ask(f"{span(old)} and {span(pair)} become one interval. Where does it end?", new[1], (min(old[1], v.end) if old[1] != v.end else v.start, "The later end counts."), (old[1] + v.end, "The ends are not added.")))


def join_new(e):
    v, b = e.a, e.b
    pair = (v.start, v.end)
    if not b.out:
        said = f"The first interval, {span(pair)}, goes into the result."
    else:
        said = f"{span(pair)} begins at {v.start}, after the end of the last one at {b.out[-1][1]}. There is a gap, so a new interval begins. Nothing that comes later can reach back to {span(b.out[-1])}."
    return said, join_view(v.intervals, memory["i"], v.out, fresh=len(v.out) - 1)


def join_done(e):
    n = len(e.b.intervals)
    return f"From {plural(n, 'interval')}, {plural(len(e.result), 'interval')} {'is' if len(e.result) == 1 else 'are'} left.", join_view(e.b.intervals, n, e.result, answer=", ".join(map(span, e.result)))


def lane(pairs, tones, title="the intervals", axis=None, **values):
    return board(bars("s", pairs, title, axis or ticks(pairs), tones), **values)


BUSY = [(8, 10), (1, 3), (9, 12), (2, 6)]

explain(
    "Merge Intervals", "board", "merge",
    plain="Several intervals on a number line. Join those that overlap or touch, until only separate ones are left.",
    slow="Comparing each interval with every other one, again and again: 5 billion pairs for 100,000 intervals.",
    idea="Sort by start. Then an interval can only overlap with what comes directly before it. So look at the last interval of the result: does the new one begin before it ends? Then join them. Otherwise there is a gap, and a new one begins.",
    recipe=dict(keep="The result so far. Only its last interval can still grow.", start="The intervals sorted by start.", step="Does it begin before the last one ends? Then move that end if needed. Otherwise add it as a new one.",
                why="All later intervals begin even later. So once there is a gap, nobody can fill it any more.", answer="The result, sorted by start."),
    time="O(n log n) for sorting", space="O(n)", legend=INTERVAL | {"good": "in the result"},
    why=intro("Sort first, then it is easy.",
              ("Four intervals in any order. Which of them overlap? Without order, you would have to compare each one with every other one.", lane(BUSY, {k: "a" for k in range(4)})),
              ("Now sorted by start. Whatever belongs together stands together: 1–3 with 2–6, and 8–10 with 9–12.", lane(sorted(BUSY), {0: "now", 1: "now", 2: "good", 3: "good"})),
              ("Between 6 and 8 there is a gap. All later intervals begin at 8 or after it. So nobody can fill it, and 1–6 is finished.", lane([(1, 6), (8, 12), None, None], {0: "good", 1: "good"}, axis=ticks(BUSY)),
               ask("Sorted by start: 2–9, 4–5, 7–11. What do they become?", "2–11", ("2–5 and 7–11", "2–9 reaches further than 4–5."), ("2–9 and 7–11", "7 lies before 9, so they overlap."))),
              label="The key insight"),
    notes={"cpp": "Pairs are compared by their first value, here the start.", "java": "The sorting looks only at the start. For equal starts, the order does not matter.", "python": "Tuples are compared by their first value, here the start."},
    blocks={
        "sort": text("Sort by start", "Then only neighbours can overlap."),
        "join": text("Does it overlap?", "It begins before the last one ends, or exactly there. So the last one may have to grow.", None, "Without max, a short interval inside a long one would cut the long one off."),
        "new": text("A gap", "The new interval stands on its own."),
        "done": text("The result", "Separate intervals, sorted by start."),
        "io": text("Read the input", "Reads the intervals and prints the result."),
    },
    frames={"sort": join_sort, "join": join_join, "new": join_new, "done": join_done},
    cases=[
        case("Example", "Two pairs overlap.", BUSY),
        case("One inside another", "The long one swallows the short ones.", [(1, 10), (2, 3), (4, 8), (12, 14)]),
        case("Touching", "One ends where the next one begins.", [(1, 4), (4, 5)]),
        case("Nothing to join", "Everybody stays alone.", [(5, 6), (1, 2)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Insert Interval
# ═════════════════════════════════════════════════════════════════════════════

def put_view(v, out, fresh=None, tones=None, show_new=True, **values):
    n = len(v.intervals)
    colours = {k: "out" if k < v.i else "a" for k in range(n)}
    colours.update(tones or {})
    return board(bars("in", v.intervals, "the intervals", memory["axis"], colours), bars("new", [(v.s, v.e)] if show_new else [None], "the new one", memory["axis"], {0: "now"} if show_new else {}),
                 bars("out", out, "the result", memory["axis"], {k: "now" if k == fresh else "good" for k in range(len(out))}, memory["room"]), **values)


def put_start(e):
    v = e.a
    memory.clear()
    apart = sum(b < v.s or a > v.e for a, b in v.intervals)
    memory.update(axis=ticks(v.intervals, [(v.s, v.e)]), room=apart + 1, new=(v.s, v.e))
    return f"The intervals are sorted and separate. The new one is {v.s}–{v.e}. One walk is enough: first those before it, then those it touches, then the rest.", put_view(v, [])


def put_before(e):
    v, b = e.a, e.b
    if v.i == b.i:
        return MERGE
    pair = v.intervals[b.i]
    return f"{span(pair)} ends at {pair[1]}, before the new one begins at {v.s}. It is not affected, so it goes into the result as it is.", put_view(v, v.out, len(v.out) - 1, {b.i: "now"})


def put_join(e):
    v, b = e.a, e.b
    if v.i == b.i:
        return MERGE
    pair = v.intervals[b.i]
    touch = pair[1] == b.s or pair[0] == b.e
    return ((f"{span(pair)} {'touches' if touch else 'overlaps with'} the new one, {b.s}–{b.e}. So they become one, from the earlier start to the later end: {v.s}–{v.e}." if (v.s, v.e) != (b.s, b.e) else f"{span(pair)} lies completely inside the new one, {b.s}–{b.e}. It is swallowed, and nothing else changes."), put_view(v, v.out, None, {b.i: "bad"}),
            ask(f"The new one is {b.s}–{b.e} and meets {span(pair)}. What do they become?", f"{v.s}–{v.e}", (f"{max(b.s, pair[0])}–{min(b.e, pair[1])}", "That is only the part both have in common."), (f"{b.s}–{pair[1]}" if (b.s, pair[1]) != (v.s, v.e) else f"{pair[0]}–{b.e}", "Take the earlier start and the later end.")))


def put_place(e):
    v = e.a
    n = len(v.intervals)
    said = f"The next one, {span(v.intervals[v.i])}, begins at {v.intervals[v.i][0]}, after {v.e}. " if v.i < n else "No interval is left that could touch it. "
    return said + f"So {v.s}–{v.e} has its final size and goes into the result.", put_view(v, v.out, len(v.out) - 1)


def put_after(e):
    v, b = e.a, e.b
    if v.i == b.i:
        return MERGE
    pair = v.intervals[b.i]
    return f"{span(pair)} comes after the new one, so it is not affected either. Take it over.", put_view(v, v.out, len(v.out) - 1, {b.i: "now"}, False)


def put_done(e):
    return f"Finished in one walk: {plural(len(e.result), 'interval')}, sorted and separate again.", put_view(e.b, e.result, None, None, False, answer=", ".join(map(span, e.result)))


ROW = [(1, 2), (3, 5), (6, 7), (8, 10), (12, 14)]


def three(tones, new, **values):
    return board(bars("s", ROW, "the intervals", ticks(ROW), tones), bars("n", [new], "the new one", ticks(ROW), {0: "now"}), **values)


explain(
    "Insert Interval", "board", "insert",
    plain="The intervals are sorted and do not touch. A new one comes in. Join what has to be joined.",
    slow="Adding it, sorting everything and merging works, but sorting is not needed: everything is in order already.",
    idea="The new interval divides the others into three groups: those that end before it, those that meet it, and those that begin after it. The first and the last group stay as they are. Only the group in the middle melts together with the new one.",
    recipe=dict(keep="The new interval, which may grow, and the result.", start="The first interval of the list.", step="Take over all that end before it. Let it swallow all that meet it. Add it, and take over the rest.",
                why="The list is sorted, so the three groups stand one after the other.", answer="The result."),
    time="O(n)", space="O(n)", legend={"now": "taken over or changed now", "a": "still to come", "bad": "swallowed by the new one", "good": "in the result", "out": "done"},
    why=intro("Before, middle, after.",
              ("A new interval 4–8 comes in. What happens to the others?", three({}, (4, 8))),
              ("1–2 ends before it. 12–14 begins after it. Both stay as they are. The three in the middle meet it.", three({0: "good", 4: "good", 1: "bad", 2: "bad", 3: "bad"}, (4, 8))),
              ("Together they reach from the smallest start, 3, to the largest end, 10. That is all there is to do.", three({0: "good", 4: "good", 1: "bad", 2: "bad", 3: "bad"}, (3, 10)),
               ask("When does an interval lie completely before the new one 4–8?", "if it ends before 4", ("if it begins before 4", "3–5 begins before 4, but reaches into it."), ("if it ends before 8", "6–7 ends before 8, but lies inside."))),
              label="The key insight"),
    notes={"cpp": "s and e are copies, so they can be changed without any effect outside.", "java": "s and e are copies, so they can be changed without any effect outside.", "python": "s and e are only names here. Changing them has no effect outside."},
    blocks={
        "start": text("Begin on the left", "The result is empty."),
        "before": text("Those before it", "They end before the new one begins."),
        "join": text("Those that meet it", "The new one takes the earlier start and the later end.", "An interval that ends exactly where the new one begins meets it, too."),
        "place": text("Put it in", "Nothing else can change it now."),
        "after": text("Those after it", "They begin after its end."),
        "done": text("The result", "Sorted and separate, without sorting."),
        "io": text("Read the input", "Reads the intervals and the new one."),
    },
    frames={"start": put_start, "before": put_before, "join": put_join, "place": put_place, "after": put_after, "done": put_done},
    cases=[
        case("Example", "Three intervals are swallowed.", ROW, 4, 8),
        case("Into a gap", "It meets nobody.", [(1, 2), (8, 9)], 4, 5),
        case("Touching on both sides", "It closes the gap exactly.", [(1, 3), (6, 9)], 3, 6),
        case("At the very front", "All others come after it.", [(5, 6)], 1, 2),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Non-overlapping Intervals
# ═════════════════════════════════════════════════════════════════════════════

def pick_view(pairs, i, tones, busy=None, moves=None, **values):
    n = len(pairs)
    colours = {k: "a" for k in range(n)}
    colours.update(tones)
    if i is not None:
        colours[i] = "now"
    return board(bars("in", pairs, "the intervals, sorted by end", memory["axis"], colours, moves=moves, at=busy if busy is not None and busy >= 0 else None), **values)


def pick_sort(e):
    if hasattr(e.b, "busy") or not hasattr(e.a, "busy"):
        return MERGE
    v, b = e.a, e.b
    memory.clear()
    memory.update(axis=ticks(v.intervals), i=-1, tones={})
    return "Instead of asking whom to remove, ask whom to KEEP: as many as possible. Sort by END: the one that ends first leaves the most room for the others.", pick_view(v.intervals, None, {}, moves=order_of(b.intervals, v.intervals), removed=0)


def pick_keep(e):
    v, b = e.a, e.b
    memory["i"] += 1
    i = memory["i"]
    if v.start < b.busy:
        return MERGE
    pair = (v.start, v.end)
    memory["tones"][i] = "good"
    said = f"{span(pair)} ends first of all, so keep it. Up to {v.end}, the line is occupied (yellow)." if b.busy < 0 else f"{span(pair)} begins at {v.start}, and the line is free from {b.busy} on. So keep it. Now the line is occupied up to {v.end}."
    return said, pick_view(v.intervals, None, {**memory["tones"], i: "good"}, v.busy, removed=v.removed)


def pick_remove(e):
    v = e.a
    i = memory["i"]
    pair = (v.start, v.end)
    shown = pick_view(v.intervals, None, {**memory["tones"], i: "bad"}, v.busy, removed=v.removed)
    memory["tones"][i] = "bad"
    kept = next(v.intervals[k] for k in range(i - 1, -1, -1) if memory["tones"][k] == "good")
    return (f"{span(pair)} begins at {v.start}, but the line is occupied up to {v.busy}. One of the two must go: this one, because {span(kept)} ends " + ("earlier" if kept[1] < v.end else "just as early") + ". That is removal number " + f"{v.removed}.", shown,
            ask(f"{span(kept)} is kept and {span(pair)} overlaps with it. Which one should go?", span(pair) if tuple(kept) != pair else "the new one", *([(span(kept), "It ends no later, so it leaves more room for the rest.")] if tuple(kept) != pair else [("both of them", "One of them can stay.")])))


def pick_done(e):
    n = len(e.b.intervals)
    return f"{plural(n - e.result, 'interval')} can stay, so {plural(e.result, 'interval') + ' must' if e.result else 'nothing has to'} be removed.", pick_view(e.b.intervals, None, memory["tones"], None, answer=e.result)


HALLS = [(1, 8), (2, 3), (3, 5), (4, 7), (6, 9)]

explain(
    "Non-overlapping Intervals", "board", "fewest_removals",
    plain="Some intervals overlap. How few must be removed so that no two of them overlap? Touching is allowed.",
    slow="Trying every selection: 100 intervals already have more than 10^30.",
    idea="Turn the question around: how many can stay? Always keep the interval that ENDS first. It leaves the most room for all others. Remove everything that overlaps with it, then go on with the next one.",
    recipe=dict(keep="The end of the last interval that was kept.", start="The intervals sorted by end.", step="Does it begin after that end, or exactly there? Then keep it. Otherwise remove it.",
                why="Take any best selection and swap its first interval for the one that ends first. It still fits, because that one ends no later. So this choice is never wrong.", answer="The number of removed intervals."),
    time="O(n log n) for sorting", space="O(1) besides sorting", legend={"now": "looked at now", "a": "still to come", "good": "kept", "bad": "removed"},
    why=intro("Whoever ends first stays.",
              ("Think of a hall and of events that want it. How many can take place? The first idea: always take the one that BEGINS first. That is 1–8, and it blocks almost everything.", lane(HALLS, {0: "good", **{k: "bad" for k in range(1, 5)}}, kept=1)),
              ("Better: take the one that ENDS first, 2–3. Then the hall is free again as early as possible.", lane(HALLS, {1: "good", 0: "bad"}, kept="1 so far")),
              ("Then 3–5, which ends first of the rest that fit, and then 6–9. Three events, two are cancelled.", lane(HALLS, {1: "good", 2: "good", 4: "good", 0: "bad", 3: "bad"}, kept=3),
               ask("Which one should you take first: 0–10, 4–5 or 3–6?", "4–5", ("0–10", "It begins first, but blocks the hall until 10."), ("3–6", "It ends later than 4–5."))),
              label="The key insight"),
    notes={"cpp": "The comparison looks at the end, second, not at the start.", "java": "The comparison looks at the end, [1], not at the start.", "python": "key tells sort to look at the end, not at the start."},
    blocks={
        "sort": text("Sort by end", "The one that ends first leaves the most room."),
        "keep": text("Is there room?", "It begins when the last one has ended, or later. So keep it."),
        "remove": text("No room", "It overlaps with the last one kept, and ends no earlier. So it goes."),
        "done": text("Count the removed ones", "All others can stay."),
        "io": text("Read the input", "Reads the intervals."),
    },
    frames={"sort": pick_sort, "keep": pick_keep, "remove": pick_remove, "done": pick_done},
    cases=[
        case("Example", "One of the four must go.", [(1, 2), (2, 3), (3, 4), (1, 3)]),
        case("The long one", "It begins first, but it is in everybody's way.", HALLS),
        case("Three times the same", "Only one of them can stay.", [(1, 2), (1, 2), (1, 2)]),
        case("Touching", "One ends where the next one begins: allowed.", [(4, 6), (1, 4)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Meeting Rooms II
# ═════════════════════════════════════════════════════════════════════════════

def room_view(e, k, tones=None, at=None, **values):
    """k: how many meetings have begun."""
    pairs, starts, ends = memory["pairs"], e.starts, e.ends
    n = len(pairs)
    now = starts[k - 1] if k else -1
    colours = {}
    for r, (s, z) in enumerate(pairs):
        colours[r] = "a" if r >= k else "out" if z <= now else "good"
    if k:
        colours[k - 1] = "now"
    colours.update(tones or {})
    first = e.first
    return board(bars("in", pairs, "the meetings, sorted by start", memory["axis"], colours, at=at),
                 grid("two", [starts, ends], "all starts and all ends, each sorted", heads=["starts", "ends"],
                      tones={**{(0, c): "out" for c in range(k)}, **({(0, k - 1): "now"} if k else {}), **{(1, c): "out" for c in range(first)}, **({(1, first): "c"} if first < n else {})}), **values)


def room_sort(e):
    if hasattr(e.b, "rooms") or not hasattr(e.a, "rooms"):
        return MERGE
    v = e.a
    pairs = sorted(v.meetings)
    memory.clear()
    memory.update(axis=ticks(pairs), pairs=pairs, k=0)
    return "Sort all starts and all ends separately. Which end belongs to which start does not matter: a free room is a free room. Orange marks the end that comes next.", room_view(v, 0, rooms=0)


def room_reuse(e):
    v, b = e.a, e.b
    memory["k"] += 1
    k = memory["k"]
    if v.first == b.first:
        return MERGE
    return (f"At {v.start} the next meeting begins. The earliest end is {v.ends[b.first]}, so {'at the same moment' if v.ends[b.first] == v.start else 'by then'} a room has become free. Use it again: still {plural(v.rooms, 'room')}.", room_view(v, k, at=v.start, rooms=v.rooms),
            ask(f"A meeting begins at {v.start}. The earliest end not used yet is {v.ends[b.first]}. What do we need?", "a room that is free again", ("a new room", f"The meeting that ended at {v.ends[b.first]} has left its room.")))


def room_open(e):
    v = e.a
    k = memory["k"]
    running = sum(z > v.start for _, z in memory["pairs"][:k])
    if k == 1:
        said = f"At {v.start} the first meeting begins. No meeting has ended yet, so open a room: 1 room."
    else:
        said = f"At {v.start} the next meeting begins. But the earliest end is {v.ends[v.first]}, so nobody has left yet. {plural(running, 'meeting')} at the same time: open another room. Now {v.rooms} rooms."
    return (said, room_view(v, k, at=v.start, rooms=v.rooms),
            ask(f"A meeting begins at {v.start}. The earliest end not used yet is {v.ends[v.first]}. What do we need?", "a new room", ("a room that is free again", f"Up to {v.ends[v.first]}, all rooms are occupied.")) if k > 1 else None)


def room_done(e):
    v = e.b
    return f"All meetings take place, and {plural(e.result, 'room')} {'is' if e.result == 1 else 'are'} enough.", room_view(v, len(memory["pairs"]), {r: "good" for r in range(len(memory["pairs"]))}, answer=e.result)


DAY = [(0, 30), (5, 10), (15, 20)]

explain(
    "Meeting Rooms II", "board", "fewest_rooms",
    plain="Each meeting needs a room from its start to its end. How few rooms are enough?",
    slow="Asking at every moment how many meetings are running: there are a billion moments.",
    idea="Let the meetings begin one after the other. At each start ask only one question: has any meeting ended by now? Then its room is free again. If not, open a new one. To answer, only the earliest end matters, so sort all ends as well.",
    recipe=dict(keep="The number of rooms, and which end comes next.", start="All starts sorted, all ends sorted.", step="A meeting begins. Is the earliest end not later than this start? Use that room and go on to the next end. Otherwise open a room.",
                why="A new room is opened only when all others are occupied at that very moment. So that many are really needed.", answer="The number of rooms opened."),
    time="O(n log n) for sorting", space="O(n)", legend={"now": "begins now", "a": "still to come", "good": "running", "out": "over", "c": "the next end"},
    why=intro("How many at the same time?",
              ("Three meetings. The long one, 0–30, runs all the time. The two short ones do not overlap with each other.", lane(DAY, {k: "a" for k in range(3)}, "the meetings")),
              ("At 5 a second meeting begins while the first one is still running. Two at the same time, so two rooms.", board(bars("s", DAY, "the meetings", ticks(DAY), {0: "good", 1: "now", 2: "a"}, at=5), rooms=2)),
              ("At 15 the third one begins. The one from 5 ended at 10, so its room is free. WHICH meeting has ended does not matter, only THAT one has.", board(bars("s", DAY, "the meetings", ticks(DAY), {0: "good", 1: "out", 2: "now"}, at=15), rooms=2),
               ask("A meeting ends at 10 and another one begins at 10. Do they need two rooms?", "no", ("yes", "The end does not count as occupied any more."))),
              label="The key insight"),
    notes={"cpp": "first can never go past the last end: that many meetings have not even begun.", "java": "first can never go past the last end: that many meetings have not even begun.", "python": "first can never go past the last end: that many meetings have not even begun."},
    blocks={
        "sort": text("Sort starts and ends", "Separately. We only need to know how many have ended, not which."),
        "reuse": text("Is a room free?", "The earliest end is not later than this start. So one meeting is over, and its room can be used."),
        "open": text("Open a new room", "All meetings that have begun are still running."),
        "done": text("The number of rooms", "Rooms are never closed, so this is the largest number ever needed."),
        "io": text("Read the input", "Reads the meetings."),
    },
    frames={"sort": room_sort, "reuse": room_reuse, "open": room_open, "done": room_done},
    cases=[
        case("Example", "One long meeting and two short ones.", DAY),
        case("One after the other", "Each begins exactly when another one ends.", [(7, 10), (2, 4), (4, 7)]),
        case("All at once", "Everybody needs a room of their own.", [(1, 5), (2, 6), (3, 7), (6, 8)]),
        case("One meeting", "One room.", [(3, 4)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# The Skyline Problem
# ═════════════════════════════════════════════════════════════════════════════

def city_view(buildings, x, open_, out, tones=None, height=None, **values):
    """open_: [(height, right)], the tallest first."""
    colours = {}
    for r, (left, right, h) in enumerate(buildings):
        colours[r] = "a" if x is None or left > x else "out" if right <= x else "good" if height == h and (h, right) == (open_[0] if open_ else None) else "now"
    colours.update(tones or {})
    room = memory["room"]
    shown = [f"{h}/{r}" for h, r in open_]
    points = memory["points"]
    lines = -(-points // 6)
    cells = [f"{a} {b}" for a, b in out] + [None] * (6 * lines - len(out))
    return board(grid("city", [list(b) for b in buildings], "the buildings from left to right", tones={(r, 0): t for r, t in colours.items()}, look="city", axis=memory["axis"], at=x, path=[list(p) for p in out] if out else None),
                 grid("open", shown + [None] * (room - len(shown)), "open buildings, the tallest first: height/right edge", tones={0: "good"} if shown and height is not None else {}),
                 grid("out", [cells[6 * k:6 * k + 6] for k in range(lines)], "the key points: x height", tones={((len(out) - 1) // 6, (len(out) - 1) % 6): "good"} if out and height is not None and values.pop("fresh", False) else {}), **{k: v for k, v in values.items() if k != "fresh"})


def standing(v):
    return sorted(((-h, r) for h, r in v.open_), key=lambda t: (-t[0], -t[1]))


def city_sort(e):
    if hasattr(e.b, "before") or not hasattr(e.a, "before"):
        return MERGE
    v = e.a
    memory.clear()
    # How many are open at most, and how many key points there will be: only for the size of the picture.
    heap, most, start, points, before = [], 1, 0, 0, 0
    for x in v.edges:
        while start < len(v.buildings) and v.buildings[start][0] <= x:
            heapq.heappush(heap, (-v.buildings[start][2], v.buildings[start][1]))
            start += 1
        most = max(most, len(heap))
        while heap and heap[0][1] <= x:
            heapq.heappop(heap)
        now = -heap[0][0] if heap else 0
        points += now != before
        before = now
    memory.update(axis=sorted(set(v.edges)), room=most, points=points)
    return "The outline can change only where a building begins or ends. So let a line move over these edges, from left to right, and ask at each one: how tall is the tallest building here?", city_view(v.buildings, None, [], [])


def city_begin(e):
    v, b = e.a, e.b
    if v.start == b.start:
        return MERGE
    left, right, h = v.buildings[b.start]
    return f"At {v.x} a building begins: height {h}, up to {right}. It goes on the list of open buildings.", city_view(v.buildings, v.x, standing(v), v.out, {b.start: "now"})


def city_over(e):
    v, b = e.a, e.b
    if len(v.open_) == len(b.open_):
        return MERGE
    h, right = -b.open_[0][0], b.open_[0][1]
    return f"The tallest building on the list, height {h}, ended at {right}. The line stands at {v.x}, so cross it off.", city_view(v.buildings, v.x, standing(v), v.out)


def city_report(e):
    v = e.a
    rest = [r for h, r in standing(v)[1:] if r <= v.x]
    lazy = " (A lower one has ended, too. It stays on the list until it gets to the top, where it would matter.)" if rest else ""
    twice = memory.get("x") == v.x
    memory["x"] = v.x
    if twice:
        return MERGE
    if len(v.out) == len(e.b.out):
        return (f"The tallest open building at {v.x} is still {v.height} high. " if v.height else f"At {v.x} nothing is open. ") + "The outline does not change, so there is no key point." + lazy, city_view(v.buildings, v.x, standing(v), v.out, None, v.height)
    old = e.b.before
    said = f"At {v.x} no building is open any more, so the outline falls to the ground: key point {v.x} 0." if not v.height else f"The tallest open building at {v.x} is {v.height} high, before it was {old}. The outline {'rises' if v.height > old else 'falls'}: key point {v.x} {v.height}."
    others = [h for h, _ in standing(v)[1:] if h != v.height]
    return (said + lazy, city_view(v.buildings, v.x, standing(v), v.out, None, v.height, fresh=True),
            ask(f"Open buildings at {v.x}: heights {', '.join(str(h) for h, _ in standing(v))}. The outline was {old} high. How high is it now?", v.height, (others[0], "The tallest one hides the lower ones."), (v.height + others[0], "The buildings stand side by side, not on top of each other.")) if others else None)


def city_done(e):
    v = e.b
    return f"The line has passed the last edge. The outline has {plural(len(e.result), 'key point')}.", city_view(v.buildings, max(memory["axis"]), [], e.result, answer=", ".join(f"{a} {b}" for a, b in e.result))


TOWN = [(2, 9, 10), (3, 7, 15), (5, 12, 12), (15, 20, 10), (19, 24, 8)]
SMALL = [(1, 6, 4), (3, 5, 7), (4, 9, 3)]


def town(tones=None, at=None, path=None, **values):
    return board(grid("city", [list(b) for b in SMALL], "three buildings", tones={(r, 0): t for r, t in (tones or {}).items()}, look="city", axis=ticks(SMALL), at=at, path=path), **values)


explain(
    "The Skyline Problem", "board", "skyline",
    plain="Buildings stand side by side and partly in front of each other. What does their outline against the sky look like?",
    slow="Asking for each place on the ground how tall the tallest building is: there are a billion places.",
    idea="The outline can change only at the edges of buildings. Move a line over the edges from left to right and keep a list of the buildings it touches. The tallest one gives the height of the outline. Whenever that height changes, note a key point.",
    recipe=dict(keep="A heap with the open buildings, the tallest on top.", start="The buildings sorted by left edge, and all edges sorted.", step="Add the buildings that begin here. Take off the top while it has ended. Has the height of the top changed? Then note a key point.",
                why="Between two edges nothing begins and nothing ends. So the height is the same there.", answer="The key points from left to right."),
    time="O(n log n)", space="O(n)", legend={"a": "still to come", "now": "open", "good": "the tallest", "out": "ended"},
    why=intro("Only the edges matter.",
              ("Three buildings, one in front of the other. We look for the outline, as if they were one dark shape.", town({0: "a", 1: "a", 2: "a"})),
              ("A line moves from left to right. At 4 it touches three buildings, 4, 7 and 3 high. The tallest one, 7, gives the outline.", town({0: "now", 1: "good", 2: "now"}, 4, [(1, 4), (3, 7)])),
              ("At 5 the tall one ends. The next tallest that is still open, 4, takes over. That is a key point: 5 4.", town({0: "good", 1: "out", 2: "now"}, 5, [(1, 4), (3, 7), (5, 4)]),
               ask("At 6 the building with height 4 ends. Only the one with height 3 is still open. What is the key point?", "6 3", ("6 0", "One building is still open."), ("6 4", "That one has just ended."))),
              ("We need the tallest again and again, and buildings come and go. A heap is made for that: the tallest is always on top.", town({0: "out", 1: "out", 2: "out"}, 9, [(1, 4), (3, 7), (5, 4), (6, 3), (9, 0)])),
              label="The key insight"),
    notes={"cpp": "A building that has ended may stay in the heap for a while. It does no harm until it gets to the top.", "java": "A building that has ended may stay in the heap for a while. It does no harm until it gets to the top.", "python": "A building that has ended may stay in the heap for a while. It does no harm until it gets to the top."},
    blocks={
        "sort": text("Sort buildings and edges", "The line stops at each left and each right edge."),
        "begin": text("Which buildings begin here?", "They go into the heap with their height and their right edge."),
        "over": text("Has the tallest one ended?", "Then take it off, until the top is a building that still stands here.", None, "Without this, a tall building would never disappear from the outline."),
        "report": text("Has the height changed?", "The top of the heap gives the height, 0 if the heap is empty. A change is a key point."),
        "done": text("The outline", "All key points from left to right."),
        "io": text("Read the input", "Reads the buildings and prints the key points."),
    },
    frames={"sort": city_sort, "begin": city_begin, "over": city_over, "report": city_report, "done": city_done},
    cases=[
        case("Example", "Two groups of buildings with a gap in between.", TOWN),
        case("Hidden behind", "The low building is never seen.", [(1, 8, 6), (3, 5, 4)]),
        case("Same height, side by side", "No key point where they meet.", [(1, 3, 5), (3, 6, 5)]),
        case("One building", "Up and down again.", [(2, 5, 3)]),
    ])
