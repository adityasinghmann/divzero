"""Stores that must answer in constant time."""
from board import ask, board, chain, grid, intro, marks
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names

# ═════════════════════════════════════════════════════════════════════════════
# LRU Cache
# ═════════════════════════════════════════════════════════════════════════════

OLD, NEW = -1, -2


def order_in(cache):
    """The keys from the oldest use to the newest."""
    out, k = [], cache[OLD][2]
    while k != NEW:
        out.append(k)
        k = cache[k][2]
    return out


def queue(order, values, tones=None, gone=None, out=(), room=None, **more):
    """The keys in a row, between the two ends. Each key keeps its node, so that it glides to its new place."""
    m = memory
    keys = m["keys"]
    slots = m["capacity"] + 3
    index = {k: 2 + i for i, k in enumerate(keys)}
    at = {0: (0, 0), 1: (1, 0)}
    links = {}
    line = [0, *[index[k] for k in order], 1]
    for p, i in enumerate(line[1:-1]):
        at[i] = ((p + 1) / (slots - 1), 0)
    for a, b in zip(line, line[1:]):
        links[a, b] = None
    shown = set(line)
    for i in index.values():
        if i not in shown:
            at[i] = m["at"].get(i, (.5, 0))
    m["at"] = at
    colours = {i: "hide" for i in index.values() if i not in shown}
    colours.update({0: "out", 1: "out"})
    colours.update({index[k]: t for k, t in (tones or {}).items() if index[k] in shown})
    labels = {index[k]: f"{k}:{values[k]}" for k in order}
    nodes = [(0, 0, "old"), (1, 0, "new"), *[(.5, 0, str(k)) for k in keys]]
    slots_out = m["answers"]
    return board(grid("out", [*out, *[None] * (slots_out - len(out))], "the answers"), graph=chain(nodes, links, colours, None, at, labels, 60, slots), **({"operation": m["op"]} if m.get("op") else {}), **{"keys stored": f"{len(order)} of {m['capacity']}"}, **more)


def content(cache):
    return {k: x[0] for k, x in cache.items() if k >= 0}


def lru_start(e):
    v = e.a
    if not hasattr(v, "key"):
        return MERGE
    fresh = not hasattr(e.b, "key")
    shots = MERGE
    if fresh:
        memory.clear()
        memory.update(keys=list(dict.fromkeys(k for _, k, *_ in v.ops)), capacity=v.capacity, at={}, answers=max(1, sum(op == "get" for op, *_ in v.ops)), op=None)
        shots = "The cache is empty. All keys will stand in a line: the one whose last use is the longest ago on the left, the one used last on the right. A box shows key:value.", queue([], {})
    memory["op"] = " ".join(map(str, (v.op, v.key, *v.rest)))
    return shots


def lru_get(e):
    v, b = e.a, e.b
    if len(v.out) == len(b.out):
        return MERGE
    k = v.key
    old = order_in(b.cache)
    new = order_in(v.cache)
    x = v.out[-1]
    first = f"get {k}: the map leads to it at once, without searching. Its value is {x}.", queue(old, content(b.cache), {k: "now"}, out=v.out)
    if old == new:
        return [first, (f"{k} was the one used last already, so nothing moves.", queue(new, content(v.cache), {k: "good"}, out=v.out))]
    return [first, ("It has been used just now, so it moves to the right end: unhook it, close the gap, and hook it in at the end.", queue(new, content(v.cache), {k: "good"}, out=v.out),
                    ask(f"In the line stand {', '.join(map(str, old))}, the oldest on the left. Now {k} is read. Who is the oldest afterwards?", new[0], *[(q, "It has just been used." if q == k else "Another one has waited longer.") for q in (k, new[-2] if len(new) > 2 else None) if q is not None and q != new[0]][:2]))]


def lru_absent(e):
    v, b = e.a, e.b
    if len(v.out) == len(b.out):
        return MERGE
    return f"get {v.key}: the map does not know this key. The answer is -1, and nothing moves.", queue(order_in(v.cache), content(v.cache), out=v.out)


def lru_put(e):
    v, b = e.a, e.b
    k = v.key
    new = order_in(v.cache)
    if v.known:
        return f"put {k} {v.rest[0]}: the key exists already. Change its value from {b.cache[k][0]} to {v.rest[0]}. That is a use as well, so it moves to the right end.", queue(new, content(v.cache), {k: "good"}, out=v.out)
    full = len(new) > v.capacity
    return f"put {k} {v.rest[0]}: a new key. It has been used just now, so hook it in at the right end." + (f" Now there are {len(new)}, but only {v.capacity} {'is' if v.capacity == 1 else 'are'} allowed." if full else ""), queue(new, content(v.cache), {k: "good"}, out=v.out)


def lru_evict(e):
    v, b = e.a, e.b
    if len(v.cache) == len(b.cache):
        return MERGE
    old = order_in(b.cache)
    k = old[0]
    return [(f"One must go: the one whose last use is the longest ago. It stands at the left end: {k}. No searching is needed.", queue(old, content(b.cache), {k: "bad"}, out=v.out),
             ask(f"The line is {', '.join(map(str, old))}, the oldest on the left. Only {v.capacity} may stay. Who goes?", k, *[(q, "It was used last." if q == old[-1] else "Another one has waited longer.") for q in dict.fromkeys((old[-1], old[1]))]) if len(old) > 1 else None),
            (f"{k} is unhooked and removed from the map.", queue(order_in(v.cache), content(v.cache), out=v.out))]


def lru_done(e):
    memory["op"] = None
    return "All operations are done. Each one touched only a few hooks, no matter how many keys were stored.", queue(order_in(e.b.cache), content(e.b.cache), out=e.result)


def shelf(order, tones, **values):
    memory.clear()
    memory.update(keys=[1, 2, 3, 4], capacity=3, at={}, answers=1, op=None)
    return queue(order, {k: k * 10 for k in order}, tones, **values)


explain(
    "LRU Cache", "board", "run",
    plain="A store with little room. When it is full, the key that has not been used for the longest time has to go. Every operation must be equally fast.",
    slow="Searching for the oldest one each time: up to 3,000 steps for each of 100,000 operations.",
    idea="Two structures help each other. A map finds a key at once, but knows no order. A linked list keeps the order, but cannot find anything quickly. So let the map lead directly to the place in the list. Whoever is used moves to one end, and the one at the other end is the oldest.",
    recipe=dict(keep="A map from the key to its value and its two neighbours in the line.", start="Two fixed ends, hooked to each other.", step="Used? Unhook it and hook it in at the new end. Too many? Unhook the one at the old end.",
                why="Whoever is used always goes to the right end. So the line is in order of last use at any time, without sorting.", answer="The value, or -1 if the map does not know the key."),
    time="O(1) for each operation", space="O(capacity)", legend={"now": "found by the map", "good": "used just now", "bad": "has to go", "out": "the two ends"},
    why=intro("A map and a line together.",
              ("Three keys in a line. On the left the one whose last use is the longest ago, on the right the one used last.", shelf([1, 2, 3], {})),
              ("Now 1 is read. It is no longer the oldest! It moves to the right end. In an array, all others would have to move up. In a linked list, only a few hooks change.", shelf([2, 3, 1], {1: "good"})),
              ("Then 4 comes in, and the store is full. Who goes? The one at the left end: 2. Nobody has to search.", shelf([2, 3, 1, 4], {2: "bad", 4: "good"}),
               ask("Why is a map not enough?", "it does not know who is the oldest", ("it cannot find keys quickly", "That is what a map is best at."), ("it cannot store values", "It can."))),
              label="The key insight"),
    notes={"cpp": "The neighbours are stored as keys, so the map is the linked list at the same time. The fixed ends -1 and -2 save all special cases.", "java": "The neighbours are stored as keys, so the map is the linked list at the same time. A LinkedHashMap can do this by itself, but here you see how it works.", "python": "The neighbours are stored as keys, so the dict is the linked list at the same time. An OrderedDict can do this by itself, but here you see how it works."},
    blocks={
        "start": text("Two fixed ends", "They are never removed. So every key always has a neighbour on both sides."),
        "unlink": text("Unhook", "The two neighbours are hooked to each other."),
        "append": text("Hook in at the new end", "Between the last one and the fixed end."),
        "get": text("Read a key", "The map finds it. Then it moves to the new end, because it has been used."),
        "absent": text("Not there", "The answer is -1."),
        "put": text("Store a key", "If it exists already, unhook it first. Then hook it in at the new end."),
        "evict": text("Too many?", "The one next to the old end goes, from the line and from the map.", "The 2 stands for the two fixed ends, which are in the map as well."),
        "done": text("All answers", "In the order of the gets."),
        "io": text("Read the input", "Reads the capacity and the operations."),
    },
    frames={"start": lru_start, "get": lru_get, "absent": lru_absent, "put": lru_put, "evict": lru_evict, "done": lru_done, "unlink": lambda e: MERGE, "append": lambda e: MERGE},
    cases=[
        case("Example", "Reading a key can save it.", 2, ["put 1 1", "put 2 2", "get 1", "put 3 3", "get 2", "get 3"]),
        case("A new value", "Storing again is a use, too.", 3, ["put 1 5", "put 2 6", "put 3 7", "put 1 8", "put 4 9", "get 2", "get 1"]),
        case("Room for one", "Each new key pushes out the old one.", 1, ["get 7", "put 7 1", "put 8 2", "get 7"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# LFU Cache
# ═════════════════════════════════════════════════════════════════════════════

def groups(c, tones=None, out=(), least=None, **more):
    """One line for each number of uses, the key used longest ago on the left."""
    m = memory
    rows = [[None] * m["wide"] for _ in range(m["most"])]
    where = {}
    for count, keys in c.group.items():
        for p, k in enumerate(keys):
            rows[count - 1][p] = f"{k}:{c.value[k]}"
            where[k] = count - 1, p
    before = m["where"]
    moves = {where[k]: before[k] for k in where if k in before and before[k] != where[k]}
    m["where"] = where
    slots = m["answers"]
    return board(grid("g", rows, "the keys by their number of uses, the oldest use on the left", heads=[plural(r + 1, "use") for r in range(m["most"])], tones={where[k]: t for k, t in (tones or {}).items() if k in where}, moves=moves),
                 grid("out", [*out, *[None] * (slots - len(out))], "the answers"), **({"operation": m["op"]} if m.get("op") else {}), least=c.least or "none", **more)


def lfu_size(capacity, ops):
    """How many uses and how many keys side by side there will be: only for the size of the picture."""
    value, uses, last, most, wide = {}, {}, {}, 1, 1
    for t, (op, k, *_) in enumerate(ops):
        if op == "get" and k not in value:
            continue
        if k not in value and len(value) == capacity:
            y = min(value, key=lambda z: (uses[z], last[z]))
            del value[y], uses[y]
        value[k] = 1
        uses[k] = uses.get(k, 0) + 1
        last[k] = t
        most = max(most, *uses.values())
        wide = max(wide, *(list(uses.values()).count(u) for u in uses.values()))
    return most, wide


def lfu_start(e):
    v = e.a
    if not hasattr(v, "key"):
        return MERGE
    shots = MERGE
    if not hasattr(e.b, "key"):
        most, wide = lfu_size(v.capacity, v.ops)
        memory.clear()
        memory.update(most=most, wide=wide, answers=max(1, sum(op == "get" for op, *_ in v.ops)), where={}, op=None)
        shots = f"The store is empty, with room for {plural(v.capacity, 'key')}. The keys will stand in groups: those used once, those used twice, and so on. Within a group, the one whose last use is the longest ago stands on the left.", groups(v.c)
    memory["op"] = " ".join(map(str, (v.op, v.key, *v.rest)))
    return shots


def lfu_absent(e):
    v, b = e.a, e.b
    if len(v.out) == len(b.out):
        return MERGE
    return f"get {v.key}: this key is not stored. The answer is -1. That is no use, so nothing changes.", groups(v.c, out=v.out)


def raised(v, b, said):
    k = v.key
    n = v.c.uses[k]
    fresh = not memory.get("asked")
    memory["asked"] = True
    note = ""
    if v.c.least != b.c.least:
        note = f" Group {n - 1} is empty now and was the lowest one. So the lowest one is {n}."
    return said + f" It has been used {plural(n, 'time')} now, so it moves from group {n - 1} to the end of group {n}." + note, groups(v.c, {k: "good"}, v.out), \
        ask(f"The key {k} was in group {n - 1}. Where does it go?", f"to the end of group {n}", (f"to the front of group {n}", "The front is for the one whose last use is the longest ago."), (f"it stays in group {n - 1}", "It has been used once more.")) if fresh else None


def lfu_get(e):
    v, b = e.a, e.b
    if len(v.out) == len(b.out):
        return MERGE
    return raised(v, b, f"get {v.key}: the value is {v.out[-1]}.")


def lfu_change(e):
    v, b = e.a, e.b
    if v.c.uses == b.c.uses:
        return MERGE
    return raised(v, b, f"put {v.key} {v.rest[0]}: the key exists already, so change its value. That is a use, too.")


def lfu_evict(e):
    v, b = e.a, e.b
    if len(v.c.value) == len(b.c.value):
        return MERGE
    k = next(q for q in b.c.value if q not in v.c.value)
    n = b.c.least
    memory["full"] = True
    group = list(b.c.group[n])
    return [(f"put {v.key} {v.rest[0]}: a new key, but there is no room. Go to the lowest group, {plural(n, 'use')}. " + (f"There stand {names(group)}. The one on the left has waited longest: {k} must go." if len(group) > 1 else f"There stands only {k}, so it must go."), groups(b.c, {k: "bad"}, v.out),
             ask("Who has to go?", k, *[(q, "It has been used more often." if b.c.uses[q] > n else "Its last use is not as long ago.") for q in b.c.value if q != k][:2]) if len(b.c.value) > 1 else None),
            (f"Key {k} is gone, and its number of uses is forgotten.", groups(v.c, out=v.out))]


def lfu_insert(e):
    v = e.a
    if v.key not in v.c.value or v.known:
        return MERGE
    full = memory.pop("full", False)
    said = "Now there is room. The new key" if full else f"put {v.key} {v.rest[0]}: a new key. Key"
    least = e.b.c.least
    note = "" if least == 1 else " Group 1 is the lowest one." if not least else " So group 1 is the lowest one again."
    return f"{said} {v.key} goes to the end of group 1: used once, just now.{note}", groups(v.c, {v.key: "good"}, v.out)


def lfu_done(e):
    memory["op"] = None
    return "All operations are done, and nobody ever had to search for the smallest number.", groups(e.b.c, out=e.result)


def circle(rows, tones=None, **values):
    return board(grid("g", rows, "keys by their number of uses, the oldest use on the left", heads=["1 use", "2 uses", "3 uses"], tones=tones), **values)


explain(
    "LFU Cache", "board", "run",
    plain="A store with little room. When it is full, the key that was used least often has to go. If several were used equally often, the one whose last use is the longest ago.",
    slow="Looking through all keys for the smallest number of uses: up to 10,000 steps for each of 100,000 operations, so a billion.",
    idea="Put the keys into groups by their number of uses. Within a group, they stand in order of their last use. A key that is used moves to the end of the next group. The one to go is always the first one of the lowest group. And which group is the lowest one? That is easy to keep up to date.",
    recipe=dict(keep="The value and the number of uses for each key, the groups, and the number of the lowest group.", start="Everything is empty.", step="Used: move to the end of the next group. If the lowest group is empty now, the next one is the lowest. New key: group 1, and that is the lowest one.",
                why="A key only ever moves up by one group. So if the lowest group becomes empty, the key that left it stands in the next one.", answer="The value, or -1."),
    time="O(1) for each operation", space="O(capacity)", legend={"good": "used just now", "bad": "has to go", "a": "moves up"},
    why=intro("Groups instead of searching.",
              ("Four keys. A and B were used once, C twice, D three times. Who goes first? One of those used once.", circle([["A", "B"], ["C", None], ["D", None]], {(0, 0): "a", (0, 1): "a"})),
              ("A and B are equal, so the last use decides. New ones always join on the right, so the oldest stands on the left: A goes.", circle([["A", "B"], ["C", None], ["D", None]], {(0, 0): "bad"})),
              ("If B is read instead, it moves to the end of the next group. That is only one group further, never more.", circle([["A", None], ["C", "B"], ["D", None]], {(1, 1): "good"}),
               ask("Only A is in group 1, and A is read. Which one is the lowest group now?", "group 2", ("group 3", "A itself stands in group 2 now."), ("we must search for it", "A has moved up by exactly one, so it is group 2."))),
              label="The key insight"),
    notes={"cpp": "A list keeps the order. place remembers where each key stands in its list, so it can be taken out at once.", "java": "A LinkedHashSet keeps the order in which keys came in, and can still remove any of them at once.", "python": "A dict keeps the order in which keys came in, and can still remove any of them at once."},
    blocks={
        "start": text("All empty", "Values, uses and groups."),
        "touch": text("One use more", "Out of its group, to the end of the next one. If the lowest group is empty now, the next one is the lowest."),
        "absent": text("Not there", "The answer is -1, and that is no use."),
        "get": text("Read a key", "The value, and one use more."),
        "change": text("A new value for a known key", "That is a use as well."),
        "evict": text("No room?", "The first one of the lowest group goes.", None, "This has to happen before the new key comes in. Otherwise the new key itself, used only once, could be thrown out."),
        "insert": text("The new key", "Used once, so it goes to the end of group 1."),
        "done": text("All answers", "In the order of the gets."),
        "io": text("Read the input", "Reads the capacity and the operations."),
    },
    frames={"start": lfu_start, "touch": lambda e: MERGE, "absent": lfu_absent, "get": lfu_get, "change": lfu_change, "evict": lfu_evict, "insert": lfu_insert, "done": lfu_done},
    cases=[
        case("Example", "The key used more often may stay.", 2, ["put 1 1", "put 2 2", "get 1", "put 3 3", "get 2", "get 3", "put 4 4", "get 1", "get 3", "get 4"]),
        case("Equal numbers", "Then the last use decides.", 3, ["put 1 5", "put 2 6", "put 3 7", "get 1", "put 4 8", "put 3 9", "put 5 4", "get 3"]),
        case("Room for one", "Each new key pushes out the old one, however often it was used.", 1, ["put 1 1", "get 1", "get 1", "put 2 2", "get 1"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Time Based Key-Value Store
# ═════════════════════════════════════════════════════════════════════════════

def book(v, key, low=None, high=None, mid=None, tones=None, **more):
    """The versions of one key."""
    m = memory
    n = m["wide"]
    entries = v.store.get(key, []) if key is not None else []
    rows = [[t for t, _ in entries] + [None] * (n - len(entries)), [x for _, x in entries] + [None] * (n - len(entries))]
    colours = {}
    if low is not None:
        for c in range(len(entries)):
            colours[c] = "good" if c < low else "out" if c >= high else None
    if mid is not None:
        colours[mid] = "now"
    colours.update(tones or {})
    places = {"low": low, "mid": mid, "high": high}
    under = marks(n + 1, places, m.get("marks"), {"low": "a", "mid": "now", "high": "b"}, rows=("low", "mid", "high"))
    m["marks"] = {k: p for k, p in places.items() if p is not None}
    slots = m["answers"]
    out = list(v.out)
    others = [k for k in v.store if v.store[k]]
    return board(grid("v", [[*r, None] for r in rows], "the versions of the key, in order of time", cols=[*range(n), ""], heads=["time", "value"], tones={(r, c): t for c, t in colours.items() for r in (0, 1)}), under,
                 grid("out", [*out, *[None] * (slots - len(out))], "the answers"), **({"operation": m["op"]} if m.get("op") else {}), key=key if key is not None else "none", **{"all keys": ", ".join(others) or "none"}, **more)


def time_start(e):
    v = e.a
    if not hasattr(v, "key"):
        return MERGE
    shots = MERGE
    if not hasattr(e.b, "key"):
        memory.clear()
        sets = [k for op, k, *_ in v.ops if op == "set"]
        memory.update(wide=max(1, max((sets.count(k) for k in sets), default=1)), answers=max(1, sum(op == "get" for op, *_ in v.ops)), op=None)
        empty = type("V", (), dict(store={}, out=[]))
        shots = "Every key gets its own list of versions. The times always grow, so each list is sorted by time without any effort.", book(empty, None)
    memory["op"] = " ".join(map(str, (v.op, v.key, *v.rest)))
    return shots


def time_set(e):
    v = e.a
    x, t = v.rest
    n = len(v.versions)
    return f"set: at time {t}, {v.key} gets the value {x}. Append it to its list" + (". The old versions stay." if n > 1 else ", the first version."), book(v, v.key, tones={n - 1: "now"})


def time_get(e):
    v = e.a
    if hasattr(e.b, "low") and memory.get("asked") == memory["op"] + str(len(v.out)):
        return MERGE
    memory["asked"] = memory["op"] + str(len(v.out))
    n = len(v.versions)
    if not n:
        return f"get {v.key} at time {v.time}: this key has no version at all.", book(v, v.key)
    return f"get {v.key} at time {v.time}: we need the last version that is not later than {v.time}. The list is sorted, so use binary search. Between low and high nothing is known yet.", book(v, v.key, 0, n)


def time_half(e):
    v, b = e.a, e.b
    if (v.low, v.high) == (b.low, b.high):
        return MERGE
    t = v.versions[v.mid][0]
    fits = t <= v.time
    return (f"The one in the middle is from time {t}. " + (f"That is not later than {v.time}, so it is possible. But perhaps there is a later one: low = {v.low}." if fits else f"That is later than {v.time}, so this one and all after it are out: high = {v.high}."), book(v, v.key, v.low, v.high, v.mid),
            ask(f"We look for time {v.time}, and the version in the middle is from time {t}. Where do we go on?", "to the right" if fits else "to the left", ("to the left", f"{t} fits, but a later one might fit as well.") if fits else ("to the right", "There the times are even later.")) if b.high - b.low > 1 else None)


def time_answer(e):
    v = e.a
    x = v.out[-1]
    if not v.low:
        return ("Nothing is stored for this key, so the answer is NONE." if not v.versions else f"Even the first version, from time {v.versions[0][0]}, is later than {v.time}. The answer is NONE."), book(v, v.key, *((0, 0) if v.versions else ()))
    t = v.versions[v.low - 1][0]
    return f"Everything left of low is not later than {v.time}. The last one of them is from time {t}, so the answer is {x}.", book(v, v.key, v.low, v.high, None, {v.low - 1: "a"})


def time_done(e):
    memory["op"] = None
    v = e.b
    v.out = e.result
    return "All operations are done. No version was ever thrown away.", book(v, None)


def album(tones, places=None, **values):
    row = [[1, 4, 9, 15], ["red", "blue", "pink", "gold"]]
    return board(grid("v", row, "the versions of one key", heads=["time", "value"], cols=range(4), tones={(r, c): t for c, t in tones.items() for r in (0, 1)}), **values)


explain(
    "Time Based Key-Value Store", "board", "run",
    plain="Store values, but never forget the old ones. Then answer: what was the value of this key at a certain time?",
    slow="Looking through all versions of a key: up to 50,000 for each of 50,000 questions, so 2.5 billion.",
    idea="A map gives each key its own list of versions. New versions are only ever added at the end, and their times grow. So every list is sorted, and binary search finds the last version that is not too late.",
    recipe=dict(keep="For each key, the list of its versions with their times.", start="No key.", step="set: append to the list. get: halve the list until the border between “early enough” and “too late” is found.",
                why="The list is sorted by time. So all versions that are early enough stand before all that are too late.", answer="The last version before the border, or NONE."),
    time="O(1) for set, O(log n) for get", space="O(all versions)", legend={"now": "the middle, or new", "good": "early enough", "out": "too late", "a": "the answer"},
    why=intro("Search for the border.",
              ("Four versions of a key. What was its value at time 10? There is no version from exactly that time.", album({})),
              ("The versions from 1, 4 and 9 existed already. The last one of them counts, because it replaced the others: pink.", album({0: "good", 1: "good", 2: "a", 3: "out"}),
               ask("And at time 4?", "blue", ("red", "At time 4 blue was stored, and that counts already."), ("pink", "That came only at time 9."))),
              ("So we look for the border between early enough and too late. The list is sorted, so binary search finds it: 16 steps instead of 50,000.", album({0: "good", 1: "good", 2: "good", 3: "out"})),
              label="The key insight"),
    notes={"cpp": "Each version is a time and a value. The times come in order, so nothing ever has to be sorted.", "java": "A record is a small class with fixed fields. The times come in order, so nothing ever has to be sorted.", "python": "The times come in order, so nothing ever has to be sorted. The module bisect could do the search, too."},
    blocks={
        "start": text("No key yet", "A map from the key to its list of versions."),
        "set": text("A new version", "It goes to the end of the list, and the list stays sorted."),
        "get": text("Begin to search", "low: everything before it is early enough. high: everything from it on is too late."),
        "half": text("Look at the middle", "Early enough: go on behind it. Too late: go on before it."),
        "answer": text("The last one before the border", "If there is none, the answer is NONE."),
        "done": text("All answers", "In the order of the gets."),
        "io": text("Read the input", "Reads the operations."),
    },
    frames={"start": time_start, "set": time_set, "get": time_get, "half": time_half, "answer": time_answer, "done": time_done},
    cases=[
        case("Example", "Between two versions, the older one still counts.", ["set foo bar 1", "get foo 1", "get foo 3", "set foo baz 4", "get foo 4", "get qux 9"]),
        case("Many versions", "Watch how the border is found.", ["set a one 2", "set a two 5", "set a four 8", "set a six 12", "set a ten 20", "get a 11", "get a 1", "get a 99"]),
        case("Nothing stored", "Then there is no answer.", ["get x 5", "set x y 7", "get x 6"]),
    ])
