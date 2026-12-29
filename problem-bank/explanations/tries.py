"""Trees of letters (or bits): words that begin alike share their first nodes."""
from board import ask, board, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names
from trie_draw import add, forest, tree

TRIE = {"now": "we stand here", "a": "the way", "good": "a word ends here", "bad": "no way on"}


def article(letter):
    return "an" if letter in "aefhilmnorsx" else "a"


def shown(op, k, tones=None, node=None, bad=None, answers=(), **values):
    """The word being worked on (k letters are done), the answers, and the tree. node: where we stand."""
    word = op[1]
    size, out = memory["size"], memory["out"]
    colours = {**({c: "a" for c in range(k)}), **(tones or {})}
    return board(grid("word", [*word, *[None] * (size - len(word))], "the word", tones=colours), grid("out", [str(a).lower() if a is not None else None for a in [*answers, *[None] * (out - len(answers))]], "the answers"),
                 graph=tree({**({node: "now"} if node is not None else {}), **({bad: "bad"} if bad is not None else {})}, node if node is not None else bad), operation=" ".join(op), **values)


def ready(ops, stores):
    """The tree for all words that these operations will store."""
    memory.clear()
    forest([w for kind, w in ops if kind == stores] or [""])
    memory.update(size=max(len(w) for _, w in ops), out=max(1, sum(kind != stores for kind, _ in ops)), op=-1)


# ═════════════════════════════════════════════════════════════════════════════
# Implement Trie
# ═════════════════════════════════════════════════════════════════════════════

def trie_start(e):
    v = e.a
    if not hasattr(v, "op"):
        return MERGE
    if not hasattr(e.b, "op"):
        ready(v.ops, "insert")
        memory["at"] = ""
        return "The tree begins with nothing but its root. Every way down from the root will spell a word, letter by letter.", shown(["", ""], 0, node="")
    return MERGE


def finished():
    """The next operation begins at the root again. Returns where this one has arrived."""
    at, memory["at"] = memory["at"], ""
    return at


def trie_missing(e):
    v = e.a
    if v.node != -1:
        return MERGE
    at = memory["at"]
    k = len(at)
    where = "The root" if not at else f"The node {at[-1]}"
    return (f"{v.op} {v.word}: {where} has no child {v.c}. So no word in the tree begins with {v.word[:k + 1]}. Stop looking.", shown([v.op, v.word], k, {k: "bad"}, bad=at, answers=v.out),
            ask(f"We look for {v.word}, and there is no child {v.c}. What now?", "the answer is false", ("make a node for it", "Only insert makes new nodes."), ("look at another place in the tree", "Every word begins at the root.")))


def trie_step(e):
    v = e.a
    at = memory["at"]
    new = at + v.c
    k = len(new)
    where = "the root" if not at else f"the node {at[-1]}"
    fresh = new not in memory["there"]
    memory["at"] = new
    head = f"{v.op} {v.word}: begin at the root. " if k == 1 else ""
    if fresh:
        memory["there"].add(new)
        said = f"There is no child {v.c} below {where} yet, so make one, and go there."
        quiz = None
    else:
        said = f"{where[0].upper() + where[1:]} has a child {v.c}. Go there" + (", no new node is needed." if v.op == "insert" else ".")
        quiz = ask(f"insert {v.word}: the way {new} exists already, because of another word. What happens?", "both words share it", ("a second one is made", "Words with the same beginning share their nodes."), ("the old word is replaced", "Nothing is lost.")) if v.op == "insert" and k == 1 else None
    return head + said, shown([v.op, v.word], k, node=new, answers=v.out), quiz


def trie_insert(e):
    v = e.a
    if v.op != "insert":
        return MERGE
    finished()
    memory["ends"].add(v.word)
    longer = any(p.startswith(v.word) and p != v.word for p in memory["there"])
    return f"All letters of {v.word} are there. Mark the last node: a word ends here" + (", even though the way goes on." if longer else "."), shown([v.op, v.word], len(v.word), node=v.word, answers=v.out)


def trie_search(e):
    v = e.a
    if v.op != "search":
        return MERGE
    ok, at = v.out[-1], finished()
    if v.node == -1:
        return f"So {v.word} is not stored. The answer is false.", shown([v.op, v.word], len(at), {len(at): "bad"}, bad=at, answers=v.out)
    return ((f"We have arrived at the end of {v.word}, and a word is marked here: true." if ok else f"We have arrived at the end of {v.word}, but no word is marked here. It is only the beginning of a longer one: false."), shown([v.op, v.word], len(v.word), node=v.word, answers=v.out),
            ask(f"All letters of {v.word} were found, and the last node carries {'a' if ok else 'no'} mark. What does search answer?", str(ok).lower(), (str(not ok).lower(), "The mark says that a word was stored that ends here." if ok else "Only the beginning of a word was found.")))


def trie_prefix(e):
    v = e.a
    if v.op != "prefix":
        return MERGE
    at = finished()
    if v.node == -1:
        return f"So no stored word begins with {v.word}. The answer is false.", shown([v.op, v.word], len(at), {len(at): "bad"}, bad=at, answers=v.out)
    return f"All letters of {v.word} were found. For prefix that is enough, a mark is not needed: true.", shown([v.op, v.word], len(v.word), node=v.word, answers=v.out)


def trie_done(e):
    return f"All operations are done. {plural(len(memory['ends']), 'word')} in the tree, with {plural(len(memory['there']) - 1, 'letter')} instead of {sum(map(len, memory['ends']))}.", shown(["", ""], 0, node="", answers=e.result)


def garden(words, tones=None, path=None, stand=None, **values):
    """An opening picture: these words out of tea, ten, to and in are in the tree."""
    forest(["tea", "ten", "to", "in"])
    for w in words:
        add(w)
    return board(graph=tree(tones or {}, path), **values)


explain(
    "Implement Trie", "board", "run",
    plain="Store words, and answer quickly: is this word stored? Does any stored word begin like this?",
    slow="Comparing with every stored word: 30,000 operations with 30,000 words are almost a billion comparisons.",
    idea="Keep the words in a tree where each node is a letter. A word is a way down from the root. Words with the same beginning share the first part of their way. So a search takes as many steps as the word has letters, no matter how many words are stored.",
    recipe=dict(keep="A tree of letters. Some nodes carry a mark: a word ends here.", start="Only the root.", step="Go down letter by letter. If the child is missing: insert makes it, search and prefix give up.",
                why="Every stored word is a way in the tree, and every way belongs to at least one stored word.", answer="search: arrived, and a mark. prefix: arrived is enough."),
    time="O(length of the word)", space="O(all letters)", legend=TRIE,
    why=intro("Share what is equal.",
              ("The words tea, ten, to and in as a tree. Read downwards from the root: t, e, a. Green nodes carry a mark: here a word ends.", garden(["tea", "ten", "to", "in"])),
              ("tea and ten begin alike, so they share t and e. Looking for ten takes 3 steps. That would be the same with a million other words in the tree.", garden(["tea", "ten", "to", "in"], {"ten": "now"}, "ten")),
              ("Is te stored? The way exists, but there is no mark at the end. So search says false, but prefix says true.", garden(["tea", "ten", "to", "in"], {"te": "now"}, "te"),
               ask("What would search tent do here?", "stop below ten: false", ("find ten: true", "tent is a different word."), ("add a node t", "Searching never changes the tree."))),
              ("How does a node know its children? Here each node remembers only its first child, and each child the next one beside it. That needs very little memory, and there are at most 26 to look through.", garden(["tea", "ten", "to", "in"], {"t": "now", "te": "a", "to": "a"}, "t")),
              label="The key insight"),
    notes={"cpp": "A node with room for 26 children is shorter to write. But 6 million nodes would need more than 600 MB.", "java": "A node with room for 26 children is shorter to write. But 6 million nodes would need more than 600 MB.", "python": "A dict for each node is shorter to write. But 6 million dicts would need more than a gigabyte. An array stores plain numbers."},
    blocks={
        "start": text("Only the root", "The nodes are numbered. For each one we store its letter, its first child and its next sibling."),
        "look": text("Is there such a child?", "Looks through the children of this node, one after the other."),
        "missing": text("Searching: no way on", "No stored word begins like this."),
        "grow": text("Inserting: a new node", "It is put in front of the other children."),
        "step": text("Go down", "One letter further."),
        "insert": text("Mark the end", "Without the mark, nobody could tell a stored word from the beginning of a longer one."),
        "search": text("A whole word?", "Only if we have arrived and a word ends here."),
        "prefix": text("Only the beginning?", "Arriving is enough."),
        "done": text("All answers", "In the order of the operations."),
        "io": text("Read the input", "Reads the operations and prints true or false."),
    },
    frames={"start": trie_start, "look": lambda e: MERGE, "missing": trie_missing, "grow": lambda e: MERGE, "step": trie_step, "insert": trie_insert, "search": trie_search, "prefix": trie_prefix, "done": trie_done},
    cases=[
        case("Example", "app is part of apple, but at first it is not a word.", ["insert apple", "search apple", "search app", "prefix app", "insert app", "search app"]),
        case("Different branches", "Words share only their beginning.", ["insert tea", "insert ten", "insert in", "search te", "prefix te", "search to"]),
        case("An empty tree", "There is nothing to find.", ["search a", "prefix a", "insert a", "search a"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Word Dictionary with Wildcards
# ═════════════════════════════════════════════════════════════════════════════

def wild_start(e):
    v = e.a
    if not hasattr(v, "op"):
        return MERGE
    if not hasattr(e.b, "op"):
        ready(v.ops, "add")
        memory["here"], memory["k"] = [""], 0
        return "The words go into a tree of letters, as in any trie. The dots will only matter when we search.", shown(["", ""], 0, node="")
    memory["here"], memory["k"] = [""], 0
    return MERGE


def wild_view(op, k, here, before=(), tones=None, answers=()):
    size, out = memory["size"], memory["out"]
    word = op[1]
    way = {p[:j]: "a" for p in here for j in range(len(p))}
    colours = {**way, **{p: "bad" for p in before if not any(q[:len(p)] == p for q in here)}, **{p: "now" for p in here}}
    lines = tree(colours)
    for (a, b) in lines["links"]:
        child = memory["nodes"][b]
        if any(p[:len(child)] == child for p in here):
            lines["links"][a, b] = "a"
    return board(grid("word", [*word, *[None] * (size - len(word))], "the word", tones={**{c: "a" for c in range(k)}, **(tones or {})}), grid("out", [str(a).lower() if a is not None else None for a in [*answers, *[None] * (out - len(answers))]], "the answers"), graph=lines, operation=" ".join(op))


def wild_end(e):
    v = e.a
    old = {v.word[:k] for k in range(1, len(v.word) + 1)} & memory["there"]
    new = len(v.word) - len(old)
    add(v.word)
    shared = max(old, key=len) if old else ""
    return f"add {v.word}: go down letter by letter. " + (f"{shared} exists already, so only {plural(new, 'node')} {'is' if new == 1 else 'are'} new." if shared and new else "All of its nodes exist already." if not new else f"No word begins with {v.word[0]} yet, so {'its node is' if new == 1 else 'both nodes are' if new == 2 else f'all {new} nodes are'} new.") + " Mark the end.", shown([v.op, v.word], len(v.word), node=v.word, answers=v.out)


def wild_letter(e):
    v = e.a
    k = memory["k"]
    before = memory["here"]
    here = [p + v.word[k] for p in before if p + v.word[k] in memory["there"]]
    memory["here"], memory["k"] = here, k + 1
    head = f"search {v.word}: begin at the root. " if k == 0 else ""
    c = v.word[k]
    if not before:
        return MERGE
    if not here:
        said = f"{c}: " + ("the node we stand on has no such child." if len(before) == 1 else f"none of the {len(before)} nodes has such a child.") + " No way leads on."
    elif len(before) == 1:
        said = f"{c}: there is such a child, so go down."
    elif len(here) == len(before):
        said = f"{c}: all {len(here)} nodes have such a child, so all of them go down."
    else:
        said = f"{c}: {len(here)} of the {len(before)} nodes {'has' if len(here) == 1 else 'have'} such a child. The other ways end here."
    return head + said, wild_view([v.op, v.word], k + 1, here, before, {k: "now" if here else "bad"}, v.out)


def wild_dot(e):
    v = e.a
    if v.word[memory["k"]] != ".":
        return MERGE
    k = memory["k"]
    before = memory["here"]
    here = [q for p in before for q in memory["below"][p] if q in memory["there"]]
    memory["here"], memory["k"] = here, k + 1
    head = f"search {v.word}: begin at the root. " if k == 0 else ""
    if not before:
        return MERGE
    if not here:
        return head + "A dot: any letter would do, but there is no child at all. No way leads on.", wild_view([v.op, v.word], k + 1, here, before, {k: "bad"}, v.out)
    return (head + f"A dot: any letter fits. So go to ALL children at the same time. Now we stand on {plural(len(here), 'node')}.", wild_view([v.op, v.word], k + 1, here, before, {k: "now"}, v.out),
            ask(f"The next character is a dot. Below us there {'is 1 child' if len(here) == 1 else f'are {len(here)} children'}. Where do we go?", "to all of them", ("to the first one", "Then a word below another child would be missed."), ("to a child named dot", "A dot stands for any letter.")) if len(here) > 1 else None)


def wild_answer(e):
    v = e.a
    here = memory["here"]
    ok = v.out[-1]
    hits = [p for p in here if p in memory["ends"]]
    if ok:
        said = f"The pattern is used up. A word ends at {names(hits)}: true."
    elif here:
        said = "The pattern is used up, but no word ends where we stand: false."
    else:
        said = "We stand nowhere. No stored word matches: false."
    tones = wild_view([v.op, v.word], len(v.word), here, (), None, v.out)
    if ok:
        for p in hits:
            tones["board"]["graph"]["tones"][memory["index"][p]] = "good"
    return said, tones


def wild_done(e):
    memory["here"] = [""]
    return f"All operations are done. The answers: {names([str(a).lower() for a in e.result])}.", shown(["", ""], 0, node="", answers=e.result)


def mads(tones, **values):
    forest(["bad", "dad", "mad", "mud"])
    for w in ("bad", "dad", "mad", "mud"):
        add(w)
    return board(graph=tree(tones), **values)


explain(
    "Word Dictionary with Wildcards", "board", "run",
    plain="Store words. Then answer: does a stored word match this pattern, where a dot stands for any letter?",
    slow="Comparing every pattern with every word: 25 million comparisons of up to 25 letters.",
    idea="Put the words into a tree of letters. For a normal letter there is one way to go. For a dot there are several, so go ALL of them at the same time: remember a list of nodes where we could stand. At the end one of them must carry a mark.",
    recipe=dict(keep="A tree of letters, and all nodes where we could stand now.", start="The root alone.", step="A letter: from each node go to that child, if there is one. A dot: from each node go to all children.",
                why="The list always holds exactly the nodes whose way matches the pattern so far.", answer="true if a word ends at one of the nodes in the list."),
    time="O(length), and at most 26 times as much for each dot", space="O(all letters)", legend=TRIE | {"bad": "this way ends", "now": "we could stand here"},
    why=intro("Walk all ways at once.",
              ("Four words: bad, dad, mad and mud. We search for .ad. The first character is a dot, so any letter fits.", mads({"": "now"})),
              ("So go down to b, d and m at the same time. We do not know yet which way is right, so keep all three.", mads({"b": "now", "d": "now", "m": "now", "": "a"})),
              ("Then a normal letter, a: all three have such a child. The u is left out. After the d, we stand on three nodes with a mark. One would be enough: true.", mads({"": "a", "b": "a", "d": "a", "m": "a", "ba": "now", "da": "now", "ma": "now"}),
               ask("We stand on 3 nodes, and only one of them has a child x. The next letter is x. On how many nodes do we stand then?", 1, (3, "The other two ways end."), (0, "One way goes on."))),
              label="The key insight"),
    notes={"cpp": "children[node] has 26 places. 0 means: no such child.", "java": "Each node has 26 places for children. 0 means: no such child.", "python": "A node is a dict. The key \"end\" marks a word, and it can never be mixed up with a single letter."},
    blocks={
        "start": text("An empty tree", "Only the root."),
        "add": text("Add a word", "Goes down letter by letter and makes the nodes that are missing."),
        "end": text("Mark the end", "Here a stored word ends."),
        "begin": text("Search: begin at the root", "The list of places where we could stand holds only the root."),
        "dot": text("A dot", "Any letter fits, so go to every child of every node in the list."),
        "letter": text("A letter", "Only the nodes that have this child lead on."),
        "answer": text("Does a word end here?", "One marked node among all of them is enough."),
        "done": text("All answers", "In the order of the searches."),
        "io": text("Read the input", "Reads the operations and prints true or false."),
    },
    frames={"start": wild_start, "add": lambda e: MERGE, "end": wild_end, "begin": lambda e: MERGE, "dot": wild_dot, "letter": wild_letter, "answer": wild_answer, "done": wild_done},
    cases=[
        case("Example", "One dot at the front, two at the end.", ["add bad", "add dad", "add mad", "search pad", "search bad", "search .ad", "search b.."]),
        case("Too short, too long", "The pattern must have the same length as the word.", ["add at", "add ant", "search .", "search ..", "search a.t", "search ..."]),
        case("Nothing stored", "Even a dot finds nothing.", ["search .", "add a", "search ."]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Word Search II
# ═════════════════════════════════════════════════════════════════════════════

def on_way(e):
    """The open calls that stand on a letter, and what they spell."""
    open_ = [c for c in e.calls if hasattr(c, "child")]
    return [(c.r, c.c) for c in open_], "".join(c.letter for c in open_)


def hunt(way, node, out, tones=None, dots=None, now="now", **values):
    b = memory["board"]
    marks = {**{s: "a" for s in way[:-1]}, **({way[-1]: now} if way else {}), **(tones or {})}
    links = [(("b", *p), ("b", *q), "a") for p, q in zip(way, way[1:])]
    return board(grid("b", b, "the board", cols=range(len(b[0])), heads=range(len(b)), tones=marks),
                 line_up("out", "the words found", out, memory["found"], {len(out) - 1: "good"} if dots else {}), links=links, graph=tree({**({node: now} if node is not None else {})}, node), **values)


def hunt_start(e):
    v = e.a
    if hasattr(v, "found"):
        return MERGE
    memory.clear()
    forest(v.words, height=28)
    for w in v.words:
        add(w)
    memory.update(board=[list(r) for r in v.board], found=max(1, memory_found(v)))
    return f"Put {f'all {len(v.words)} words' if len(v.words) > 1 else 'the word'} into one tree of letters. Then try every cell of the board as the beginning, and walk over the board and through the tree at the same time.", hunt([], "", [])


def memory_found(v):
    """How many words will be found: only for the size of the picture."""
    b = v.board

    def spell(w, r, c, used):
        if not (0 <= r < len(b) and 0 <= c < len(b[0])) or (r, c) in used or b[r][c] != w[0]:
            return False
        return len(w) == 1 or any(spell(w[1:], r + x, c + y, used | {(r, c)}) for x, y in ((0, 1), (1, 0), (0, -1), (-1, 0)))

    return sum(any(spell(w, r, c, set()) for r in range(len(b)) for c in range(len(b[0]))) for w in v.words)


def hunt_word(e):
    v = e.a
    if len(v.found) == len(e.b.found):
        return MERGE
    way, node = on_way(e)
    memory["ends"].discard(node)
    memory["told"] = node, tuple(way)
    return (f"Row {v.r}, column {v.c}: {v.letter}. The tree has a mark here, so {v.found[-1]} is found! Take the mark away, so that it is not found twice." + (" Below it the tree goes on, so go on as well." if v.child else ""), hunt(way, node, v.found, None, True, "good"))


def hunt_mark(e):
    v = e.a
    way, node = on_way(e)
    kids = [q[-1] for q in memory["below"][node] if q in memory["there"]]
    if memory.get("told") == (node, tuple(way)):
        return MERGE
    head = f"Row {v.r}, column {v.c} holds {v.letter}. "
    if len(way) == 1:
        head += f"A word begins with {v.letter}, so begin here. "
    else:
        head += f"In the tree there is a child {v.letter}, so {node} is the beginning of a word. "
    return (head + f"Which neighbour can come next? Only {names(kids) if len(kids) < 3 else 'one of ' + ', '.join(kids)}.", hunt(way, node, v.found),
            ask(f"We have spelled {node}. In the tree, the node has the {'child' if len(kids) == 1 else 'children'} {names(kids)}. Which neighbours are worth a look?", f"only those with {' or '.join(kids)}", ("all four", "The tree shows that no word goes on with another letter.")) if len(way) == 2 else None)


def hunt_undo(e):
    return MERGE


def hunt_prune(e):
    v = e.a
    way, node = on_way(e)
    if v.child:
        kids = [q[-1] for q in memory["below"][node] if q in memory["there"]]
        return f"{node}: no neighbour leads on with {' or '.join(kids)}. Step back and free the cell.", hunt(way, node, v.found, None, None, "bad")
    shot = hunt(way, node, v.found, None, None, "bad")
    memory["there"].discard(node)
    return (f"Below {node} nothing is left to be found. So cut this node off the tree: nobody will ever walk here again.", shot,
            ask(f"Every word below {node} has been found. What do we do with the node?", "cut it off", ("keep it", "Then we would walk this way again and again, for nothing.")) if len(way) > 1 else None)


def hunt_done(e):
    left = sorted(memory["ends"])
    return ("Every cell has been tried. " + (f"Found, in alphabetical order: {names(e.result)}." if e.result else "No word was found.") + (f" {names(left)} {'is' if len(left) == 1 else 'are'} not on the board." if left else ""), hunt([], None, e.result, answer=" ".join(e.result) if e.result else "EMPTY"))


LAKE = ["oaan", "etae", "ihkr", "iflv"]
WORDS = ["oath", "pea", "eat", "rain"]


def shore(way, node, tones=None, **values):
    forest(WORDS, height=28)
    for w in WORDS:
        add(w)
    links = [(("b", *p), ("b", *q), "a") for p, q in zip(way, way[1:])]
    return board(grid("b", [list(r) for r in LAKE], "the board", tones={**{s: "a" for s in way}, **({way[-1]: "now"} if way else {}), **(tones or {})}), links=links, graph=tree({node: "now"} if node else {}, node), **values)


explain(
    "Word Search II", "board", ("spelled", "walk"),
    plain="A board of letters and a list of words. Which words can you spell by moving from cell to neighbouring cell, without using a cell twice?",
    slow="Searching the whole board anew for each of up to 30,000 words.",
    idea="Search for all words at the same time. Put them into a tree of letters, and walk over the board and down the tree together. A neighbour is worth a look only if the tree has a child with its letter. Then many words are followed with a single walk.",
    recipe=dict(keep="The tree of all words not found yet, and the way on the board.", start="Every cell once, at the root of the tree.", step="Does the tree have this letter below us? Then go there, mark the cell, and ask the four neighbours. A mark in the tree means: a word is found.",
                why="The tree knows every beginning of every word. So a way that is no such beginning ends at once.", answer="All words found, in alphabetical order."),
    time="O(cells · 4 · 3^(length - 1)) in the worst case, much less in practice", space="O(all letters)", legend={"now": "we stand here", "a": "the way", "good": "a word ends here, or is found", "bad": "step back"},
    why=intro("One walk for all words.",
              ("Four words, and so four searches over the whole board? With 30,000 words that would take far too long.", shore([], None)),
              ("Instead, put all words into one tree. Begin at the o: the tree has an o below the root. From there only a leads on, so of all neighbours only the a is interesting.", shore([(0, 0), (0, 1)], "oa")),
              ("And so on, on the board and in the tree at the same time: o, a, t, h. At the h there is a mark: oath is found.", shore([(0, 0), (0, 1), (1, 1), (2, 1)], "oath"),
               ask("We stand on a cell with a k. No word begins with k. What do we do?", "nothing, go on to the next cell", ("look at its neighbours", "No word can come of it."), ("search for k in the tree", "Below the root there is no k, and that settles it."))),
              label="The key insight"),
    notes={"cpp": "A word that is found is cleared in the tree, and empty branches are removed. So the walk gets faster and faster.", "java": "A word that is found is cleared in the tree, and empty branches are removed. So the walk gets faster and faster.", "python": "A word that is found is taken out of the tree, and empty branches are removed. So the walk gets faster and faster."},
    blocks={
        "build": text("One tree for all words", "The last node of each word knows the whole word, so nobody has to put it together again."),
        "start": text("Every cell as the beginning", "Always with the root of the tree."),
        "fits": text("Can a word go on like this?", "Outside the board, a used cell (#), or a letter that the tree does not have here: this way ends."),
        "word": text("Does a word end here?", "Note it and take it out of the tree. The way may still go on to a longer word."),
        "mark": text("Mark the cell", "No cell may be used twice on the same way."),
        "around": text("Ask the neighbours", "The same question one letter further, on the board and in the tree."),
        "undo": text("Free the cell", "Another way may need it."),
        "prune": text("Cut off empty branches", "If nothing is left below this node, it is removed from the tree.", None, "On a board full of a, the same ways would be walked thousands of times without finding anything new."),
        "done": text("In alphabetical order", "Sorted at the end."),
        "io": text("Read the input", "Reads the board and the words. Prints EMPTY if none is found."),
    },
    frames={"build": lambda e: MERGE, "start>": hunt_start, "start": lambda e: MERGE, "fits": lambda e: MERGE, "word": hunt_word, "mark": hunt_mark, "around": lambda e: MERGE, "undo": hunt_undo, "prune": hunt_prune, "done": hunt_done},
    cases=[
        case("Example", "Two of the four words are on the board.", LAKE, WORDS),
        case("One word inside another", "a, ab and abc are found on a single walk.", ["abc"], ["abc", "a", "ab"]),
        case("The same cell twice", "The way would have to go back.", ["ab", "cd"], ["abcb"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Maximum XOR of Two Numbers
# ═════════════════════════════════════════════════════════════════════════════

def code(x):
    return format(x, f"0{memory['bits']}b") if memory["bits"] else ""


def bit_view(x, node, i=None, tones=None, taken="", **values):
    """x: the number looked at. taken: the bits of the partner so far."""
    nums, b = memory["nums"], memory["bits"]
    width = max(1, b)
    mine = [int(c) for c in code(x)] if x is not None and b else [None] * width
    theirs = [int(c) for c in taken] + [None] * (width - len(taken))
    both = [p ^ q if p is not None and q is not None else None for p, q in zip(mine, theirs)]
    marks = {(2, c): "good" for c, z in enumerate(both) if z}
    if taken:
        marks.update({(0, len(taken) - 1): "now", (1, len(taken) - 1): "now"})
    places = [2 ** k for k in range(width - 1, -1, -1)]
    return board(grid("nums", nums, "nums", cols=range(len(nums)), tones={**({i: "now"} if i is not None else {}), **(tones or {})}),
                 grid("bits", [mine, theirs, both], None, cols=places, heads=["number", "partner", "XOR"], tones=marks), graph=tree({node: "now"} if node is not None else {}, node), **values)


def xor_start(e):
    v = e.a
    if hasattr(e.b, "child") or not hasattr(v, "child"):
        return MERGE
    b = v.bits
    memory.clear()
    memory.update(nums=v.nums, bits=b, i=-1, q=0, way="", pair=None)
    codes = [code(x) for x in v.nums] if b else [""]
    keep = dict(memory)
    forest(sorted(set(codes)), end=lambda w: str(int(w, 2)) if w else "", height=36, alphabet="01")
    memory.update(keep)
    if not b:
        return "All numbers are 0. So there is no bit to look at.", bit_view(None, None)
    return f"The largest number has {plural(b, 'bit')}. Every number becomes a way down a tree: from its highest bit to its lowest, 0 or 1 at each step.", bit_view(None, "")


def xor_insert(e):
    v = e.a
    if v.k != 0 or hasattr(v, "best"):
        return MERGE
    memory["i"] += 1
    c = code(v.x)
    old = c in memory["there"]
    add(c)
    return f"{v.x} is {c}. " + ("This way exists already." if old else "Go down this way and make the nodes that are missing."), bit_view(v.x, c, memory["i"])


def xor_choice(e, wished):
    v = e.a
    way = memory["way"]
    c = code(v.x)
    mine = int(c[len(way)])
    memory["way"] = way = way + str(1 - mine if wished else mine)
    worth = 2 ** v.k
    head = f"Look for the best partner of {v.x}, which is {c}. " if len(way) == 1 else ""
    if wished:
        said = f"The bit worth {worth} is a {mine}. We wish for a {1 - mine}, and there is one: go there. That makes {worth} more, together {v.result}."
    else:
        said = f"The bit worth {worth} is a {mine}. We wish for a {1 - mine}, but there is none here. So we must take the {mine}, and this bit brings nothing."
    return (head + said, bit_view(v.x, way, memory["q"], None, way, result=v.result, best=v.best),
            ask(f"The bit of {v.x} is a {mine}. Which way do we want to go?", f"to the {1 - mine}", (f"to the {mine}", "Equal bits give 0 with XOR.")) if wished and len(way) == 1 else None)


def xor_wish(e):
    return xor_choice(e, True) if e.a.result > e.b.result else MERGE


def xor_settle(e):
    return xor_choice(e, False)


def xor_record(e):
    v, b = e.a, e.b
    way = memory["way"]
    partner = int(way, 2) if way else 0
    if v.best > b.best or memory["pair"] is None:
        memory["pair"] = v.x, partner
    new = v.best > b.best
    i = memory["q"]
    memory.update(q=i + 1, way="")
    return f"The way ends at {partner}. So the best partner of {v.x} is {partner}: {v.x} XOR {partner} = {v.result}. " + ("A new record!" if new else f"The record stays {v.best}."), bit_view(v.x, way, i, None, way, best=v.best)


def xor_done(e):
    a, b = memory["pair"]
    nums = memory["nums"]
    first = nums.index(a)
    second = next((k for k, x in enumerate(nums) if x == b and k != first), first)
    return f"Every number has found its best partner. The largest XOR is {a} XOR {b} = {e.result}.", bit_view(a, None, None, {first: "good", second: "good"}, code(b), answer=e.result)


FOUR = [8, 10, 2, 3]


def roots(x, node, taken="", i=None, **values):
    memory.clear()
    memory.update(nums=FOUR, bits=4)
    keep = dict(memory)
    forest(sorted(format(q, "04b") for q in FOUR), end=lambda w: str(int(w, 2)), height=36, alphabet="01")
    memory.update(keep)
    for q in FOUR:
        add(code(q))
    return bit_view(x, node, i, None, taken, **values)


explain(
    "Maximum XOR of Two Numbers", "board", "largest_xor",
    plain="Which two of the numbers give the largest XOR?",
    slow="Trying every pair: 5 billion pairs for 100,000 numbers.",
    idea="A high bit is worth more than all lower ones together. So decide from the highest bit down: wish for a partner whose bit is the opposite, because different bits give 1. A tree of bits shows at once whether anybody has such a bit, given all choices so far.",
    recipe=dict(keep="A tree with the bits of all numbers, the highest bit on top.", start="Put in all numbers.", step="For each number, walk down: to the opposite bit if there is one, otherwise to the same one.",
                why="8 is more than 4 + 2 + 1. So a 1 in a higher bit is always better, whatever the lower bits bring.", answer="The best result over all numbers."),
    time="O(31 · n)", space="O(31 · n)", legend={"now": "we stand here, or this bit", "a": "the way", "good": "a number ends here, or a 1 in the result"},
    why=intro("Always wish for the opposite.",
              ("8, 10, 2 and 3 as ways down a tree, the highest bit first. Numbers with the same first bits share the first part of their way.", roots(None, None)),
              ("The best partner for 8, which is 1000? Its highest bit is a 1. A partner with a 0 there gives a 1 worth 8. That beats everything the lower bits could bring: 4 + 2 + 1 is only 7.", roots(8, "0", "0", 0)),
              ("Next bit: 8 has a 0, so we wish for a 1. But on this side of the tree nobody has one. Then take the 0, there is no choice.", roots(8, "00", "00", 0),
               ask("The number has the bits 1 0 1. Which partner would be perfect?", "0 1 0", ("1 0 1", "Equal bits give only zeros."), ("1 1 1", "Only the middle bit would be different."))),
              ("Then a 1 for the 0 and another 1 for the last 0: we arrive at 3. 8 XOR 3 = 11. Four steps, however many numbers are in the tree.", roots(8, "0011", "0011", 0)),
              label="The key insight"),
    notes={"cpp": "The two children of a node stand side by side in one array: at 2 · node and 2 · node + 1.", "java": "The two children of a node stand side by side in one array: at 2 · node and 2 · node + 1.", "python": "The two children of a node stand side by side in one list: at 2 · node and 2 · node + 1."},
    blocks={
        "start": text("How many bits?", "As many as the largest number has. Then an empty tree with only the root."),
        "insert": text("Put in every number", "From the highest bit to the lowest, making the nodes that are missing."),
        "begin": text("A partner for each number", "Begin at the root again."),
        "wish": text("The opposite bit?", "If somebody has it, go there: this bit of the result is a 1."),
        "settle": text("Otherwise the same bit", "Then this bit of the result is a 0. The way always leads on, because every way ends at a number."),
        "record": text("A new record?", "The result for this number is the best it can get."),
        "done": text("The largest XOR", "The best over all numbers."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"start": xor_start, "insert": xor_insert, "begin": lambda e: MERGE, "wish": xor_wish, "settle": xor_settle, "record": xor_record, "done": xor_done},
    cases=[
        case("Example", "Sometimes the wish comes true, sometimes not.", FOUR),
        case("Equal numbers", "Nobody has an opposite bit.", [5, 5]),
        case("Only a zero", "The number may be its own partner.", [0]),
    ])
