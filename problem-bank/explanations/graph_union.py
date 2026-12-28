"""Union-find: groups that grow together. Every member points to another one, and the last in that chain is the leader."""
from board import ask, board, graph, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import forget, memory, names, ring

SHADES = ["a", "c", "b"]


def leader(parent, x):
    while parent[x] != x:
        x = parent[x]
    return x


def trail(parent, x):
    """How x finds its leader: "4 → 3 → 0"."""
    way = [x]
    while parent[x] != x:
        x = parent[x]
        way.append(x)
    return " → ".join(map(str, way))


def shades(parent, members):
    """One colour for each group of two or more. A group keeps the colour of its smallest member."""
    groups = {}
    for x in members:
        groups.setdefault(leader(parent, x), []).append(x)
    kept = memory.setdefault("shades", {})
    out = {}
    for group in sorted(groups.values()):
        if len(group) > 1:
            old = [kept[x] for x in group if x in kept]
            tone = old[0] if old else next(t for t in SHADES if t not in kept.values())
            for x in group:
                out[x] = kept[x] = tone
    return out


def parents(parent, members, now=(), names_of=None):
    """The table of the program: whom each member points to."""
    tones = {i: "now" if x in now else "good" if parent[x] == x else None for i, x in enumerate(members)}
    return grid("parent", [parent[x] for x in members], "parent: whom each one points to (green points to itself: a leader)", cols=members, tones=tones)


def crowns(parent, members, first=0):
    """The word "leader" under the leader of each group of two or more."""
    return {x - first: "leader" for x in members if parent[x] == x and sum(leader(parent, y) == x for y in members) > 1}


def shortcut(e, skip):
    """The pointers that find() shortened on its way."""
    moved = [x for x in range(len(e.a.parent)) if e.a.parent[x] != e.b.parent[x] and x != skip]
    return f" On the way, {names(moved)} got a shortcut." if moved else ""


FIND = text("Who is the leader?", "Follows the pointers until someone points to itself. On the way, every second one is moved closer to the leader.",
            "The shortcut keeps the chains short. After a while almost everyone points straight to the leader.",
            "Without the shortcut a chain can grow as long as the whole group, and every question walks along all of it.")
FIND_RECIPE = "One number per point: whom it points to. Whoever points to itself is the leader of its group."

DOTS = [(.06, .5, 0), (.35, .5, 1), (.65, .5, 2), (.94, .5, 3)]


def pointers(arrows, tones, subs=None, **extra):
    """Four points and who points to whom."""
    every = [(1, 0, None), (3, 2, None), (2, 0, None), (3, 0, None)]
    return board(graph=graph(DOTS[:0] + [(.25, .08, 0), (.02, .92, 1), (.6, .08, 2), (.98, .92, 3)], every, tones,
                             {k: arrows.get(k, "hide") for k in range(4)}, subs, height=120, directed="all"), **extra)


def leaders_intro(note, last):
    return intro(note,
                 ("How do you remember who belongs together? Give each group a leader. Everyone points to someone, and the leader is the one who points to itself. At first everyone is alone.",
                  pointers({}, {}, {0: "leader", 1: "leader", 2: "leader", 3: "leader"}, groups=4)),
                 ("1 joins 0, and 3 joins 2. Now there are two groups, with the leaders 0 and 2.",
                  pointers({0: "", 1: ""}, {0: "a", 1: "a", 2: "c", 3: "c"}, {0: "leader", 2: "leader"}, groups=2)),
                 ("Are 1 and 3 in the same group? Follow the pointers: 1 leads to 0, and 3 leads to 2. Different leaders, so different groups.",
                  pointers({0: "now", 1: "now"}, {0: "a", 1: "a", 2: "c", 3: "c"}, {0: "leader", 2: "leader"}, groups=2),
                  ask("1 points to 0, and 3 points to 2. Are 1 and 3 in the same group?", "no", ("yes", "Their chains end at different leaders, 0 and 2."))),
                 ("Now 1 and 3 get linked. No need to change all members: let one LEADER point to the other. With a single arrow, 2 → 0, two whole groups become one.",
                  pointers({0: "", 1: "", 2: "now"}, {0: "a", 1: "a", 2: "a", 3: "a"}, {0: "leader"}, groups=1)),
                 last, label="The key insight")


# ═════════════════════════════════════════════════════════════════════════════
# Number of Provinces
# ═════════════════════════════════════════════════════════════════════════════

CITIES = {
    3: [(.2, .15), (.5, .9), (.8, .15)],
    5: [(.05, .1), (.32, .9), (.55, .1), (.75, .9), (.98, .1)],
    6: [(.05, .5), (.28, .05), (.28, .95), (.6, .05), (.6, .95), (.95, .5)],
}


def land(v, pair=None, seen=None, closed=False, **extra):
    n = len(v.linked)
    roads = [(i, j) for i in range(n) for j in range(i) if v.linked[i][j]]
    done = roads.index(pair) + 1 if pair else len(roads) if seen is None else seen
    colours = shades(v.parent, range(n))
    marks = {k: "out" if k >= done else "now" if road == pair else colours.get(road[0]) for k, road in enumerate(roads)}
    return board(parents(v.parent, range(n), extra.pop("moved", ())),
                 graph=graph([(x, y, i) for i, (x, y) in enumerate(CITIES[n])], [(i, j, None) for i, j in roads], colours, marks, crowns(v.parent, range(n)), height=140), **extra)


def land_join(e):
    v, pair = e.a, (e.b.i, e.b.j)
    i, j = pair
    was = e.b.parent
    how = f"{i} and {j} are linked. "
    if v.a == v.b:
        return (how + f"Both already have the leader {v.a}, so they are in one group. Nothing changes." + shortcut(e, None), land(v, pair, groups=v.groups),
                ask(f"{i} and {j} are linked, and both have the leader {v.a}. How many groups are left?", v.groups, (v.groups - 1, "They were in the same group before. Nothing is joined.")))
    ways = [f"{x}'s leader is {trail(was, x).split(' → ')[-1]}" + (f" ({trail(was, x)})" if was[x] != x else "") for x in pair]
    return (how + f"{ways[0]}, {ways[1]}. Let {v.a} point to {v.b}: two groups become one, {plural(v.groups, 'group')} left." + shortcut(e, v.a),
            land(v, pair, moved=(v.a,), groups=v.groups),
            ask(f"The leader of {i} is {v.a}, the leader of {j} is {v.b}. How many groups are left after joining?", v.groups,
                (v.groups + 1, "Two different groups become one, so there is one less."), (v.groups - 1, "Joining two groups removes only one.")))


explain(
    "Number of Provinces", "board", "count_provinces",
    plain="Some cities are linked directly. Cities that are linked, directly or through others, form a province. How many provinces are there?",
    slow="Asking for every pair of cities whether some route joins them means a search for each pair. For 200 cities that is 19,900 searches.",
    idea="At first every city is its own group. Go through the links. If the two cities are in different groups, join the groups: one less. If they are in the same one already, nothing happens. "
         "What is left at the end are the provinces.",
    recipe=dict(graph="Each city is a point, each 1 in the matrix is a link.", memory=FIND_RECIPE,
                step="For a link, find the two leaders. If they differ, let one point to the other and count one group less.",
                why="Two cities have the same leader exactly when some chain of links joins them.", answer="The number of groups that are left."),
    time="O(cities²)", space="O(cities)",
    legend={"now": "this link", "a": "group", "c": "group", "b": "group", "good": "a leader", "out": "not looked at yet"},
    why=leaders_intro("How to keep groups with one number per member.",
                      ("Start with one group per city, and count one less for every such arrow. That is the whole solution: 4 groups, 3 arrows, 1 province.",
                       pointers({0: "", 1: "", 2: ""}, {0: "a", 1: "a", 2: "a", 3: "a"}, {0: "leader"}, groups=1))),
    notes={"cpp": "vector<int>& passes the list itself. Without & every call of find would copy it.",
           "java": "Arrays are passed by reference, so find can shorten the chains of the caller.",
           "python": "Lists are passed by reference, so find can shorten the chains of the caller."},
    blocks={
        "find": FIND,
        "start": text("Everyone is alone", "Each city points to itself, so there are as many groups as cities."),
        "look": text("Look at every link", "The matrix holds each link twice, (i,j) and (j,i). Looking at j < i is enough."),
        "join": text("Join the two groups", "Different leaders: one of them points to the other, and there is one group less.",
                     "All members of both groups now end at the same leader, without touching them.",
                     "Letting i point to j, instead of leader to leader, would tear i away from its own group."),
        "done": text("Count what is left", "Every group that remains is a province."),
        "io": text("Read the input", "Reads the matrix and prints the number of provinces."),
    },
    frames={
        "start": forget(lambda e: (f"Every city points to itself: {len(e.a.linked)} cities, {len(e.a.linked)} groups.", land(e.a, seen=0, groups=e.a.groups)) if hasattr(e.a, "parent") else MERGE),
        "look": lambda e: MERGE,
        "join": land_join,
        "done": lambda e: (f"Every link has been looked at. {plural(e.result, 'group')} {'are' if e.result != 1 else 'is'} left, so there {'are' if e.result != 1 else 'is'} {plural(e.result, 'province')}.",
                           land(e.b, answer=e.result)),
    },
    cases=[
        case("Example", "Three links, two provinces.", [[1, 1, 0, 0, 0], [1, 1, 1, 0, 0], [0, 1, 1, 0, 0], [0, 0, 0, 1, 1], [0, 0, 0, 1, 1]]),
        case("Groups meet", "Whole groups join with a single pointer, and find shortens a chain.",
             [[1, 1, 0, 0, 0, 0], [1, 1, 0, 0, 0, 1], [0, 0, 1, 0, 1, 0], [0, 0, 0, 1, 1, 0], [0, 0, 1, 1, 1, 1], [0, 1, 0, 0, 1, 1]]),
        case("One link too many", "The third link joins nothing new.", [[1, 1, 1], [1, 1, 1], [1, 1, 1]]),
        case("All alone", "No links, so every city is a province.", [[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Redundant Connection
# ═════════════════════════════════════════════════════════════════════════════

WEBS = {
    ((1, 2), (2, 3), (3, 4), (1, 4), (1, 5)): [(.5, .08), (.8, .08), (.8, .92), (.5, .92), (.15, .08)],
    ((1, 2), (3, 4), (2, 3), (4, 5), (2, 4)): [(.05, .5), (.35, .5), (.65, .05), (.65, .95), (.95, .95)],
    ((1, 2), (1, 3), (2, 3)): [(.5, .05), (.75, .95), (.25, .95)],
}


def web(v, now=None, circle=(), moved=(), **extra):
    n, k = len(v.edges), memory["k"]
    colours = shades(v.parent, range(1, n + 1))
    tones = {i - 1: "bad" if i in circle else colours.get(i) for i in range(1, n + 1)}
    marks = {i: "out" if i > k or k < 0 else "bad" if set(edge) <= set(circle) else "now" if i == k and now else colours.get(edge[0]) for i, edge in enumerate(v.edges)}
    return board(parents(v.parent, range(1, n + 1), moved),
                 graph=graph([(x, y, i + 1) for i, (x, y) in enumerate(WEBS[tuple(v.edges)])], [(a - 1, b - 1, None) for a, b in v.edges], tones, marks, crowns(v.parent, range(1, n + 1), 1), height=150), **extra)


def web_start(e):
    memory["k"] = -1
    return (f"{len(e.a.edges)} points with {len(e.a.edges)} edges: one more than a tree has. Take the edges away and add them again in the given order. At first every point is alone.", web(e.a))


def web_take(e):
    if not hasattr(e.a, "a") or e.alone:
        return MERGE
    memory["k"] += 1
    memory["was"], memory["shortcut"] = e.b.parent, shortcut(e, None)
    return MERGE


def web_same(e):
    v = e.a
    if not e.returned:
        return MERGE
    linked = {}
    for x, y in v.edges[:memory["k"]]:
        linked.setdefault(x, []).append(y)
        linked.setdefault(y, []).append(x)
    came, todo = {v.u: None}, [v.u]
    for x in todo:
        for y in linked[x]:
            if y not in came:
                came[y] = x
                todo.append(y)
    way = [v.v]
    while came[way[-1]]:
        way.append(came[way[-1]])
    return [(f"Edge {v.u} – {v.v}: both have the leader {v.a}. So a way between them exists already: {' – '.join(map(str, way[::-1]))}.", web(v, now=True),
             ask(f"The leader of {v.u} is {v.a}, the leader of {v.v} is {v.b}. What does the edge {v.u} – {v.v} do?", "it closes a circle", ("it joins two groups", "They have the same leader, so they are in one group already."))),
            (f"The edge {v.u} – {v.v} closes the circle. All other edges of the circle came earlier, so it is the last one in the input, as the task wants. The answer is {v.u} {v.v}.",
             web(v, circle=way, answer=f"{v.u} {v.v}"))]


def web_join(e):
    v, was = e.a, memory["was"]
    ways = " and ".join(f"{leader(was, x)}" + (f" ({trail(was, x)})" if was[x] != x else "") for x in (v.u, v.v))
    return (f"Edge {v.u} – {v.v}. The leaders are {ways}: different groups, so this edge is needed. Let {v.a} point to {v.b}.{memory['shortcut']}", web(v, now=True, moved=(v.a,)),
            ask(f"The leader of {v.u} is {v.a}, the leader of {v.v} is {v.b}. What does the edge {v.u} – {v.v} do?", "it joins two groups", ("it closes a circle", "Different leaders: there was no way between them before.")))


explain(
    "Redundant Connection", "board", "extra_edge",
    plain="Someone added one edge too many to a tree, so there is a circle now. Which edge can go? If several can, name the one that comes last in the input.",
    slow="Remove each edge in turn and check whether everything still hangs together: for 10,000 edges that is 10,000 searches through the whole graph.",
    idea="Build the graph again, edge by edge. An edge between two different groups is useful, it joins them. An edge inside one group is not: its ends were connected already. "
         "The first such edge closes the circle, and it is the answer.",
    recipe=dict(graph="The points and edges as given, added one at a time.", memory=FIND_RECIPE,
                step="Find the leaders of both ends. Different: join the groups. Equal: this edge closes the circle.",
                why="There is only one circle. Its last edge in the input is the one that closes it.", answer="The first edge whose ends have the same leader."),
    time="O(n), almost", space="O(n)",
    legend={"now": "this edge", "a": "group", "c": "group", "b": "group", "good": "a leader", "bad": "the circle", "out": "not added yet"},
    why=leaders_intro("How to know at once whether two points are connected.",
                      ("One more edge: 0 and 3. Both chains end at 0, so they are connected already. This edge can only close a circle. That is the one we are looking for.",
                       pointers({0: "", 1: "", 2: "", 3: "bad"}, {0: "bad", 1: "a", 2: "a", 3: "bad"}, {0: "leader"}, groups=1))),
    notes={"cpp": "auto [u, v] unpacks an edge. The answer is printed as it was given, not sorted.",
           "java": "The edge itself is returned, so it is printed exactly as it was given.",
           "python": "The pair is returned as it was given, not sorted."},
    blocks={
        "find": FIND,
        "start": text("Everyone is alone", "Each point points to itself. The list has one place more because points count from 1."),
        "take": text("Take the next edge", "Looks up the leaders of its two ends."),
        "same": text("Same leader?", "Then the two were connected before. This edge closes the circle."),
        "join": text("Join the two groups", "Otherwise one leader points to the other.",
                     None, "Letting u point to v, instead of leader to leader, would tear u away from its own group."),
        "never": text("Never reached", "n edges on n points always contain a circle. The line is only there because the compiler wants a result.", unreached=True),
        "io": text("Read the input", "Reads the edges and prints the extra one."),
    },
    frames={"start": forget(web_start), "take": web_take, "same": web_same, "join": web_join},
    cases=[
        case("Example", "The circle closes before the last edge is even looked at.", [(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]),
        case("Groups meet", "Two pairs join first. The circle is only a part of the graph.", [(1, 2), (3, 4), (2, 3), (4, 5), (2, 4)]),
        case("A triangle", "The smallest possible case.", [(1, 2), (1, 3), (2, 3)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Accounts Merge
# ═════════════════════════════════════════════════════════════════════════════

def desk(v, now=None, upto=None, bold=True, **extra):
    """Accounts on the left, handles on the right. upto: how many of the lines between them are shown."""
    handles = list(dict.fromkeys(h for _, *hs in v.accounts for h in hs))
    lines = [(i, h) for i, (_, *hs) in enumerate(v.accounts) for h in hs]
    n, upto = len(v.accounts), memory["k"] if upto is None else upto
    colours = shades(v.parent, range(n)) if bold else {}
    place = lambda k, count: .5 if count == 1 else k / (count - 1)
    points = [(.12, place(i, n), f"{i} {a[0]}") for i, a in enumerate(v.accounts)] + [(.88, place(k, len(handles)), h) for k, h in enumerate(handles)]
    tones = {i: colours.get(i) for i in range(n)}
    tones.update({n + k: colours.get(v.owner[h]) if h in v.owner else "out" for k, h in enumerate(handles)})
    marks = {k: "out" if k >= upto else "now" if k == now else colours.get(i) for k, (i, h) in enumerate(lines)}
    if now is not None:
        tones[n + handles.index(lines[now][1])] = "now"
    return board(parents(v.parent, range(n), extra.pop("moved", ())),
                 graph=graph(points, [(i, n + handles.index(h), None) for i, h in lines], tones, marks, crowns(v.parent, range(n)), height=max(120, 46 * max(n, len(handles)))), **extra)


def desk_join(e):
    v, now = e.a, memory["k"]
    memory["k"] += 1
    i, h = e.b.i, e.b.handle
    if h not in e.b.owner:
        return (f"Account {i}, handle {h}: nobody had it so far. Write down that {h} was first seen in account {i}.", desk(v, now),
                ask(f"Account {i} has the handle {h}, which is new. Does anything get joined?", "no", ("yes", "Joining needs a second account with the same handle.")) if i else None)
    first = v.first
    x, y = leader(e.b.parent, i), leader(e.b.parent, first)
    if x == y:
        return f"Account {i}, handle {h}: seen before in account {first}. Both have the leader {x} already, so nothing changes.", desk(v, now)
    return (f"Account {i}, handle {h}: seen before in account {first}! Same handle, same person. Their leaders are {x} and {y}: let {x} point to {y}.", desk(v, now, moved=(x,)),
            ask(f"Account {i} has {h}, first seen in account {first}. What now?", f"join {i} and {first}", ("nothing", "The same handle means the same person."),
                *([(f"join only if the names match", "The handle alone decides.")])))


def desk_collect(e):
    if not e.alone:
        return MERGE
    v = e.a
    said = "; ".join(f"leader {r}: {', '.join(sorted(hs))}" for r, hs in v.groups.items())
    return f"Now every account asks for its leader and hands over its handles. {said}.", desk(v)


def desk_write(e):
    if not e.returned:
        return MERGE
    return (f"Each group becomes one line: the name, then its handles in order, each only once. The lines are sorted too. {len(e.result)} {'person' if len(e.result) == 1 else 'people'}.",
            desk(e.a, out=e.result))


explain(
    "Accounts Merge", "board", "merge_accounts",
    plain="One person can have several accounts. Accounts that share a handle belong to the same person, also through a third account. Merge them. The name alone proves nothing.",
    slow="Compare every account with every other one, and start over whenever two were merged, because the bigger account may now match a third. That can take millions of comparisons.",
    idea="Remember for every handle in which account it was seen first. When it shows up again, the two accounts belong to one person: join their groups. At the end, every group collects its handles.",
    recipe=dict(graph="Accounts and handles are points. A line joins an account with each of its handles.",
                memory="For each handle, the first account that had it. For each account, whom it points to: the leader points to itself.",
                step="Look at one handle of one account. New: write it down. Seen before: join the two accounts.",
                why="Two accounts end up with the same leader exactly when a chain of shared handles joins them.", answer="One line for each group: name and sorted handles."),
    time="O(handles · log handles)", space="O(handles)",
    legend={"now": "this handle", "a": "same person", "c": "same person", "b": "same person", "good": "a leader", "out": "not looked at yet"},
    why=leaders_intro("How to join accounts without moving their handles around.",
                      ("For this task: the points are accounts. A shared handle is the reason to join two of them. The handles stay where they are until the very end.",
                       pointers({0: "", 1: "", 2: ""}, {0: "a", 1: "a", 2: "a", 3: "a"}, {0: "leader"}, groups=1))),
    notes={"cpp": "owner.emplace adds the handle only if it is new. In both cases it leads to the stored account.",
           "java": "putIfAbsent keeps the first account that had this handle. A TreeSet is always sorted.",
           "python": "owner.setdefault(handle, i) stores i only if the handle is new, and returns what is stored."},
    blocks={
        "find": FIND,
        "start": text("Everyone is alone", "Each account points to itself. No handle has been seen yet."),
        "each": text("Go through all handles", "Account by account. The first word of a line is the name, so it is skipped."),
        "join": text("Seen before?", "Looks up the first account that had this handle and joins the two. For a new handle that is the account itself, so nothing changes.",
                     "One shared handle is enough. Everything that hangs on either account comes along.",
                     "Joining by name would mix up two different people who are both called john."),
        "collect": text("Collect by leader", "Each account puts its handles into the set of its leader. A set keeps each one once."),
        "write": text("Write the lines", "Name of the leader, then the sorted handles. All members have the same name anyway."),
        "io": text("Read the input", "Reads one account per line and prints the merged ones."),
    },
    frames={
        "start": forget(lambda e: memory.update(k=0) or ("Accounts on the left, their handles on the right. We look at one line after the other. At first every account is alone.", desk(e.a)) if hasattr(e.a, "owner") else MERGE),
        "each": lambda e: MERGE, "join": desk_join, "collect": desk_collect, "write": desk_write,
    },
    cases=[
        case("Example", "Three accounts are called john, but only two of them share a handle.", ["john js1 jn1", "john js2", "john js1 j00", "mary m1"]),
        case("The missing link", "Two accounts share nothing, until a third one connects them.", ["ann a1", "ann a2", "ann a1 a2"]),
        case("Same name only", "Equal names prove nothing.", ["john j1", "john j2"]),
    ])
