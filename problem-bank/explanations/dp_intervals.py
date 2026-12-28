"""Dynamic programming on intervals: the answer for a piece comes from shorter pieces inside it."""
from board import NO, ask, board, grid, intro, why_tree
from engine import MERGE, case, explain, text

INSIDE = "Short pieces first. A longer piece is always built from shorter ones inside it."


def half_table(name, title, rows, done, heads, tones=None, first=0):
    """The boxes with column - row >= first. done(l, r) says whether a box is filled already."""
    n = len(rows)
    return grid(name, [[NO if r - l < first else (rows[l][r] if done(l, r) else None) for r in range(n)] for l in range(n)], title,
                cols=heads, heads=heads, tones=tones)


# ═════════════════════════════════════════════════════════════════════════════
# Burst Balloons
# ═════════════════════════════════════════════════════════════════════════════

def balloons(v, upto, tones=None, row=None, **extra):
    n = v.n
    width, left = upto
    marks = {0: "out", n - 1: "out", **(row or {})}
    return board(grid("a", v.a, "balloons, with a 1 added at both ends", cols=range(n), look="round", tones=marks),
                 half_table("best", "best[l][r]: most coins from bursting everything BETWEEN l and r (they stay)", v.best,
                            lambda l, r: (r - l, l) <= (width, left), range(n), tones, first=1), **extra)


def loop_over(e, last):
    """The visit to the head of the inner loop that ends it: k has not moved since the last round."""
    return getattr(e.b, "k", None) == e.a.k == last


def burst_last(e):
    v = e.a
    if loop_over(e, v.r - 1):
        return None
    l, r, k = v.l, v.r, v.k
    a, now, before = v.a, v.best[l][r], e.b.best[l][r]
    gain = a[l] * a[k] * a[r]
    x, y = v.best[l][k], v.best[k][r]
    row = {l: "c", r: "c", k: "now", **{i: "out" for i in range(l + 1, r) if i != k}}
    first = k == l + 1
    head = f"Between {l} and {r}, let balloon {k} be the LAST to burst. " if r - l > 2 else f"Only balloon {k} lies between {l} and {r}. "
    said = head + f"Its neighbours are then {a[l]} and {a[r]}: {a[l]} × {a[k]} × {a[r]} = {gain}."
    if r - l > 2:
        said += f" Before that, everything left of it earned {x}, right of it {y}. Total {v.coins}."
        said += "" if first else (f" Better than {before}." if now > before else " The same as before." if v.coins == before else f" Not better than {before}.")
    return (said, balloons(v, (r - l, l), {(l, r): "now", (l, k): "a", (k, r): "b"}, row, now=("best", l, r),
                           links=[(("best", l, k), ("best", l, r), "a"), (("best", k, r), ("best", l, r), "b")] if r - l > 2 else [],
                           formula=f"{x}@a + {a[l]}×{a[k]}×{a[r]}@c + {y}@b = {v.coins} ; best[{l}][{r}]@now = {now}@now"),
            ask(f"Balloon {k} bursts last between {l} and {r}. Which numbers stand next to it at that moment?", f"{a[l]} and {a[r]}",
                (f"{a[k - 1]} and {a[k + 1]}", "Those are its neighbours at the start. All balloons between are gone by now, so only the two ends remain."),
                why="Everything else in between is gone, so only the two ends are left.") if r - l > 2 else None)


def burst_done(e):
    v, n = e.b, e.b.n
    order, tones, links = [], {(0, n - 1): "good"}, []

    def walk(l, r):
        if r - l < 2:
            return
        k = next(k for k in range(l + 1, r) if v.best[l][k] + v.a[l] * v.a[k] * v.a[r] + v.best[k][r] == v.best[l][r])
        for p in ((l, k), (k, r)):
            if p[1] - p[0] > 1:
                tones[p] = "good"
                links.append((("best", l, r), ("best", *p), "good"))
        walk(l, k)
        walk(k, r)
        order.append(k)

    walk(0, n - 1)
    full = (n, 0)
    out = [(f"The top right corner bursts everything between the two added 1s: {e.result} coins.", balloons(v, full, {(0, n - 1): "good"}, answer=e.result))]
    if len(order) > 1:
        left, parts = list(range(n)), []
        for k in order:
            p = left.index(k)
            parts.append(f"{v.a[left[p - 1]]}×{v.a[k]}×{v.a[left[p + 1]]}")
            left.remove(k)
        out.append((f"Following the best choices down gives the order to burst: {', '.join(str(v.a[k]) for k in order)}. {' + '.join(parts)} = {e.result}.",
                    balloons(v, full, tones, {k: "good" for k in order}, links=links, answer=e.result)))
    return out


def line(values, tones=None, **extra):
    return board(grid("a", values, "balloons", look="round", tones=tones), **extra)


explain(
    "Burst Balloons", "board", "most_coins",
    plain="Balloons hang in a row, each with a number. Popping one earns its number times the numbers of its two neighbours, and then the neighbours move "
          "together. In which order do you earn the most?",
    slow="Trying every order takes n! tries. For 20 balloons that is already more than 10^18.",
    idea="Do not ask which balloon to pop FIRST. Ask which one is popped LAST. When it goes, everything around it is gone, so its neighbours are known: the two "
         "ends of the piece. And the parts left and right of it never touched each other.",
    recipe=dict(box="best[l][r] is the most you can earn by popping every balloon strictly between l and r, while l and r stay.",
                choice="Which balloon k between them goes last?",
                start="If nothing lies between l and r, there is nothing to earn: 0.",
                order=INSIDE,
                answer="best[0][n+1], everything between the two added 1s."),
    rule="best[l][r]@now = the largest best[l][k]@a + a[l]×a[k]×a[r]@c + best[k][r]@b",
    time="O(n³)", space="O(n²)",
    why=intro("Why \"last\" works and \"first\" does not.",
              ("Suppose 1 is popped first here. It earns 3 × 1 × 5.", line([3, 1, 5, 8], {1: "now", 0: "c", 2: "c"})),
              ("Now 3 and 5 are neighbours. The left part (3) and the right part (5, 8) depend on each other: what you pop on one side changes the other.",
               line([3, "", 5, 8], {0: "bad", 2: "bad", 1: "hide", 3: "bad"})),
              ("Turn it around: 1 is popped LAST. As long as it hangs there, it separates the two sides completely.",
               line([3, 1, 5, 8], {0: "a", 1: "now", 2: "b", 3: "b"}),
               ask("Balloon 1 is popped last. Can popping the 3 change what the 5 or the 8 earn?", "no", ("yes", "The 1 hangs between them until the very end, so they never become neighbours."))),
              ("So the left side and the right side are two separate, smaller problems. That is what a table can solve.",
               line([3, 1, 5, 8], {0: "a", 1: "now", 2: "b", 3: "b"})),
              label="The key insight"),
    notes={"cpp": "At most 200 balloons times 100^3 is 2 × 10^8, which fits in int.",
           "java": "At most 200 balloons times 100^3 is 2 × 10^8, which fits in int.",
           "python": "About 1.3 million rounds of the inner loop for 200 balloons."},
    blocks={
        "border": text("A 1 at both ends", "Adds the missing neighbours as real numbers.",
                       "The rule \"a missing neighbour counts as 1\" then needs no special case. The two added 1s are never popped."),
        "gap": text("Short pieces before long ones", "width is the distance between the two ends that stay. Width 2 has one balloon between them.",
                    INSIDE, "Filling row by row from the top reads pieces that are not solved yet."),
        "last": text("Try every balloon as the last one", "Coins from the left part, plus the last pop between l and r, plus coins from the right part.",
                     "Balloon k is still there while both parts are popped, so it is the fixed edge for both of them.",
                     "Using a[k-1] and a[k+1] as the neighbours is wrong: those are gone by then."),
        "done": text("Read the top right corner", "Returns the best for the whole row."),
        "io": text("Read the input", "Reads the numbers and prints the largest total."),
    },
    frames={
        "border": lambda e: ("Put a 1 at both ends. The table will hold the best for every piece. Pieces with nothing in between earn 0.",
                             balloons(e.a, (1, e.a.n), {(i, i + 1): "base" for i in range(e.a.n - 1)})),
        "gap": lambda e: MERGE,
        "last": burst_last,
        "done": burst_done,
    },
    cases=[
        case("Example", "Three balloons, small enough to follow every number.", [3, 1, 5]),
        case("Four balloons", "Longer pieces reuse the short ones.", [3, 1, 5, 8]),
        case("One balloon", "Its neighbours are the two added 1s.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Matrix Chain Multiplication
# ═════════════════════════════════════════════════════════════════════════════

NAMES = "ABCDEFGH"


def chain(v, upto, tones=None, row=None, **extra):
    length, i = upto
    names = NAMES[:v.n]
    return board(grid("m", [f"{v.dims[k]}×{v.dims[k + 1]}" for k in range(v.n)], "the matrices (rows × columns)", cols=names, tones=row),
                 half_table("cost", "cost[i][j]: cheapest way to multiply matrices i to j", v.cost, lambda l, r: (r - l + 1, l) <= (length, i), names, tones), **extra)


def bracket(v, i, j):
    if i == j:
        return NAMES[i]
    k = next(k for k in range(i, j) if v.cost[i][k] + v.cost[k + 1][j] + v.dims[i] * v.dims[k + 1] * v.dims[j + 1] == v.cost[i][j])
    return f"({bracket(v, i, k)} {bracket(v, k + 1, j)})"


def chain_split(e):
    v = e.a
    if loop_over(e, v.j - 1):
        return None
    i, j, k, d = v.i, v.j, v.k, v.dims
    now, before = v.cost[i][j], e.b.cost[i][j]
    first, second = NAMES[i:k + 1], NAMES[k + 1:j + 1]
    row = {**{m: "a" for m in range(i, k + 1)}, **{m: "b" for m in range(k + 1, j + 1)}}
    x, y = v.cost[i][k], v.cost[k + 1][j]
    said = f"Last step: ({first}) times ({second}). The results are {d[i]}×{d[k + 1]} and {d[k + 1]}×{d[j + 1]}, so joining them costs {d[i]}×{d[k + 1]}×{d[j + 1]} = {v.join}."
    if j - i > 1:
        said += f" Plus {x} and {y} to make them: {v.total}."
        if before < 10 ** 9:
            said += f" Cheaper than {before}." if now < before else " The same as before." if v.total == before else f" Not cheaper than {before}."
    return (said, chain(v, (j - i + 1, i), {(i, j): "now", (i, k): "a", (k + 1, j): "b"}, row, now=("cost", i, j),
                        links=[(("cost", i, k), ("cost", i, j), "a"), (("cost", k + 1, j), ("cost", i, j), "b")],
                        formula=f"{x}@a + {y}@b + {v.join} = {v.total} ; cost[{NAMES[i]}][{NAMES[j]}]@now = {now}@now"),
            ask(f"({first}) costs {x}, ({second}) costs {y}, joining them {v.join}. "
                + (f"The box says {before} so far. " if before < 10 ** 9 else "") + "What does the box say now?", now,
                (v.join, "The two parts have to be computed first, and that costs too."), (x + y, "The final multiplication of the two results is missing."),
                (v.total, f"That is this split, but {before} is cheaper and stays."), (before, "This split is cheaper."))
            if x + y else None)


def chain_done(e):
    v = e.b
    if v.n == 1:
        return ("Only one matrix: there is nothing to multiply, so the cost is 0.", chain(v, (1, 0), {(0, 0): "good"}, answer=0))
    corner = {(0, v.n - 1): "good"}
    return [(f"The top right corner covers the whole chain: {e.result}.", chain(v, (v.n, 0), corner, answer=e.result)),
            (f"Following the best splits gives the order: {bracket(v, 0, v.n - 1)}. The innermost brackets are multiplied first.",
             chain(v, (v.n, 0), corner, answer=e.result, out=[bracket(v, 0, v.n - 1)]))]


def three(tones=None, **extra):
    return board(grid("m", ["10×100", "100×5", "5×50"], "three matrices", cols="ABC", tones=tones), **extra)


explain(
    "Matrix Chain Multiplication", "board", "cheapest_order",
    plain="Several matrices have to be multiplied. The result is the same wherever you put the brackets, but the amount of work is not. Which order needs the least work?",
    slow="The number of ways to place brackets explodes: 20 matrices already have about 1.8 billion.",
    idea="Think about the very last multiplication. It joins a left part with a right part. Wherever the cut is, both parts must have been computed in their own cheapest "
         "way. So try every cut.",
    recipe=dict(box="cost[i][j] is the least work to multiply matrices i to j into one.",
                choice="Where is the last cut? Everything up to k on the left, the rest on the right.",
                start="cost[i][i] = 0: a single matrix is already finished.",
                order=INSIDE,
                answer="The top right box: the whole chain."),
    rule="cost[i][j]@now = the smallest cost[i][k]@a + cost[k+1][j]@b + rows(i)~×~cols(k)~×~cols(j)",
    time="O(n³)", space="O(n²)",
    why=intro("Why the order matters so much.",
              ("Multiplying an a×b matrix by a b×c matrix takes a × b × c steps, and gives an a×c matrix. Here are three matrices.", three()),
              ("First (A B): 10 × 100 × 5 = 5000 steps, and the result is 10×5. Times C: 10 × 5 × 50 = 2500. Together 7500.",
               three({0: "a", 1: "a", 2: "b"}, order="(A B) C", steps=7500)),
              ("First (B C): 100 × 5 × 50 = 25000 steps, and the result is 100×50. A times that: 10 × 100 × 50 = 50000. Together 75000.",
               three({0: "a", 1: "b", 2: "b"}, order="A (B C)", steps=75000),
               ask("A (B C) needs 25000 steps for B C, then 10 × 100 × 50 more. How many in total?", 75000, (50000, "The 25000 steps for B C count too."),
                   (7500, "That is the other order. This one is ten times slower."))),
              ("The same result, but ten times the work. So it pays to find the best order before starting.",
               three({0: "good", 1: "good", 2: "good"}, best="(A B) C", saves="67500 steps")),
              label="Why order matters"),
    notes={"cpp": "At most 199 joins of 200^3 steps each make 1.6 × 10^9. That still fits in int, but only just.",
           "java": "At most 199 joins of 200^3 steps each make 1.6 × 10^9. That still fits in int, but only just.",
           "python": "About 1.3 million rounds of the inner loop for 200 sizes."},
    blocks={
        "single": text("One matrix costs nothing", "n matrices are described by n + 1 sizes. The diagonal is 0."),
        "piece": text("Short pieces before long ones", "First all pairs, then all triples, and so on.", INSIDE),
        "split": text("Try every last cut", "Cheapest left part, cheapest right part, and the price of joining them.",
                      "The left part always ends up as rows(i) × cols(k), the right part as cols(k) × cols(j), whatever happened inside. So the joining price is fixed.",
                      "Always doing the cheapest single multiplication first is not optimal."),
        "done": text("Read the top right corner", "Returns the least work for the whole chain."),
        "io": text("Read the input", "Reads the sizes and prints the cost."),
    },
    frames={
        "single": lambda e: ("Row and column name the first and the last matrix of a piece. One matrix alone needs no work: 0 on the diagonal.",
                             chain(e.a, (1, e.a.n), {(i, i): "base" for i in range(e.a.n)})),
        "piece": lambda e: MERGE,
        "split": chain_split,
        "done": chain_done,
    },
    cases=[
        case("Example", "Four matrices, five possible orders.", [40, 20, 30, 10, 30]),
        case("Three matrices", "The case from the introduction: one order is ten times cheaper.", [10, 100, 5, 50]),
        case("One matrix", "Nothing to multiply.", [10, 20]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Predict the Winner
# ═════════════════════════════════════════════════════════════════════════════

def game(v, l, r, tones=None, row=None, **extra):
    n = v.n
    return board(grid("nums", v.nums, "nums", cols=range(n), look="round", tones=row),
                 grid("lead", [[NO if j < i else v.lead[i][j] if i == j or i > l or (i == l and j <= r) else None for j in range(n)] for i in range(n)],
                      "lead[l][r]: how far ahead the player to move can finish with nums[l..r]", cols=range(n), heads=range(n), tones=tones), **extra)


def game_choose(e):
    v = e.a
    l, r = v.l, v.r
    x, y, a, b, now = v.nums[l], v.nums[r], v.lead[l + 1][r], v.lead[l][r - 1], v.lead[l][r]
    better = f"Take the {x}." if v.take_left > v.take_right else f"Take the {y}." if v.take_right > v.take_left else "Both are equally good."
    return (f"On the table: {' '.join(map(str, v.nums[l:r + 1]))}. Take {x}, then the other player leads by {a} in the rest: {x} - {par(a)} = {v.take_left}. "
            f"Take {y}: {y} - {par(b)} = {v.take_right}. {better}",
            game(v, l, r, {(l, r): "now", (l + 1, r): "a", (l, r - 1): "b"},
                 {**{i: "out" for i in range(v.n) if not l <= i <= r}, l: "a", r: "b"}, now=("lead", l, r),
                 links=[(("lead", l + 1, r), ("lead", l, r), "a"), (("lead", l, r - 1), ("lead", l, r), "b")],
                 formula=f"lead[{l}][{r}]@now = max( {x} - {par(a)}@a , {y} - {par(b)}@b ) = {now}@now"),
            ask(f"You may take {x} (the other then leads by {a}) or {y} (the other then leads by {b}). What is your best lead?", now,
                (x + a, "The other player moves next. That lead is theirs, so it counts against you."), (y + b, "The other player moves next. That lead is theirs, so subtract it."),
                (min(v.take_left, v.take_right), "You choose, so take the better one."),
                why="Your gain minus the lead the other player gets in what remains."))


def par(x):
    return f"({x})" if x < 0 else str(x)


def game_done(e):
    v, n = e.b, e.b.n
    l, r, score, moves = 0, n - 1, [0, 0], []
    while l <= r:
        left = l == r or v.nums[l] - v.lead[l + 1][r] >= v.nums[r] - v.lead[l][r - 1]
        x = v.nums[l] if left else v.nums[r]
        score[len(moves) % 2] += x
        moves.append(x)
        l, r = (l + 1, r) if left else (l, r - 1)
    now = v.lead[0][n - 1]
    who = f"The first player finishes {now} ahead" if now > 0 else "Both finish equal, which counts as a win for the first" if now == 0 else f"The first player finishes {-now} behind"
    tone = "good" if e.result else "bad"
    out = [(f"The top right corner is the whole game: {now}. {who}, so the answer is {'true' if e.result else 'false'}.",
            game(v, 0, n - 1, {(0, n - 1): tone}, answer="true" if e.result else "false"))]
    if n == 1:
        return out
    return [*out, (f"Played out with both at their best: they take {', '.join(map(str, moves))} in turns. First {score[0]}, second {score[1]}.",
             game(v, 0, n - 1, {(0, n - 1): tone}, {i: "good" for i, x in enumerate(v.nums) if x in moves[::2]} if len(set(v.nums)) == n else {},
                  first=score[0], second=score[1]))]


explain(
    "Predict the Winner", "board", "first_can_win",
    plain="Numbers lie in a row. Two players take turns, each time taking the number at the left or right end. Both play as well as possible. Does the first player end up "
          "with at least as much as the second?",
    slow="Always taking the larger end is a trap: it may uncover something huge for the other player. Trying all games takes 2^n of them.",
    idea="Do not track two scores. Track one number: how far ahead can the player whose turn it is finish? After your move the other player is in the same situation "
         "with a shorter row. Whatever lead they can get counts against you, so subtract it.",
    recipe=dict(box="lead[l][r] is how far ahead the player to move can finish, if only nums[l..r] is left.",
                choice="Take the left end or the right end. Then subtract the lead the other player gets in the rest.",
                start="lead[i][i] = nums[i]: one number left, you take it.",
                order="From the bottom row up, each row from left to right.",
                answer="lead[0][n-1] ≥ 0: the first player is not behind."),
    rule="lead[l][r]@now = max( nums[l]~-~lead[l+1][r]@a , nums[r]~-~lead[l][r-1]@b )",
    time="O(n²)", space="O(n²)",
    smaller="Only the row below is read, so one row is enough.",
    why=why_tree((0, 3), lambda q: [(q[0] + 1, q[1]), (q[0], q[1] - 1)] if q[0] < q[1] else [], lambda q: "abcd"[q[0]:q[1] + 1], lambda q: f"the row {'abcd'[q[0]:q[1] + 1]}",
                 "Four numbers a b c d on the table. Take a, and b c d remains. Take d, and a b c remains.",
                 repeated="The row bc comes up twice: once after taking a and then d, once after d and then a. The history does not matter, only what still lies there.",
                 big=((0, 29), "30 numbers")),
    notes={"cpp": "A lead can be negative: the player to move may be in trouble whatever they do.",
           "java": "A lead can be negative: the player to move may be in trouble whatever they do.",
           "python": "A lead can be negative: the player to move may be in trouble whatever they do."},
    blocks={
        "single": text("One number left", "The player to move takes it and is ahead by exactly that much."),
        "cells": text("Short rows before long ones", "Taking an end leaves a row that is one shorter."),
        "choose": text("Left end or right end", "What you take, minus the lead the other player can get afterwards. Keep the larger.",
                       "The other player plays the same game on the rest, with the same table. One table serves both players.",
                       "Adding the rest instead of subtracting it forgets that the other player moves next."),
        "done": text("Is the first player behind?", "Returns true if the lead for the whole row is 0 or more.", None, "Equal scores count as a win for the first player here."),
        "io": text("Read the input", "Reads the numbers and prints true or false."),
    },
    frames={
        "single": lambda e: ("A box stands for the row from l to r. With a single number left, you take it: that is your lead.",
                             game(e.a, e.a.n, 0, {(i, i): "base" for i in range(e.a.n)})),
        "cells": lambda e: MERGE,
        "choose": game_choose,
        "done": game_done,
    },
    cases=[
        case("Example", "Taking the 7 first would hand over the 233. Taking the 1 wins.", [1, 5, 233, 7]),
        case("The first player loses", "Whichever end you take, the 5 goes to the other player.", [1, 5, 2]),
        case("One number", "The first player takes it.", [0]),
    ])
