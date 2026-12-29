"""Running through an array while carrying a little information along: votes, products, sums."""
from board import ask, board, graph, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import forget, memory, names, opening, ring
from array_maps import minus, row, seen_tones

# ═════════════════════════════════════════════════════════════════════════════
# Majority Element
# ═════════════════════════════════════════════════════════════════════════════

def camp(e, i=None, tone="good", tones=None, **values):
    v = e.a
    n = len(v.nums)
    size = memory["size"]
    standing = [v.leader] * v.votes
    return board(row(v.nums, tones if tones is not None else seen_tones(i) if i is not None else {}),
                 line_up("camp", "votes: supporters of the leader who are still standing", standing, size, {k: "a" for k in range(min(size, len(standing)))}), leader="nobody" if v.leader is None else v.leader, votes=v.votes, **values)


def vote_start(e):
    count = best = 0
    leader = None
    for x in e.a.nums:
        leader = x if count == 0 else leader
        count += 1 if x == leader else -1
        best = max(best, count)
    memory.update(i=-1, size=best + 1, new=False)
    return "Nobody leads yet, and there are 0 votes. The numbers come one after the other and vote.", camp(e)


def vote_empty(e):
    memory["i"] += 1
    memory["new"] = e.b.votes == 0
    return MERGE


def vote_vote(e):
    v, i = e.a, memory["i"]
    before = e.b.votes
    if memory["new"]:
        said = f"{v.x}: there are no votes left, so {v.x} becomes the new leader, with 1 vote."
    elif v.x == v.leader:
        said = f"{v.x} supports the leader {v.leader}. Votes: {v.votes}."
    else:
        said = f"{v.x} is against the leader {v.leader}. The two cancel each other out, and one vote is gone. Votes: {v.votes}."
    return (said, camp(e, i), ask(f"The leader is {e.b.leader} with {plural(before, 'vote')}, and now comes {v.x}. How many votes are there after that?", v.votes,
                                  (before + 1 if v.votes < before else before - 1, f"{v.x} is {'not ' if v.x != v.leader else ''}the leader."), (before, "Every number changes the votes.")) if not memory["new"] else None)


def duel(nums, tones, left, **values):
    return board(grid("n", nums, "nums", tones=tones), line_up("l", "what is left", left, 5, {k: "good" for k in range(len(left))}), **values)


explain(
    "Majority Element", "board", "majority",
    plain="One value fills more than half of the list. Which one is it?",
    slow="Counting every value with a dictionary works in O(n), but it needs memory for up to 50,000 different values.",
    idea="Let different values cancel each other out in pairs. The majority has more than half of all numbers, so it can never be cancelled completely: at the end, somebody of it is left. "
         "All you need to remember is who leads and by how many votes. This is the Boyer-Moore vote.",
    recipe=dict(keep="The current leader, and how many votes it has left.", start="No leader, 0 votes.", step="No votes left: this number becomes the leader. Then: equal to the leader, one vote more. Different, one vote less.",
                why="Each vote that is lost removes two DIFFERENT numbers. At most one of the two belongs to the majority, so the majority loses at most half of them.",
                answer="The leader at the end."),
    time="O(n)", space="O(1)", legend={"now": "this number", "a": "votes left", "good": "left over", "bad": "cancelled", "out": "done"},
    why=intro("What is left when different things cancel out.",
              ("Seven people, two parties: 2 has four of them, 1 has three. Now let people of DIFFERENT parties leave in pairs, one of each.", duel([2, 2, 1, 1, 1, 2, 2], {}, [])),
              ("Three pairs leave: that takes all three 1s, but only three of the four 2s. One 2 is left over. The majority always outlasts the others.",
               duel([2, 2, 1, 1, 1, 2, 2], {k: "bad" for k in range(6)} | {6: "good"}, [2]), ask("9 numbers, 5 of them are equal. All others are paired off against them. How many of the 5 are left at least?", 1, (0, "There are only 4 others, and each takes one with it."), (5, "Each of the 4 others takes one with it."))),
              ("What if two others, say 1 and 3, cancel each other? Even better for the majority: it loses nobody. So the order of the pairs does not matter.",
               duel([2, 2, 1, 3, 1, 2, 2], {2: "bad", 3: "bad"}, [2, 2, 1, 2, 2])),
              ("And you do not have to look for pairs. Walk through the list and remember only the ones who are still standing: they all have the same value. So a value and a count are enough.",
               duel([2, 2, 1, 1, 1, 2, 2], {0: "good", 1: "good"}, [2, 2], leader=2, votes=2)),
              label="The key insight"),
    notes={"cpp": "leader starts with any value: with 0 votes, the first number replaces it at once.",
           "java": "leader starts with any value: with 0 votes, the first number replaces it at once.",
           "python": "leader starts with None: with 0 votes, the first number replaces it at once."},
    blocks={
        "start": text("Nobody leads", "No votes yet."),
        "empty": text("No votes left?", "Then everybody so far has been cancelled out in pairs, and this number starts anew as the leader.",
                      "What was cancelled contains the majority at most half of the time. So it is still the majority of the rest."),
        "vote": text("Vote", "The same value: one more vote. A different one: one vote is cancelled.",
                     None, "Resetting the votes instead of lowering them by one would let a short run at the end win."),
        "done": text("Who is left", "The task promises that there is a majority, so it is the leader. Without that promise, one more pass would have to count it."),
        "io": text("Read the input", "Reads the list and prints the majority."),
    },
    frames={"start": opening("votes")(vote_start), "empty": vote_empty, "vote": vote_vote,
            "done": lambda e: (f"All numbers have voted. {e.result} is still standing, so it is the majority.", camp(e, tones={k: "good" if x == e.result else "out" for k, x in enumerate(e.b.nums)}, answer=e.result))},
    cases=[
        case("Example", "The leader changes twice on the way.", [2, 2, 1, 1, 1, 2, 2]),
        case("Three different values", "The others cancel each other as well.", [3, 1, 3, 2, 3]),
        case("One number", "It is its own majority.", [5]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Product of Array Except Self
# ═════════════════════════════════════════════════════════════════════════════

def factors(e, i=None, side=None, **values):
    v = e.a
    n = len(v.nums)
    tones = {}
    if i is not None:
        tones = {k: "a" for k in range(i)} if side == "left" else {k: "b" for k in range(i + 1, n)}
        tones[i] = "now"
    done = {} if i is None else {k: "base" for k in (range(i) if side == "left" else range(i))} if side == "left" else {**{k: "base" for k in range(i)}, **{k: "good" for k in range(i + 1, n)}}
    return board(row(v.nums, tones), grid("out", v.out, "out", cols=range(n), tones={**done, **({i: "now"} if i is not None else values.pop("tones", {}))}), **({"now": ("out", i)} if i is not None else {}), **values)


def factor(x):
    return f"({x})" if x < 0 else x


def prod_left(e):
    if e.alone:
        return MERGE
    v, i = e.a, e.a.i
    before = e.b.before if hasattr(e.b, "before") else 1
    said = f"Place {i}: the product of everything to the LEFT of {v.nums[i]} is {before}" + (" (nothing yet, so 1)" if i == 0 else "") + f". Write it down. Then take {v.nums[i]} into the product: {before} · {factor(v.nums[i])} = {v.before}."
    return (said, factors(e, i, "left", formula=f"out[{i}]@now = {before}@now", before=v.before),
            ask(f"Everything to the left of place {i} multiplies to what?", before, (v.before, f"That includes {v.nums[i]} itself."), (v.nums[i], "That is the number itself. It must not be in the product."), (0, "An empty product is 1, so that it changes nothing.")) if v.before != before or i else None)


def prod_right(e):
    if e.alone:
        return MERGE
    v, i = e.a, e.a.i
    after, left = e.b.after, e.b.out[i]
    said = f"Back again, place {i}: everything to the RIGHT of {v.nums[i]} multiplies to {after}" + (" (nothing, so 1)" if i == len(v.nums) - 1 else "") + f". Left part times right part: {left} · {factor(after)} = {v.out[i]}."
    return (said, factors(e, i, "right", formula=f"out[{i}]@now = {left}@a × {after}@b = {v.out[i]}@now", after=v.after),
            ask(f"Place {i} holds the left product {left}. The product of everything to its right is {after}. What is the answer there?", v.out[i],
                (left + after, "Multiply the two parts."), (left * after * v.nums[i], f"{v.nums[i]} itself must be left out.")))


def split_row(tones, marks=None, **values):
    return board(grid("n", [2, 5, 3, 4], "nums", cols=range(4), tones=tones), **values)


explain(
    "Product of Array Except Self", "board", "product_except_self",
    plain="For every number: what do you get if you multiply all the OTHERS? Without dividing.",
    slow="Multiplying all others anew for each place: 10 billion multiplications for 100,000 numbers.",
    idea="Everything except this number is: what stands to its left, times what stands to its right. Both products can be carried along: one walk from the left writes down the left parts, "
         "one walk from the right multiplies the right parts onto them.",
    recipe=dict(keep="One running product, first of all numbers to the left, then of all numbers to the right.", start="An empty product is 1.", step="Write the running product into the box (or multiply it onto the box), THEN take in the number itself.",
                why="Left part and right part together contain every number except this one, each exactly once.", answer="The boxes after the second walk."),
    time="O(n)", space="O(1) besides the answer", legend={"now": "this place", "a": "to its left", "b": "to its right", "base": "left product", "good": "finished"},
    why=intro("Cut the list at this place.",
              ("What is the product of everything except 3? The first idea: multiply all, then divide by 3. But dividing is not allowed, and with a 0 in the list it would fail.", split_row({2: "now"}, product="2 · 5 · 4 = 40")),
              ("Look at it differently: 3 cuts the list into two parts. On its left 2 · 5 = 10, on its right 4. Together 10 · 4 = 40.", split_row({0: "a", 1: "a", 2: "now", 3: "b"}, left=10, right=4),
               ask("Now for the 5: on its left 2, on its right 3 and 4. What is the product without the 5?", 24, (120, "That includes the 5."), (12, "The 2 on its left is missing."))),
              ("Walking from the left, the left product is always there for free: 1, then 2, then 10, then 30. Each step multiplies one more number onto it.", split_row({0: "a", 1: "a", 2: "a", 3: "now"}, left_products="1, 2, 10, 30")),
              ("The same from the right: 1, 4, 12, 60. Two walks, and every place has both of its parts.", split_row({0: "now", 1: "b", 2: "b", 3: "b"}, right_products="1, 4, 12, 60")),
              label="The key insight"),
    notes={"cpp": "long long: the products can have up to 19 digits.", "java": "long: the products can have up to 19 digits.", "python": "range(n - 1, -1, -1) counts down from the last place to 0."},
    blocks={
        "start": text("Two empty products", "before and after start at 1, because multiplying by 1 changes nothing.", None, "Starting at 0 would make every product 0."),
        "left": text("From the left", "Writes down the product of everything before this place. Only then does the number itself join.",
                     None, "In the other order, the number itself would be part of its own answer."),
        "right": text("From the right", "Multiplies the product of everything after this place onto the box.",
                      "The box holds the left part already. Left times right is everything except the number itself."),
        "done": text("Both parts are in", "Every box has its left and its right part."),
        "io": text("Read the input", "Reads the list and prints the products."),
    },
    frames={"start": forget(lambda e: ("Every box of out will hold the product of all other numbers. First walk: from left to right.", factors(e))), "left": prod_left, "right": prod_right,
            "done": lambda e: (f"Done: {' '.join(map(str, e.result))}. No division, and only two walks.", factors(e, tones={k: "good" for k in range(len(e.b.nums))}))},
    cases=[
        case("Example", "Four numbers, two walks.", [1, 2, 3, 4]),
        case("With a zero", "Only the place of the 0 itself gets something else than 0.", [-1, 2, 0, -3]),
        case("Two zeros", "Every product contains a 0.", [0, 0]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Range Sum Query 2D
# ═════════════════════════════════════════════════════════════════════════════

def plates(matrix, sums, m_tones=None, s_tones=None, **values):
    rows, cols = len(matrix), len(matrix[0])
    return board(grid("matrix", matrix, "matrix", cols=range(cols), heads=range(rows), tones=m_tones),
                 grid("sum", sums, "sum: everything above and to the left (row 0 and column 0 stay empty: 0)", cols=range(cols + 1), heads=range(rows + 1), tones=s_tones), **values)


def plate_table(e):
    if not hasattr(e.a, "sums"):
        return MERGE
    memory["m"] = e.a.matrix
    memory["k"] = -1
    return "The box sum[r][c] will hold the sum of the first r rows and first c columns of the matrix: a rectangle that starts at the top left corner.", plates(e.a.matrix, [[0] * len(e.a.sums[0])] + [[0] + [None] * (len(e.a.sums[0]) - 1) for _ in e.a.matrix],
                                                                                                                                                          None, {**{(0, c): "base" for c in range(len(e.a.sums[0]))}, **{(r, 0): "base" for r in range(len(e.a.sums))}})


def plate_fill(e):
    v = e.a
    r, c, s = v.r, v.c, v.sums
    shown = [[x if i <= r or i == r + 1 and j <= c + 1 or j == 0 else None for j, x in enumerate(line)] for i, line in enumerate(s)]
    x, up, left, twice = v.matrix[r][c], s[r][c + 1], s[r + 1][c], s[r][c]
    total = s[r + 1][c + 1]
    here = f"Rectangle down to row {r}, column {c}: this cell {x}"
    if r and c:
        said = f"{here}, plus the one above ({up}), plus the one to the left ({left}). Their common part {twice} was counted twice, so take it off once: {total}."
    elif r or c:
        said = f"{here}, plus the rectangle {f'above ({up})' if r else f'to the left ({left})'}. {'To the left' if r else 'Above'} there is nothing, so the extra {'column' if r else 'row'} gives 0. Together {total}."
    else:
        said = f"{here}, and nothing above or to the left. That makes {total}."
    return (said,
            plates(v.matrix, shown, {**{(i, j): "a" for i in range(r + 1) for j in range(c + 1)}, (r, c): "now"}, {(r + 1, c + 1): "now", (r, c + 1): "a", (r + 1, c): "b", (r, c): "c"}, now=("sum", r + 1, c + 1),
                   formula=f"{x} + {up}@a + {left}@b - {twice}@c = {total}@now"),
            ask(f"The cell is {x}. Above: {up}, to the left: {left}, common part: {twice}. What goes into the box?", total, (x + up + left, "The common part has been counted twice."), (x + up + left - 2 * twice, "Take the common part off only once."),
                (up + left - twice, "The cell itself is missing.")) if twice else None)


def plate_ask(e):
    v = e.a
    s, m = v.sums, memory["m"]
    r1, c1, r2, c2 = v.r1, v.c1, v.r2, v.c2
    inside = {(r, c): "good" for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)}
    memory["k"] += 1
    said = f"Question {memory['k'] + 1}: the sum from ({r1}, {c1}) to ({r2}, {c2}). Take the big rectangle {v.whole}, "
    if r1 and c1:
        said += f"minus the part above {v.above}, minus the part to the left {v.left}. The corner {v.corner} went off twice, so add it back: {e.result}."
    elif r1 or c1:
        said += f"minus the part {f'above {v.above}' if r1 else f'to the left {v.left}'}. {'To the left' if r1 else 'Above'} there is nothing to cut off. That leaves {e.result}."
    else:
        said += "and nothing has to be cut off: it begins at the top left corner itself."
    return (said,
            plates(m, s, inside, {(r2 + 1, c2 + 1): "now", (r1, c2 + 1): "a", (r2 + 1, c1): "b", (r1, c1): "c"}, formula=f"{v.whole}@now - {v.above}@a - {v.left}@b + {v.corner}@c = {e.result}", answer=e.result),
            ask(f"Big rectangle {v.whole}, part above {v.above}, part to the left {v.left}, corner {v.corner}. What is the sum inside?", e.result, (v.whole - v.above - v.left, "The corner was taken off twice. Add it back once."),
                (v.whole - v.above, "The part to the left has to go as well.")) if v.corner else None)


def lawn(tones, **values):
    return board(grid("g", [[1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1]], "a lawn, one coin on every tile", tones=tones), **values)


def block(r1, c1, r2, c2, tone):
    return {(r, c): tone for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)}


explain(
    "Range Sum Query 2D", "board", ("corner_sums", "ask"),
    plain="A table of numbers, and many questions of the kind: what is the sum inside this rectangle?",
    slow="Adding up every rectangle anew: up to 90,000 cells for each of 100,000 questions, 9 billion steps.",
    idea="Prepare once: for every cell, the sum of the whole rectangle from the top left corner to it. Then every question is answered with just four of these sums: the big rectangle, minus the part above, "
         "minus the part to the left, plus the corner that was taken off twice.",
    recipe=dict(keep="One sum for each cell: everything above and to the left of it, including itself.", start="An extra row and an extra column of zeros, for rectangles at the edge.",
                step="Cell + sum above + sum to the left - their common part.", why="Any rectangle is a big one from the corner, with two strips cut off.", answer="Four boxes for each question."),
    time="O(cells + questions)", space="O(cells)", legend={"now": "this rectangle", "a": "the part above", "b": "the part to the left", "c": "their common part", "good": "what is asked for", "base": "empty, 0"},
    why=intro("Cut strips off a big rectangle.",
              ("How many coins lie on the green part? Counting them works. But somebody asks 100,000 such questions about a big lawn.", lawn(block(1, 1, 2, 3, "good"))),
              ("Suppose you know the big rectangle from the top left corner: 12. The green part is what remains when you cut off the strip above (4) and the strip on the left (3).", lawn({**block(1, 1, 2, 3, "good"), **block(0, 0, 0, 3, "a"), **block(0, 0, 2, 0, "b")}, big=12, above=4, left=3)),
              ("12 - 4 - 3 = 5. But there are 6 green tiles! The corner belongs to both strips, so it was cut off twice. Add it back once: 5 + 1 = 6.",
               lawn({**block(1, 1, 2, 3, "good"), **block(0, 1, 0, 3, "a"), **block(1, 0, 2, 0, "b"), (0, 0): "c"}, sum="12 - 4 - 3 + 1 = 6"),
               ask("Big rectangle 20, strip above 8, strip on the left 5, their common corner 2. What is the rest?", 9, (7, "The corner was cut off twice. Add it back."), (5, "The corner has to be added, not subtracted."))),
              ("All four numbers belong to rectangles that start at the top left corner. There is only one of those for each cell, so compute them all once. After that, every question takes 4 looks.",
               lawn({(2, 3): "now", (0, 3): "a", (2, 0): "b", (0, 0): "c"})),
              label="The key insight"),
    notes={"cpp": "The table is one larger in both directions. So sum[r1] is the row ABOVE the rectangle, even at the edge.",
           "java": "The table is one larger in both directions. So sum[r1] is the row ABOVE the rectangle, even at the edge.",
           "python": "The table is one larger in both directions. So sums[r1] is the row ABOVE the rectangle, even at the edge."},
    blocks={
        "table": text("A table with an extra edge", "One row and one column more than the matrix, filled with 0.", "Rectangles at the edge have nothing above or to the left. With the zeros they need no special case."),
        "walk": text("Cell by cell", "From top to bottom and from left to right, so that everything above and to the left is finished."),
        "fill": text("Add, and take off the overlap", "The sum above plus the sum to the left count their common part twice. Take it off once and add the cell."),
        "ready": text("Prepared", "From now on the matrix is not needed any more."),
        "ask": text("Four looks per question", "The big rectangle, minus the strip above, minus the strip on the left, plus the corner.",
                    None, "Forgetting to add the corner back is the classic mistake: it was taken off with both strips."),
        "io": text("Read the input", "Reads the matrix, prepares the table, and answers the questions."),
    },
    frames={"table": forget(plate_table), "walk": lambda e: MERGE, "fill": plate_fill,
            "ready": lambda e: ("The table is ready. It was filled once, and now every question takes only four looks.", plates(e.b.matrix, e.b.sums)), "ask": plate_ask},
    cases=[
        case("Example", "Three questions about one matrix.", [[3, 0, 1], [5, 6, 3], [1, 2, 0]], [(0, 0, 1, 1), (1, 1, 2, 2), (0, 0, 2, 2)]),
        case("Negative numbers", "They work in just the same way.", [[2, -1], [-3, 4]], [(1, 0, 1, 1), (0, 1, 1, 1)]),
        case("One row", "Then it is the usual sum of a piece of a list.", [[4, 1, 5, 2]], [(0, 1, 0, 2)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Range Addition
# ═════════════════════════════════════════════════════════════════════════════

def steps_row(e, c_tones=None, o_tones=None, moves=None, **values):
    n = e.a.n
    out = list(getattr(e.a, "out", []))
    return board(grid("change", e.a.change, "change: by how much the height changes here", cols=range(n + 1), tones=c_tones),
                 grid("out", out + [None] * (n + 1 - len(out)), "out: the height at each place", cols=range(n + 1), tones={**{n: "out"}, **(o_tones or {})}), **values)


def add_mark(e):
    if e.alone:
        return MERGE
    v = e.a
    l, r, x = v.left, v.right, v.value
    end = "That is behind the last place, so it has no effect, but the extra box saves a special case." if r + 1 == v.n else f"From place {r + 1} on it is over."
    return (f"Add {x} from place {l} to place {r}. Only two marks: {x:+d} at the beginning, {-x:+d} right AFTER the end. {end}",
            steps_row(e, {**{k: "a" for k in range(l, r + 1)}, l: "now", r + 1: "c"}),
            ask(f"{x} is added from place {l} to place {r}. Where does the second mark, {-x:+d}, go?", f"place {r + 1}", (f"place {r}", f"Place {r} still gets the {x}. The change comes after it."), (f"place {l}", "That is where it begins.")))


def add_walk(e):
    if e.alone:
        return MERGE
    v, i = e.a, e.a.i
    before = getattr(e.b, "height", 0)
    d = v.change[i]
    return (f"Place {i}: " + (f"the change here is {d:+d}. " if d else "nothing changes here. ") + (f"The height goes from {before} to {v.height}." if d else f"The height stays {v.height}."),
            steps_row(e, {**{k: "out" for k in range(i)}, i: "a"}, {**{k: "good" for k in range(i)}, i: "now"}, links=[(("change", i), ("out", i), "a")], now=("out", i), formula=f"{before} + {d}@a = {v.height}@now".replace("+ -", "- ")),
            ask(f"The height is {before}, and the change at place {i} is {f'{d:+d}' if d else 0}. What is the height there?", v.height, (d, "The change is added to the height so far."), (before, "The change has to be added.")))


def hill(change, out, c_tones=None, o_tones=None, **values):
    return board(grid("c", change, "marks", cols=range(6), tones=c_tones), grid("o", out, "height", cols=range(6), tones=o_tones), **values)


explain(
    "Range Addition", "board", "final_array",
    plain="A list starts with zeros. Many commands say: add this value to all places from here to there. What does the list look like at the end?",
    slow="Carrying out every command place by place: up to 100,000 · 100,000 = 10 billion additions.",
    idea="Do not touch the places in between. Only mark where something CHANGES: plus the value at the beginning, minus the value right after the end. At the end, walk once from left to right and add up the changes: "
         "the running sum is the height at each place.",
    recipe=dict(keep="One number for each place: by how much the height changes there.", start="No changes, so everything is flat at 0.", step="For each command two marks: +v at the beginning, -v right after the end. Then one walk that adds up the marks.",
                why="At a place in between, the beginning has been added and the end not yet. Everywhere else the two cancel out, or neither has come.", answer="The running sum at each place."),
    time="O(n + commands)", space="O(n)", legend={"now": "beginning, or this place", "c": "right after the end", "a": "the places it covers, or the mark being read", "good": "finished", "out": "done"},
    why=intro("Mark the changes, not the values.",
              ("Add 3 to places 1 to 3. The slow way touches every place in between. For long pieces and many commands that is far too much.", hill([None] * 6, [0, 3, 3, 3, 0, 0], None, {1: "a", 2: "a", 3: "a"})),
              ("Think of a walk along this list. At place 1 you go UP by 3. Then it stays flat. At place 4 you go DOWN by 3. Only two places are special!", hill([0, 3, 0, 0, -3, 0], [0, 3, 3, 3, 0, 0], {1: "now", 4: "c"}, {1: "a", 2: "a", 3: "a"}),
               ask("2 is added to places 0 to 2. Where do you go down again?", "place 3", ("place 2", "Place 2 still belongs to it. You go down after it."), ("place 0", "That is where you go up."))),
              ("A second command, add 1 to places 2 to 4, gives two more marks: +1 at 2 and -1 at 5. Marks of different commands are simply added up.", hill([0, 3, 1, 0, -3, -1], [None] * 6, {2: "now", 5: "c"})),
              ("At the very end, one walk from the left: 0, then +3, then +1, and so on. The running sum gives every height: 0 3 4 4 1 0.", hill([0, 3, 1, 0, -3, -1], [0, 3, 4, 4, 1, 0], None, {k: "good" for k in range(6)})),
              label="The key insight"),
    notes={"cpp": "change has n + 1 places, so change[right + 1] exists even when a command goes to the end.",
           "java": "change has n + 1 places, so change[right + 1] exists even when a command goes to the end.",
           "python": "change has n + 1 places, so change[right + 1] exists even when a command goes to the end."},
    blocks={
        "start": text("No changes yet", "One place more than the list, for commands that go to the very end."),
        "mark": text("Two marks per command", "Up at the beginning, down right after the end. How long the piece is does not matter.",
                     None, "Putting the second mark AT the end instead of after it would leave out the last place."),
        "add": text("One walk", "Adds up the changes. The running sum is the value at each place."),
        "done": text("The final list", "All commands were carried out with a single walk."),
        "io": text("Read the input", "Reads n and the commands, and prints the list."),
    },
    frames={"start": forget(lambda e: (f"{plural(e.a.n, 'place')}, all 0. We will only write down where the height changes. The extra box at the end is for commands that reach the last place.", steps_row(e))),
            "mark": add_mark, "add": add_walk,
            "done": lambda e: (f"The final list is {' '.join(map(str, e.result))}.", steps_row(e, None, {k: "good" for k in range(e.b.n)}))},
    cases=[
        case("Example", "Three commands that overlap.", 5, [(1, 3, 2), (2, 4, 3), (0, 2, -2)]),
        case("Everything", "The end lies behind the last place.", 4, [(0, 3, 5)]),
        case("Back to zero", "The second command undoes the first one.", 4, [(1, 2, 7), (1, 2, -7)]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Maximum Subarray
# ═════════════════════════════════════════════════════════════════════════════

def purse(e, i, piece=(), tones=None, here_tones=None, **values):
    n = len(e.a.nums)
    held = memory["here"]
    marks = {**{k: "a" for k in piece}, **({i: "now"} if i is not None else {})}
    return board(row(e.a.nums, tones if tones is not None else marks), grid("here", held + [None] * (n - len(held)), "here: the best sum of a piece that ends exactly at this place", cols=range(n),
                                                                           tones=here_tones or ({i: "now"} if i is not None else {})), **values)


def purse_start(e):
    x = e.a.nums[0]
    memory.update(here=[x], start=0, best=(0, 0))
    return f"The first number is {x}. The only piece that ends here is {x} itself. That is also the best one so far.", purse(e, 0, best=x)


def purse_choose(e):
    v, i = e.a, e.a.i
    x, before = v.nums[i], e.b.here
    joined = before + x
    fresh = x > joined
    if fresh:
        memory["start"] = i
    memory["here"].append(v.here)
    piece = range(memory["start"], i + 1)
    better = v.here > e.b.best
    if better:
        memory["best"] = memory["start"], i
    said = f"{x}: continue the piece before it ({minus(x, -before)} = {joined}) or start anew ({x})? "
    said += f"What came before has the sum {before}, which only pulls it down. Start anew: {v.here}." if fresh else f"What came before helps: {v.here}." if before > 0 else f"Both give the same: {v.here}."
    said += " A new record." if better else f" The record stays {e.b.best}."
    return (said, purse(e, i, piece, formula=f"max( {x} , {before}@a {'+' if x >= 0 else '-'} {abs(x)} ) = {v.here}@now", now=("here", i), links=[(("here", i - 1), ("here", i), "a")], best=max(v.here, e.b.best)),
            ask(f"The best piece that ends right before {x} has the sum {before}. What is the best piece that ends at {x}?", v.here, (min(x, joined), "Take the larger of the two: start anew, or continue."), (x if not fresh else before, "Continuing is better." if not fresh else f"The piece has to end at {x}, so {x} must be in it.")))


def purse_done(e):
    a, b = memory["best"]
    return (f"All places are done. The record is {e.result}, from the piece {' '.join(map(str, e.b.nums[a:b + 1]))}.",
            purse(e, None, tones={k: "good" for k in range(a, b + 1)}, here_tones={b: "good"}, answer=e.result))


def trip(tones, here, marks=None, **values):
    return board(grid("n", [4, -6, 3, 2], "nums", cols=range(4), tones=tones), grid("h", here, "the best sum that ends here", cols=range(4), tones=marks), **values)


explain(
    "Maximum Subarray", "board", "max_subarray",
    plain="Which piece of neighbours in the list has the largest sum?",
    slow="Trying every beginning and every end: 5 billion pieces for 100,000 numbers.",
    idea="Walk through the list and ask at each number: what is the best piece that ENDS here? There are only two choices: append this number to the best piece before it, or start anew. "
         "If what came before is negative, it only does harm, so drop it. This is Kadane's algorithm.",
    recipe=dict(keep="The best sum of a piece that ends here, and the best sum seen anywhere.", start="The first number alone.", step="here = the larger of: this number alone, or here + this number. Then compare it with the record.",
                why="The best piece of the whole list ends somewhere, and at that place it is the best one that ends there.", answer="The record."),
    time="O(n)", space="O(1)", legend={"now": "this number", "a": "the piece that ends here", "good": "the best piece", "bad": "only pulls down"},
    why=intro("When to let go of the past.",
              ("The list 4, -6, 3, 2. Start with 4: the best piece that ends here is 4.", trip({0: "now"}, [4, None, None, None], {0: "now"})),
              ("Then comes -6. A piece that ends at -6 has to contain it. Together with the 4 that makes -2, alone it would be -6. So -2 is the best here.", trip({0: "a", 1: "now"}, [4, -2, None, None], {1: "now"})),
              ("Now 3. Should the piece before it come along? It has the sum -2. With it: 1. Without it: 3. A negative past only does harm. Let it go and start anew.", trip({0: "bad", 1: "bad", 2: "now"}, [4, -2, 3, None], {1: "bad", 2: "now"}),
               ask("The best sum that ends right before a number is -2. The number is 3. What is the best sum that ends at the 3?", 3, (1, "Starting anew gives more than -2 + 3."), (5, "-2 has to be added, not subtracted."))),
              ("Then 2: the piece before it is worth 3, so it is welcome. 3 + 2 = 5. That is the best sum of all. One walk, two numbers to remember.", trip({2: "good", 3: "good"}, [4, -2, 3, 5], {3: "good"}, best=5)),
              label="The key insight"),
    notes={"cpp": "Both start with nums[0], not with 0: a piece must have at least one number.", "java": "Both start with nums[0], not with 0: a piece must have at least one number.",
           "python": "Both start with nums[0], not with 0: a piece must have at least one number."},
    blocks={
        "start": text("The first number", "It is the only piece so far.", None, "Starting the record with 0 would be wrong for a list of negative numbers."),
        "choose": text("Continue or start anew", "The number alone, or together with the best piece that ended right before it.",
                       "A piece that ends here either consists of this number alone, or it is a piece that ended one place earlier plus this number."),
        "best": text("A new record?", "The best piece may have ended earlier, so the record is kept separately.",
                     None, "Returning here instead of best would only look at pieces that end at the last number."),
        "done": text("The record", "Every place has been the end once."),
        "io": text("Read the input", "Reads the list and prints the largest sum."),
    },
    frames={"start": opening("here")(purse_start), "choose": purse_choose, "best": lambda e: MERGE, "done": purse_done},
    cases=[
        case("Example", "The best piece is 4, -1, 2, 1.", [-2, 1, -3, 4, -1, 2, 1, -5, 4]),
        case("All negative", "The best piece is the largest number alone.", [-3, -1, -2]),
        case("All positive", "Then the whole list is the best piece.", [2, 1, 3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Maximum Circular Subarray
# ═════════════════════════════════════════════════════════════════════════════

def wheel(nums, tones=None, edges=None, subs=None):
    n = len(nums)
    spots = [(.5, .5)] if n == 1 else ring(n)
    links = [(k, (k + 1) % n, None) for k in range(n)] if n > 2 else [(0, 1, None)] if n == 2 else []
    return graph([(x, y, v) for (x, y), v in zip(spots, nums)], links, tones, edges, subs, height=170)


def scan(e, i=None, high=(), low=(), tones=None, **values):
    v = e.a
    marks = tones if tones is not None else {**{k: "a" for k in high}, **{k: "c" for k in low if k not in high}, **({i: "now"} if i is not None else {})}
    cells = [[None if i is None and tones is None and "best" not in values else v.high, v.best], [None if i is None and tones is None and "best" not in values else v.low, v.worst]]
    return board(grid("state", cells, "the best and the worst piece", cols=["here", "ever"], heads=["highest", "lowest"], tones={(0, 0): "a", (1, 0): "c"} if i is not None else {}), graph=wheel(v.nums, marks, subs={k: "low" for k in low}), total=v.total, **values)


def ring_start(e):
    memory.update(i=-1, h=0, l=0, best=(0, 0), worst=(0, 0))
    return "The numbers stand in a circle: after the last one comes the first one again. We walk around once and look for the piece with the highest sum AND the piece with the lowest sum.", scan(e)


def ring_high(e):
    memory["i"] += 1
    i = memory["i"]
    if e.a.x > e.b.high + e.a.x:
        memory["h"] = i
    if e.a.best > e.b.best:
        memory["best"] = memory["h"], i
    memory["was"] = e.b.high, e.b.best
    return MERGE


def ring_low(e):
    v, i = e.a, memory["i"]
    if v.x < e.b.low + v.x:
        memory["l"] = i
    if v.worst < e.b.worst:
        memory["worst"] = memory["l"], i
    old_high, old_low = memory["was"][0], e.b.low
    return (f"{v.x}: highest sum that ends here: {f'continue from {old_high}, ' if old_high > 0 and i else ''}{v.high}. Lowest sum that ends here: {f'continue from {old_low}, ' if old_low < 0 and i else ''}{v.low}. "
            f"Records: highest {v.best}, lowest {v.worst}. All numbers so far add up to {v.total}.",
            scan(e, i, range(memory["h"], i + 1), range(memory["l"], i + 1)),
            ask(f"The lowest sum that ends right before {v.x} is {old_low}. What is the lowest sum that ends at {v.x}?", v.low, (max(v.x, old_low + v.x), "Take the smaller of the two: start anew, or continue."), (old_low, f"The piece has to end at {v.x}.")) if i else None)


def ring_negative(e):
    if not e.returned:
        return MERGE
    a, b = memory["best"]
    return (f"Even the highest sum, {e.result}, is negative. So all numbers are. \"All minus the lowest piece\" would leave nothing, and an empty piece is not allowed. The answer is {e.result}.",
            scan(e, tones={k: "good" for k in range(a, b + 1)}, best=e.a.best, answer=e.result))


def ring_done(e):
    v = e.b
    n = len(v.nums)
    around = v.total - v.worst
    a, b = memory["best"]
    c, d = memory["worst"]
    wrap = around > v.best
    keep = {k: "good" for k in range(n) if not c <= k <= d} if wrap else {k: "good" for k in range(a, b + 1)}
    cut = {k: "bad" for k in range(c, d + 1)} if wrap else {}
    return (f"Without passing the seam: at most {v.best}. Passing it: everything ({v.total}) minus the lowest piece ({v.worst}) = {around}. "
            + (f"The second is larger: leave out the red part, and the green rest runs around the seam. The answer is {e.result}." if wrap else f"The answer is the larger one, {e.result}."),
            scan(e, tones={**keep, **cut}, best=v.best, answer=e.result),
            ask(f"All numbers add up to {v.total}, and the lowest piece is {v.worst}. What is the rest worth?", around, (v.total + v.worst, "Leaving something out means subtracting it."), (v.total, "The lowest piece has to be left out.")))


def disc(tones, **values):
    return board(graph=wheel([4, -5, 1, 2, -1, 3], tones), **values)


explain(
    "Maximum Circular Subarray", "board", "max_circular",
    plain="The numbers stand in a circle. Which piece of neighbours has the largest sum? It may run from the end of the list on into its beginning.",
    slow="Starting Maximum Subarray anew at every place of the circle: 10 billion steps for 100,000 numbers.",
    idea="A piece either stays inside the list, then it is the normal Maximum Subarray. Or it runs over the end, then what it LEAVES OUT is a normal piece in the middle. To get the most, leave out the piece with "
         "the lowest sum. So find the highest and the lowest piece in one walk, and compare.",
    recipe=dict(keep="The highest and the lowest sum that end here, the records of both, and the sum of everything.", start="Both records are the first number.", step="Continue or start anew: once for the highest, once for the lowest.",
                why="What is taken and what is left out always add up to the total. So the largest rest belongs to the smallest gap.", answer="The larger one of: highest piece, and total - lowest piece. If all numbers are negative: the highest piece."),
    time="O(n)", space="O(1)", legend={"now": "this number", "a": "highest piece that ends here", "c": "lowest piece that ends here", "good": "the best piece", "bad": "left out"},
    why=intro("Look at what is left out.",
              ("Six numbers in a circle, read clockwise from the top: 4, -5, 1, 2, -1, 3. Which piece is the best?", disc({})),
              ("Inside the list, the best is 1 + 2 - 1 + 3 = 5. That is the normal Maximum Subarray.", disc({2: "good", 3: "good", 4: "good", 5: "good"}, sum=5)),
              ("But a piece may pass the seam at the top: 1, 2, -1, 3 and then 4 again. That makes 9. How do you find such pieces?", disc({2: "good", 3: "good", 4: "good", 5: "good", 0: "good"}, sum=9)),
              ("Look at the gap: only -5 is left out. Everything together is 4, and 4 - (-5) = 9. The gap is a normal piece, without a seam. So look for the LOWEST piece, and leave it out.",
               disc({0: "good", 1: "bad", 2: "good", 3: "good", 4: "good", 5: "good"}, all=4, gap=-5, rest=9), ask("All numbers add up to 10, and the lowest piece has the sum -4. What is the best piece that passes the seam?", 14, (6, "Leaving out -4 means subtracting -4."), (10, "Leaving out the negative piece makes it larger."))),
              label="The key insight"),
    notes={"cpp": "The largest sum is 100,000 · 10,000 = 10^9, which still fits into an int.", "java": "The largest sum is 100,000 · 10,000 = 10^9, which still fits into an int.",
           "python": "Both searches run in the same loop, so the list is read only once."},
    blocks={
        "start": text("Two searches at once", "One for the highest piece, one for the lowest, and the sum of everything."),
        "high": text("The highest piece", "Exactly as in Maximum Subarray: continue or start anew, whichever is larger."),
        "low": text("The lowest piece", "The same with the smaller choice. It is the best candidate to be left out."),
        "negative": text("Only negative numbers?", "Then the lowest piece is the whole circle, and leaving it out would leave nothing.",
                         None, "Without this test the answer would be 0, the sum of an empty piece."),
        "done": text("Inside or around", "The highest piece, or everything without the lowest one."),
        "io": text("Read the input", "Reads the list and prints the largest sum."),
    },
    frames={"start": opening("worst")(ring_start), "high": ring_high, "low": ring_low, "negative": ring_negative, "done": ring_done},
    cases=[
        case("Example", "The best piece runs around the seam and leaves out -3.", [5, -3, 2, 4]),
        case("Inside the list", "Here the seam does not help.", [-2, 3, 1, -4]),
        case("All negative", "The special case.", [-3, -2, -3]),
    ])
