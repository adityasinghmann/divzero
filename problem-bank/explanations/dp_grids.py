"""Dynamic programming on a grid."""
from board import ask, board, grid, intro, why_tree
from dp_knapsack import upto
from dp_lines import plural
from engine import MERGE, case, explain, text


def path_back(v, table, better):
    """The boxes of one best path, from the last to the first. better(above, left) picks the way."""
    r, c, path = v.rows - 1, v.cols - 1, []
    while True:
        path.append((r, c))
        if r == c == 0:
            return path
        above = table[r - 1][c] if r else None
        left = table[r][c - 1] if c else None
        r, c = (r - 1, c) if left is None or (above is not None and better(above, left)) else (r, c - 1)


def trail(name, path, tone="good"):
    return [((name, *a), (name, *b), tone) for a, b in zip(path[1:], path)]


# ═════════════════════════════════════════════════════════════════════════════
# Unique Paths with Obstacles
# ═════════════════════════════════════════════════════════════════════════════

def maze(v, r, c, tones=None, **extra):
    rows = [["✕" if v.grid[i][j] else x for j, x in enumerate(row)] for i, row in enumerate(upto(v.ways, r, c))]
    walls = {(i, j): "out" for i in range(v.rows) for j in range(v.cols) if v.grid[i][j]}
    return board(grid("ways", rows, "ways[r][c]: paths from the start to this cell   ✕ = blocked", cols=range(v.cols), heads=range(v.rows),
                      tones={**walls, **(tones or {})}), **extra)


def maze_add(e):
    v = e.a
    r, c, a, b, now = v.r, v.c, v.above, v.left, v.ways[v.r][v.c]
    tones, links = {(r, c): "now"}, []
    if r:
        tones[(r - 1, c)] = "a"
        links.append((("ways", r - 1, c), ("ways", r, c), "a"))
    if c:
        tones[(r, c - 1)] = "b"
        links.append((("ways", r, c - 1), ("ways", r, c), "b"))
    walls = [where for where, i, j in (("above", r - 1, c), ("on the left", r, c - 1)) if i >= 0 and j >= 0 and v.grid[i][j]]
    if not r:
        said = f"In the top row the robot can only have come from the left: {plural(b, 'path')}."
    elif not c:
        said = f"In the first column the robot can only have come from above: {plural(a, 'path')}."
    else:
        said = f"The last move into this cell came from above ({plural(a, 'path')}) or from the left ({plural(b, 'path')}). Together {now}."
    if walls:
        said += (" Both neighbours are blocked, so nothing comes from there." if len(walls) == 2 else
                 f" The cell {walls[0]} is blocked, so nothing comes from there.")
    return (said, maze(v, r, c, tones, links=links, now=("ways", r, c), formula=f"ways[{r}][{c}]@now = {a}@a + {b}@b = {now}@now"),
            ask(f"From above come {plural(a, 'path')}, from the left {plural(b, 'path')}. How many paths lead here?", now,
                (max(a, b), "Both groups are real paths, so both count. Add them."),
                (a + b + 1, "Moving into this cell does not create an extra path. It only continues the ones that exist."),
                (a * b, "A path comes from one side, not from both. So add, do not multiply."),
                why="Every path arrives from exactly one of the two sides.") if r and c else None)


def maze_done(e):
    v, last = e.b, (e.b.rows - 1, e.b.cols - 1)
    if not e.result:
        return ("The goal box is 0: no path gets through.", maze(v, *last, {last: "bad"}, answer=0))
    path = path_back(v, v.ways, lambda a, b: a > 0 and (a >= b or not b))
    return [(f"{plural(e.result, 'path')} {'lead' if e.result != 1 else 'leads'} to the goal in the last corner.", maze(v, *last, {last: "good"}, answer=e.result)),
            ("Here is one of them. The table counted them all without walking a single one to the end.",
             maze(v, *last, {p: "good" for p in path}, links=trail("ways", path), answer=e.result))]


explain(
    "Unique Paths with Obstacles", "board", "count_paths",
    plain="A robot stands in the top left corner and wants to reach the bottom right one. It can only move right or down, and some cells are blocked. "
          "How many different paths are there?",
    idea="Look at the last move. The robot came into a cell from above or from the left. So the number of paths to a cell is the sum of the paths to "
         "those two neighbours. A blocked cell has none.",
    recipe=dict(box="ways[r][c] is the number of paths from the start to cell (r, c).",
                choice="The last move came from above or from the left.",
                start="The start cell has 1 path: standing still. Blocked cells have 0.",
                order="Row by row, left to right, so both neighbours are ready.",
                answer="The bottom right box."),
    rule="ways[r][c]@now = ways[r-1][c]@a + ways[r][c-1]@b (0~if~blocked)",
    time="O(rows · columns)", space="O(rows · columns)",
    smaller="One row is enough: before it is overwritten, a box still holds the value from above.",
    why=why_tree((2, 2), lambda q: ([(q[0] - 1, q[1])] if q[0] else []) + ([(q[0], q[1] - 1)] if q[1] else []), lambda q: f"{q[0]},{q[1]}",
                 lambda q: f"cell {q[0]},{q[1]}",
                 "A 3 × 3 grid without obstacles. To count the paths to the goal 2,2, ask about the cell above it and the one left of it.",
                 big=((29, 29), "a 30 × 30 grid")),
    notes={"cpp": "The counts grow quickly, so long long is used. The statement promises that the answer fits.",
           "java": "The counts grow quickly, so long is used. The statement promises that the answer fits.",
           "python": "ways[r - 1] with r = 0 would silently read the last row, because of negative indices. Hence the check r > 0."},
    blocks={
        "table": text("One box per cell", "Makes a table as large as the grid."),
        "cells": text("Every cell in reading order", "From the top row down, each row from left to right.",
                      "The cell above and the cell on the left always come earlier in this order."),
        "blocked": text("A blocked cell", "No path can go through it, so it gets 0.", "Its neighbours then add 0 for it, and nothing else needs to know about the wall."),
        "first": text("The start", "One path: the robot is already there.", None,
                      "If the start itself is blocked, the answer must be 0. That is why the blocked check comes first."),
        "add": text("Add the two neighbours", "Paths from above plus paths from the left. Outside the grid there are none."),
        "done": text("Read the goal", "Returns the bottom right box."),
        "io": text("Read the input", "Reads the size and the grid."),
    },
    frames={
        "table": lambda e: ("One box per cell. It will say how many paths lead from the start to that cell. Blocked cells are crossed out.", maze(e.a, -1, 0)),
        "cells": lambda e: MERGE,
        "blocked": lambda e: ("This cell is blocked. No path goes through it: 0.", maze(e.a, e.a.r, e.a.c, {(e.a.r, e.a.c): "bad"})) if e.a.grid[e.a.r][e.a.c] else None,
        "first": lambda e: ("The robot starts here. There is one way to be at the start: do not move.", maze(e.a, 0, 0, {(0, 0): "base"})) if e.a.r == e.a.c == 0 else None,
        "add": maze_add,
        "done": maze_done,
    },
    cases=[
        case("Example", "One obstacle in the middle.", [[0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]]),
        case("A wall at the top", "A blocked cell in the first row cuts off everything behind it.", [[0, 1, 0], [0, 0, 0]]),
        case("No way through", "Every path is blocked.", [[0, 0, 1], [0, 1, 0]]),
        case("Start blocked", "The robot cannot even begin.", [[1, 0], [0, 0]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Minimum Path Sum
# ═════════════════════════════════════════════════════════════════════════════

def toll(v, r, c, tones=None, prices=None, **extra):
    return board(grid("grid", v.grid, "grid: what each cell costs", tones=prices),
                 grid("cost", upto(v.cost, r, c), "cost[r][c]: the cheapest way from the start to this cell", tones=tones), **extra)


def toll_step(e):
    v = e.a
    r, c, here, now = v.r, v.c, v.grid[v.r][v.c], v.cost[v.r][v.c]
    tones, links = {(r, c): "now"}, [(("grid", r, c), ("cost", r, c), "c")]
    if r:
        tones[(r - 1, c)] = "a"
        links.append((("cost", r - 1, c), ("cost", r, c), "a"))
    if c:
        tones[(r, c - 1)] = "b"
        links.append((("cost", r, c - 1), ("cost", r, c), "b"))
    a, b = v.above, v.left
    if r and c:
        side = "from above" if a < b else "from the left" if b < a else "either way"
        said = f"This cell costs {here}. Arriving from above costs {a} so far, from the left {b}. Come {side}: {min(a, b)} + {here} = {now}."
        line = f"cost[{r}][{c}]@now = {here}@c + min( {a}@a , {b}@b ) = {now}@now"
    else:
        only = b if not r else a
        said = f"Only one way in: from {'the left' if not r else 'above'}. {only} + {here} = {now}."
        line = f"cost[{r}][{c}]@now = {here}@c + {only}@{'b' if not r else 'a'} = {now}@now"
    return (said, toll(v, r, c, tones, {(r, c): "c"}, links=links, now=("cost", r, c), formula=line),
            ask(f"This cell costs {here}. The cheapest way to the cell above costs {a}, to the one on the left {b}. What goes here?", now,
                (max(a, b) + here, "Take the cheaper of the two ways in."), (min(a, b), f"The {here} of this cell must be paid too."),
                (a + b + here, "A path comes from one side only. Do not add both.")) if r and c else None)


def toll_done(e):
    v = e.b
    path = path_back(v, v.cost, lambda a, b: a <= b)
    last = path[0]
    good = {p: "good" for p in path}
    prices = " + ".join(str(v.grid[r][c]) for r, c in reversed(path))
    return [(f"The last corner holds the cheapest total: {e.result}. Which path was it?", toll(v, *last, {last: "good"}, answer=e.result)),
            (f"Walk back, always to the cheaper neighbour. The path costs {prices} = {e.result}.",
             toll(v, *last, good, good, links=trail("cost", path), answer=e.result))]


explain(
    "Minimum Path Sum", "board", "cheapest_path",
    plain="Every cell of a grid has a price. Walk from the top left to the bottom right, only right or down, and pay for each cell you step on. What is "
          "the cheapest walk?",
    slow="Always stepping to the cheaper neighbour can lead into an expensive corner. And a 300 × 300 grid has more paths than there are atoms in the universe.",
    idea="The last step into a cell came from above or from the left. Take whichever of the two was cheaper to reach, and add the price of this cell.",
    recipe=dict(box="cost[r][c] is the cheapest total from the start to cell (r, c), including its own price.",
                choice="Come from above or from the left, whichever is cheaper.",
                start="The start costs its own price.",
                order="Row by row, left to right.",
                answer="The bottom right box."),
    rule="cost[r][c]@now = price@c + min( cost[r-1][c]@a , cost[r][c-1]@b )",
    time="O(rows · columns)", space="O(rows · columns)",
    smaller="One row is enough: before it is overwritten, a box still holds the cost from above.",
    why=why_tree((2, 2), lambda q: ([(q[0] - 1, q[1])] if q[0] else []) + ([(q[0], q[1] - 1)] if q[1] else []), lambda q: f"{q[0]},{q[1]}",
                 lambda q: f"cell {q[0]},{q[1]}",
                 "A 3 × 3 grid. To know the cheapest way to 2,2, ask about the cell above it and the one left of it.",
                 big=((29, 29), "a 30 × 30 grid")),
    notes={"cpp": "WALL stands for \"outside the grid\". min never picks it, because one neighbour always exists.",
           "java": "WALL stands for \"outside the grid\". min never picks it, because one neighbour always exists.",
           "python": "Without the checks, index -1 would silently read the last row or column."},
    blocks={
        "table": text("One box per cell", "Makes the table, and a very large number for \"no way from there\"."),
        "cells": text("Every cell in reading order", "From the top row down, each row from left to right.",
                      "The two neighbours a cell needs always come earlier."),
        "first": text("The start", "You stand on it, so you pay its price."),
        "cheaper": text("The cheaper way in", "The price of this cell plus the smaller of the two totals.",
                        "The best path to this cell must use the best path to the neighbour it comes from. Otherwise you could improve it.",
                        "Comparing the prices of the neighbours instead of their totals is the greedy mistake."),
        "done": text("Read the goal", "Returns the bottom right box."),
        "io": text("Read the input", "Reads the size and the grid."),
    },
    frames={
        "table": lambda e: ("On top the prices, below the table to fill: the cheapest total for reaching each cell.", toll(e.a, -1, 0)),
        "cells": lambda e: MERGE,
        "first": lambda e: (f"The start costs {e.a.grid[0][0]}, and there is no other way to be there.",
                            toll(e.a, 0, 0, {(0, 0): "base"}, {(0, 0): "c"}, links=[(("grid", 0, 0), ("cost", 0, 0), "c")])) if e.a.r == e.a.c == 0 else None,
        "cheaper": toll_step,
        "done": toll_done,
    },
    cases=[
        case("Example", "Going right first and then down avoids the expensive middle.", [[1, 3, 1], [1, 5, 1], [4, 2, 1]]),
        case("The greedy trap", "Down looks cheaper at first, and ends behind a 9.", [[1, 2, 1], [1, 9, 1], [9, 9, 1]]),
        case("One row", "No choice at all: every cell must be paid.", [[2, 3, 4]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Maximal Square
# ═════════════════════════════════════════════════════════════════════════════

def tiles(v, r, c, cells=None, tones=None, **extra):
    return board(grid("matrix", [list(row) for row in v.matrix], "matrix", tones=cells),
                 grid("side", [row[1:] for row in upto(v.side, r, c)[1:]],
                      "side[r][c]: largest square whose bottom right corner is here", tones=tones), **extra)


def square(r, c, side, tone):
    return {(i, j): tone for i in range(r - side, r) for j in range(c - side, c)}


def tiles_grow(e):
    v = e.a
    r, c, now = v.r, v.c, v.side[v.r][v.c]
    if v.matrix[r - 1][c - 1] == "0":
        return None
    tones, links = {(r - 1, c - 1): "now"}, []
    for name, i, j in (("a", r - 1, c), ("b", r, c - 1), ("c", r - 1, c - 1)):
        if i and j:
            tones[(i - 1, j - 1)] = name
            links.append((("side", i - 1, j - 1), ("side", r - 1, c - 1), name))
    low = min(v.above, v.left, v.corner)
    if r == 1 or c == 1:
        said = "At the edge of the matrix there is no room above or to the left. A 1 here is a square of side 1."
    else:
        said = f"The squares ending above, left and diagonally have sides {v.above}, {v.left} and {v.corner}. The smallest is {low}, so here a side of {now} fits."
    if v.best > e.b.best:
        said += f" New record: {v.best}."
    return (said, tiles(v, r, c, square(r, c, now, "now"), tones, links=links, now=("side", r - 1, c - 1), largest_side=v.best,
                        formula=f"side@now = 1 + min( {v.above}@a , {v.left}@b , {v.corner}@c ) = {now}@now"),
            ask(f"This cell is 1. The three neighbours say {v.above} (above), {v.left} (left) and {v.corner} (diagonal). What is the side here?", now,
                (max(v.above, v.left, v.corner) + 1, "The largest neighbour does not help: the smallest one shows where a 0 gets in the way."),
                (low, "The cell itself adds one more row and column: plus 1."), (1, "The neighbours allow more than a single cell.")) if r > 1 and c > 1 else None)


def tiles_done(e):
    v = e.b
    if not v.best:
        return ("There is no 1 at all, so the area is 0.", tiles(v, v.rows, v.cols, {}, {}, answer=0))
    r, c = next((i, j) for i in range(1, v.rows + 1) for j in range(1, v.cols + 1) if v.side[i][j] == v.best)
    return (f"The largest side found is {v.best}. The question asks for the area: {v.best} × {v.best} = {e.result}.",
            tiles(v, v.rows, v.cols, square(r, c, v.best, "good"), {(r - 1, c - 1): "good"}, largest_side=v.best, answer=e.result),
            ask(f"The largest side is {v.best}. What has to be returned?", e.result, (v.best, "That is the side. The statement asks for the area.")))


SHOW = [list("1110"), list("1111"), list("1111")]

explain(
    "Maximal Square", "board", "largest_square",
    plain="A grid is filled with 0s and 1s. Find the largest square that contains only 1s, and give its area.",
    slow="Checking every possible square cell by cell in a 300 × 300 grid takes about a billion steps and more.",
    idea="Ask for each cell: how large is the largest square that ENDS here, with this cell as its bottom right corner? It can only be one larger than the "
         "smallest of the squares ending above, to the left, and diagonally.",
    recipe=dict(box="side[r][c] is the side of the largest all-1 square whose bottom right corner is cell (r, c).",
                choice="No choice, but a limit: the weakest of the three neighbours decides.",
                start="A border of zeros around the table, so that the edge needs no special case.",
                order="Row by row, left to right.",
                answer="The largest side anywhere, squared."),
    rule="side[r][c]@now = 1 + min( above@a , left@b , diagonal@c ) (0~if~the~cell~is~0)",
    time="O(rows · columns)", space="O(rows · columns)",
    smaller="Only the row above is read, so two rows are enough.",
    why=intro("Why the smallest neighbour decides.",
              ("Look at the bottom right corner. How large a square can end there?", board(grid("m", SHOW, tones={(2, 3): "now"}))),
              ("A square of side 3 ending here would contain three squares of side 2: one ending above, one ending left, and one ending diagonally.",
               board(grid("m", SHOW, tones={(i, j): "a" for i in range(3) for j in range(1, 4)}))),
              ("The square ending just above would need the 0 in the top row. Only side 1 fits there, and that ruins the side 3 here.",
               board(grid("m", SHOW, tones={(0, 2): "a", (0, 3): "bad", (1, 2): "a", (1, 3): "a", (2, 3): "now"})),
               ask("One of the three smaller squares is broken by a 0. Can the large one still be complete?", "no",
                   ("yes", "The large square contains all three smaller ones, including the broken one."))),
              ("So the smallest of the three neighbours sets the limit, and this cell adds one: a square of side 2 fits.",
               board(grid("m", SHOW, tones={(1, 2): "good", (1, 3): "good", (2, 2): "good", (2, 3): "good"}), side=2)),
              label="The key insight"),
    notes={"cpp": "The table has one extra row and column of zeros, so side[r][c] belongs to matrix[r - 1][c - 1].",
           "java": "The table has one extra row and column of zeros, so side[r][c] belongs to matrix[r - 1].charAt(c - 1).",
           "python": "The table has one extra row and column of zeros, so side[r][c] belongs to matrix[r - 1][c - 1]."},
    blocks={
        "table": text("A table with a border", "One box per cell, plus a row and a column of zeros at the top and left.",
                      "Cells at the edge then read a 0 from the border, which is exactly right."),
        "cells": text("Every cell in reading order", "The three neighbours are always finished first."),
        "zero": text("A 0 ends no square", "No square of 1s can have a 0 as its corner."),
        "grow": text("One more than the weakest neighbour", "Takes the smallest of the three sides and adds 1.",
                     "If all three squares have at least side k, together with this cell they cover a full square of side k+1. If one is smaller, a 0 is in the way.",
                     "Looking only above and left misses a 0 in the far diagonal corner."),
        "done": text("Side to area", "Returns the largest side times itself.", None, "Returning the side instead of the area is an easy slip."),
        "io": text("Read the input", "Reads the size and the rows of 0s and 1s."),
    },
    frames={
        "table": lambda e: ("On top the matrix, below the table to fill. Each box asks: how large is the largest square that ends in this cell?", tiles(e.a, 0, 0)),
        "cells": lambda e: MERGE,
        "zero": lambda e: ("The cell is 0, so no square of 1s can end here.",
                           tiles(e.a, e.a.r, e.a.c, {(e.a.r - 1, e.a.c - 1): "bad"}, {(e.a.r - 1, e.a.c - 1): "now"}, largest_side=e.a.best))
        if e.a.matrix[e.a.r - 1][e.a.c - 1] == "0" else None,
        "grow": tiles_grow,
        "done": tiles_done,
    },
    cases=[
        case("Example", "Watch how single 0s keep the squares small.", ["1011", "1111", "0111", "0111"]),
        case("No 1 at all", "The area is 0.", ["00", "00"]),
        case("One wide row", "However long the row is, only squares of side 1 fit.", ["1111"]),
    ])
