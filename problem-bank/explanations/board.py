"""Pictures for dynamic programming: tables, a graph or tree above them, arrows and a formula.

A step's picture is board(grid(...), grid(...), links=[...], formula="...", now=(...)). What never
changes during a case (titles, headings, positions) is moved into the case's layout by the engine.

Tones: now = the box being filled, a / b / c = the boxes it reads, good = on the best path or the
answer, base = known from the start, bad = refused, out = no longer of interest,
wall = a cell nobody can enter.
"""
from functools import lru_cache

TONES = {"now", "a", "b", "c", "good", "bad", "base", "out", "hide", "wall"}
INF = float("inf")


def show(value):
    """How a value is written in a box: None is an empty box, booleans are T and F."""
    if value is None:
        return ""
    if value is True or value is False:
        return "T" if value else "F"
    if isinstance(value, (int, float)) and abs(value) >= 10 ** 9:
        return "∞" if value > 0 else "-∞"
    return value


def grid(name, rows, title=None, cols=None, heads=None, tones=None, look="cells", moves=None, area=None, axis=None, at=None, path=None, wide=None):
    """rows: a list of rows, or one flat row. NO in a row leaves that place without a box.
    cols / heads: headings of the columns / rows. look: cells, bars, stairs, house, round, marks (words without boxes), sudoku (with lines around the 3 x 3 boxes),
    spans (each row [start, end] is a bar over a number line) or city (each row [left, right, height] is a building).
    moves: {place: the place it comes from}, for boxes that glide there at the start of the step.
    area: (first column, last column, height), a rectangle drawn over bars.
    axis: the numbers written on the number line of spans and city. at: a dashed line stands there. path: [(x, height)], the outline of a city.
    wide: {(row, column): number of columns} for boxes that reach over several columns. The places they cover hold NO."""
    if not rows or not isinstance(rows[0], (list, tuple)):
        rows = [rows]
    tones = {(k if isinstance(k, tuple) else (0, k)): t for k, t in (tones or {}).items() if t}
    two = lambda k: k if isinstance(k, tuple) else (0, k)
    moves = {two(k): two(v) for k, v in (moves or {}).items() if two(k) != two(v)}
    return dict(id=name, rows=[[v if v is NO else show(v) for v in row] for row in rows], title=title,
                cols=None if cols is None else [str(c) for c in cols],
                heads=None if heads is None else [str(h) for h in heads], tones=tones, look=look, moves=moves, area=area,
                axis=None if axis is None else list(axis), at=at, path=None if path is None else [list(p) for p in path], wide=dict(wide or {}))


def marks(width, places, before=None, tones=None, name="marks", rows=None):
    """Names under the boxes of the grid above, one line for each name. places: {name: column}; None or a column outside
    leaves it out. before: the places one step earlier; a name glides over from there. rows: the names of all lines."""
    rows = list(rows or places)
    inside = lambda c: c is not None and 0 <= c < width
    cells = [[key if places.get(key) == c else None for c in range(width)] for key in rows]
    moves = {(r, places[key]): (r, before[key]) for r, key in enumerate(rows)
             if before and inside(places.get(key)) and inside(before.get(key))}
    return grid(name, cells, look="marks", moves=moves,
                tones={(r, places[key]): (tones or {}).get(key) for r, key in enumerate(rows) if inside(places.get(key))})


class No:
    pass


NO = No()


def graph(nodes, edges, tones=None, edge_tones=None, subs=None, height=None, directed=None, at=None, labels=None):
    """nodes: [(x, y, label)] with x and y from 0 to 1. edges: [(from, to, label)]. subs: text under a node.
    directed: "all" draws an arrow head on every edge, "used" only on those with a tone.
    at: {node: (x, y)} and labels: {node: text} for this step only; the client lets the nodes glide to their places."""
    return dict(nodes=[[round(x, 3), round(y, 3), str(label)] for x, y, label in nodes],
                edges=[[a, b, "" if label is None else str(label)] for a, b, label in edges],
                tones=dict(tones or {}), edgeTones=dict(edge_tones or {}), subs=dict(subs or {}), height=height or 150, directed=directed,
                at={i: [round(x, 3), round(y, 3)] for i, (x, y) in (at or {}).items()}, labels={i: str(t) for i, t in (labels or {}).items()})


def chain(nodes, links, tones=None, subs=None, at=None, labels=None, height=150, slots=8, lines=1, directed="all"):
    """A linked list. nodes: [(x, y, label)]. links: {(from, to): tone or None}, which may differ from step to step.
    slots: how many nodes fit side by side. lines: how many lines of names stand under a node."""
    subs = {i: str(t) for i, t in (subs or {}).items()}
    return {**graph(nodes, [], tones, None, subs, height, directed, at, labels), "links": dict(links), "chain": dict(slots=slots, lines=lines)}


def formula(text):
    """"dp[4]@now = 3@a + 2@b" -> [["dp[4]", "now"], [" = ", ""], ...]. ~ stands for a space inside a word."""
    out = []
    for word in text.split():
        word, _, tone = word.rpartition("@") if "@" in word else (word, "", "")
        assert not tone or tone in TONES, text
        word = word.replace("~", " ")
        if tone:
            out.append([word, tone])
        elif out and not out[-1][1]:
            out[-1][0] += word + " "
        else:
            out.append([(" " if out else "") + word + " ", ""])
    return out


def board(*grids, links=(), formula=None, now=None, graph=None, out=None, **values):
    """links: [(from, to, tone)], where a place is (grid name, row, column) or (grid name, column).
    now: the place being filled; the quiz hides its value."""
    def place(p):
        return [p[0], 0, p[1]] if len(p) == 2 else list(p)
    state = dict(cells=[], pointers={}, values={k.replace("_", " "): show(v) for k, v in values.items()},
                 board=dict(grids=list(grids), links=[[place(a), place(b), t] for a, b, t in links]))
    if now:
        state["board"]["now"] = place(now)
    if graph:
        state["board"]["graph"] = graph
    if formula:
        state["formula"] = globals()["formula"](formula)
    if out is not None:
        state["out"] = out
    return state


def ask(question, right, *wrong, why=None):
    """A question to answer before the step is shown. wrong: (answer, the mistake behind it)."""
    options, seen = [[str(show(right)), why or ""]], {str(show(right))}
    for answer, mistake in wrong:
        answer = str(show(answer))
        if answer not in seen:
            seen.add(answer)
            options.append([answer, mistake])
    if len(options) < 2:
        return None
    first = options[0]
    number = all(o[0].lstrip("-").isdigit() for o in options)
    options = sorted(options[:4], key=(lambda o: int(o[0])) if number else (lambda o: o[0]))
    return dict(q=question, options=options, right=options.index(first))


def line_up(name, title, items, size, tones=None):
    """A queue, stack or list as a row of fixed length: what does not fit is counted in the last box."""
    items = [None if i is None else str(i) for i in items]
    if len(items) > size:
        items = items[:size - 1] + [f"+{len(items) - size + 1}"]
    return grid(name, items + [None] * (size - len(items)), title, tones=tones)


# ── "Why DP?": the plain recursion, drawn as a tree ──────────────────────────

def why_tree(root, kids, label, name, start, repeated=None, big=None, depth=9, boxes="boxes", end=None):
    """A case that shows how often plain recursion asks the same question.

    root: the first question, any hashable value. kids(q): the smaller questions it needs.
    label(q): the text in its circle. name(q): how a caption calls it.
    big: (question, its name): how many calls a large input would take. The counts are computed.
    """
    nodes, edges, state_of = [], [], []

    def grow(q, level, parent):
        me = len(nodes)
        nodes.append([level, None])
        state_of.append(q)
        if parent is not None:
            edges.append((parent, me, None))
        below = [grow(k, level + 1, me) for k in (kids(q) if level < depth else [])]
        nodes[me][1] = sum(nodes[b][1] for b in (below[0], below[-1])) / 2 if below else grow.leaf
        if not below:
            grow.leaf += 1
        return me

    grow.leaf = 0
    grow(root, 0, None)
    assert len(nodes) <= 34 and grow.leaf <= 14, f"why_tree: {len(nodes)} nodes, {grow.leaf} leaves"
    levels = max(level for level, _ in nodes)
    spread = max(1, grow.leaf - 1)
    placed = [(x / spread if grow.leaf > 1 else .5, level / max(1, levels), label(q))
              for (level, x), q in zip(nodes, state_of)]

    def counts(top):
        import sys
        sys.setrecursionlimit(20000)
        calls = lru_cache(None)(lambda q: 1 + sum(calls(k) for k in kids(q)))
        return calls(top), calls.cache_info().currsize

    total, different = counts(root)
    # A question with work below it makes the point better than one that is answered at once.
    twice = [q for q in set(state_of) if state_of.count(q) > 1]
    assert twice, "why_tree: nothing is asked twice; choose a larger example"
    often = max(twice, key=lambda q: (len(kids(q)) > 0, state_of.count(q), len(kids(q)), str(q)))
    times = state_of.count(often)

    def draw(tones, **values):
        edge_tones = {i: "hide" for i, (_, b, _) in enumerate(edges) if tones.get(b) == "hide"}
        return board(graph=graph(placed, edges, tones, edge_tones, height=46 + 38 * levels), **values)

    def upto(level):
        return {i: "hide" if l > level else "now" if l == level else "" for i, (l, _) in enumerate(nodes)}

    steps = [(start, draw(upto(0), questions_asked=1))]
    for level in range(1, levels + 1):
        so_far = sum(l <= level for l, _ in nodes)
        said = (f"To answer that, it asks {len(kids(root))} smaller question{'s' * (len(kids(root)) != 1)}. "
                "Each circle is one question." if level == 1
                else f"Each of those asks again. {so_far} questions so far, and nothing has been written down.")
        steps.append((said, draw(upto(level), questions_asked=so_far)))
        if level == 3 and levels > 4:
            steps.append((f"It goes on like this to the bottom: {len(nodes)} questions.",
                          draw({i: "" for i in range(len(nodes))}, questions_asked=len(nodes))))
            break
    steps.append((repeated or f"Look at {name(often)}: it is asked {times} times. The answer is the same every time"
                  + (", yet all the work below it is done again." if kids(often) else ", yet nobody remembers it."),
                  draw({i: "bad" if q == often else "out" for i, q in enumerate(state_of)}, asked=f"{times} times"),
                  ask(f"How many times is {name(often)} asked in this tree?", times,
                      (times - 1, "One more is hiding. Count the circles with the same label."),
                      (times + 1, "One too many. Count only circles with exactly this label."))))
    seen, tones = set(), {}
    for i, q in enumerate(state_of):
        tones[i] = "out" if q in seen else "good"
        seen.add(q)
    steps.append((f"Keep each question once (green): {len(seen)} different questions instead of {total}. Answer each one "
                  "once and write it in a box. That is all dynamic programming is.",
                  draw(tones, questions_asked=total, different=len(seen))))
    if big:
        many, few = counts(big[0])
        steps.append((f"It matters: for {big[1]} the tree has {words(many)} questions, but only {words(few)} are different. "
                      f"{end or 'The table answers those in an instant.'}",
                      draw(tones, tree=words(many), table=f"{words(few)} {boxes}")))
    return dict(label="Why DP?", note="What the simplest solution does, and the waste that a table removes.", steps=steps)


def words(n):
    for size, name in ((10 ** 15, None), (10 ** 12, "trillion"), (10 ** 9, "billion"), (10 ** 6, "million")):
        if n >= size:
            if name is None:
                return f"about 10^{len(str(n)) - 1}"
            return f"{n / size:.1f} {name}".replace(".0 ", " ")
    return str(n)


def intro(note, *steps, label="Why DP?"):
    """An opening case written by hand, for problems where a tree would not make the point."""
    return dict(label=label, note=note, steps=list(steps))
