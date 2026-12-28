"""Graphs drawn as maps: every cell is a point, and it is linked to the cells beside it."""
from board import ask, board, grid, intro, line_up
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, remember


def at(cell):
    return f"({cell[0]},{cell[1]})"


def cells_of(rows, tones):
    """{(row, column): tone} for a list of (cells, tone); later ones win."""
    out = {}
    for cells, tone in tones:
        out.update({tuple(c): tone for c in cells})
    return out


def beside(cell, rows, cols):
    r, c = cell
    return [(y, x) for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if 0 <= y < rows and 0 <= x < cols]


def listed(cells):
    return names(at(c) for c in cells)


GRID_NOTE = "Rows and columns count from 0, and (r,c) means row r, column c."


# ═════════════════════════════════════════════════════════════════════════════
# Number of Islands
# ═════════════════════════════════════════════════════════════════════════════

SHADES = ["a", "good", "c", "b"]


def isles(v, now=None, waiting=None, **extra):
    rows, cols = v.rows, v.cols
    tones = {(r, c): SHADES[(v.island[r][c] - 1) % 4] for r in range(rows) for c in range(cols) if v.island[r][c]}
    tones.update({(r, c): "out" for r in range(rows) for c in range(cols) if v.grid[r][c] == "0"})
    if now:
        tones[now] = "now"
    return board(grid("map", [[v.island[r][c] or ("1" if v.grid[r][c] == "1" else "~") for c in range(cols)] for r in range(rows)],
                      "the map: ~ is water, land gets its island's number", cols=range(cols), heads=range(rows), tones=tones),
                 line_up("queue", "waiting: cells whose neighbours are still unchecked", [at(c) for c in (v.waiting if waiting is None else waiting)], 6),
                 islands=v.count, **extra)


def isle_new(e):
    v = e.a
    where = (v.r0, v.c0)
    return (f"{at(where)} is land without a number, so it belongs to no island seen so far. That makes island {v.count}. Put the cell into the queue and flood from here.",
            isles(v, where),
            ask(f"{at(where)} is land and has no number yet. {plural(v.count - 1, 'island')} found so far. Is this a new one?", "yes",
                ("no", "If it touched an island from before, the flood would have reached it and given it a number.")) if v.count > 1 else None)


def isle_spread(e):
    if not e.alone:
        return MERGE
    v, here = e.a, (e.a.r, e.a.c)
    new = list(v.waiting)[len(memory["before"]):]
    land = [c for c in beside(here, v.rows, v.cols) if v.grid[c[0]][c[1]] == "1"]
    if new:
        said = f"Take {at(here)} from the queue. Land beside it without a number: {listed(new)}. Same island, so {'it gets' if len(new) == 1 else 'they get'} number {v.count} and wait{'s' if len(new) == 1 else ''} too."
    elif land:
        said = f"Take {at(here)}. All land beside it has a number already. Nothing new."
    else:
        said = f"Take {at(here)}. There is only water around it."
    return said, isles(v, here)


explain(
    "Number of Islands", "board", "count_islands",
    plain="A map shows land and water. Land cells that touch along a side form one island. How many islands are there?",
    slow="The hard part is not to count one island twice. Comparing every land cell with every other one to see if they are connected takes forever.",
    idea="Walk over the map. When you step on land without a number, you have found a new island. Before walking on, flood it: give a number to every land cell you can "
         "reach from there. So the rest of this island is never counted again.",
    recipe=dict(graph="Every land cell is a point. It is linked to the land cells above, below, left and right.",
                memory="The number of each land cell's island, and a queue of cells whose neighbours are unchecked.",
                step="Take a cell from the queue. Number every land neighbour that has none, and put it into the queue.",
                why="The flood stops only at water. So it reaches the whole island, and nothing else.",
                answer="How often a flood had to be started."),
    time="O(rows · columns)", space="O(rows · columns)",
    legend={"now": "current cell", "a": "island 1", "good": "island 2", "c": "island 3", "b": "island 4", "out": "water"},
    why=intro("How one flood keeps you from counting twice.",
              ("Walk over the map row by row. The first land cell is a new island. So far that is easy.",
               board(grid("m", [list("11~"), list("1~1")], tones={(0, 2): "out", (1, 1): "out", (0, 0): "now"}), islands=1)),
              ("The next cell is land too. Is it a second island? It touches the first one, so no. But how should the program know?",
               board(grid("m", [list("11~"), list("1~1")], tones={(0, 2): "out", (1, 1): "out", (0, 0): "a", (0, 1): "now"}), islands="1 or 2?")),
              ("Do it differently: on finding the first land cell, colour everything connected to it at once.",
               board(grid("m", [list("11~"), list("1~1")], tones={(0, 2): "out", (1, 1): "out", (0, 0): "a", (0, 1): "a", (1, 0): "a"}), islands=1)),
              ("Now walk on. Coloured land is ignored. Only land without a colour counts, and there is exactly one more.",
               board(grid("m", [list("11~"), list("1~1")], tones={(0, 2): "out", (1, 1): "out", (0, 0): "a", (0, 1): "a", (1, 0): "a", (1, 2): "good"}), islands=2),
               ask("Walking on, how many more islands will be counted?", 1, (3, "Coloured land is skipped. It belongs to an island already counted."), (0, "One land cell has no colour yet."))),
              label="The key insight"),
    notes={"cpp": "auto [r, c] unpacks the pair at the front of the queue into two variables.",
           "java": "ArrayDeque is the usual queue in Java. It is faster than LinkedList.",
           "python": "deque removes from the front in one step. list.pop(0) would move all other elements every time."},
    blocks={
        "start": text("Nothing found yet", "No island, no numbers, an empty queue."),
        "scan": text("Look at every cell", "Water is skipped, and so is land that has a number already.",
                     "A number means: some flood has been here, so this island is counted."),
        "new": text("A new island", "Count it, number its first cell, and put that cell into the queue.",
                    None, "Number a cell when it goes INTO the queue, not when it comes out. Otherwise two neighbours can both add it."),
        "take": text("Take the next waiting cell", "Continues until no cell of this island is waiting."),
        "spread": text("Number its neighbours", "Looks at the four cells beside it. Land without a number joins the island and the queue.",
                       "Every cell enters the queue once at most, so the whole map is done in one go.",
                       "Diagonal cells do not count here. Only cells that share a side are linked."),
        "done": text("Every cell has been looked at", "Returns the number of floods that were started."),
        "io": text("Read the input", "Reads the map and prints the number of islands."),
    },
    frames={
        "start": lambda e: memory.clear() or ("The map. No land has a number yet. " + GRID_NOTE, isles(e.a)),
        "scan": lambda e: MERGE,
        "new": isle_new,
        "take": remember("waiting", "r"),
        "spread": isle_spread,
        "done": lambda e: (f"Every cell has been looked at. {plural(e.result, 'flood')} {'were' if e.result != 1 else 'was'} started, so the answer is {e.result}.",
                           isles(e.b, waiting=[], answer=e.result)),
    },
    cases=[
        case("Example", "Three islands. The last two touch only at a corner, and that does not connect them.", ["1100", "1100", "0010", "0001"]),
        case("A bent island", "The flood goes around corners.", ["111", "101", "100"]),
        case("Only water", "No flood is ever started.", ["00", "00"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Surrounded Regions
# ═════════════════════════════════════════════════════════════════════════════

def fort(v, now=None, flip=False, waiting=None, **extra):
    safe = v.safe
    tones = {(r, c): "out" for r in range(v.rows) for c in range(v.cols) if v.board[r][c] == "X"}
    tones.update({c: "good" for c in safe})
    shown = [list(row) for row in v.board]
    if flip:
        for r in range(v.rows):
            for c in range(v.cols):
                if shown[r][c] == "O" and (r, c) not in safe:
                    shown[r][c], tones[(r, c)] = "X", "bad"
    if now:
        tones[now] = "now"
    return board(grid("board", shown, "the board", cols=range(v.cols), heads=range(v.rows), tones=tones),
                 line_up("queue", "waiting", [at(c) for c in (v.waiting if waiting is None else waiting)], 6), **extra)


def fort_spread(e):
    if not e.alone:
        return MERGE
    v, here = e.a, (e.a.r, e.a.c)
    new = list(v.waiting)[len(memory["before"]):]
    said = (f"Take {at(here)}. The O beside it, {listed(new)}, is connected to the border through it. So it is safe as well." if len(new) == 1 else
            f"Take {at(here)}. The O's beside it, {listed(new)}, are connected to the border through it. They are safe as well." if new else
            f"Take {at(here)}. No new O beside it.")
    return said, fort(v, here)


def fort_flip(e):
    v = e.b
    lost = [(r, c) for r in range(v.rows) for c in range(v.cols) if v.board[r][c] == "O" and (r, c) not in v.safe]
    kept = len(v.safe)
    if not lost:
        return "The queue is empty, and every O is green: all of them can reach the border. None is surrounded, so nothing changes.", fort(v, captured=0)
    return [("The queue is empty. Green O's can reach the border. The others cannot, so they are surrounded.", fort(v),
             ask("Which O's are captured now?", "those that are not green", ("the green ones", "Green means connected to the border. Those escape."))),
            (f"Turn the {plural(len(lost), 'surrounded O')} into X. {plural(kept, 'O')} {'stays' if kept == 1 else 'stay'}.", fort(v, flip=True, captured=len(lost)))]


explain(
    "Surrounded Regions", "board", "capture",
    plain="On a board with X and O, a group of connected O's is captured if X's surround it completely. A group that touches the edge of the board escapes. Turn all "
          "captured O's into X.",
    slow="For every O, you could search for a way to the border. Large groups would be searched again for each of their cells.",
    idea="Turn the question around. Instead of asking which O's are surrounded, ask which ones are NOT. Those are exactly the O's you can reach from the border. Flood from "
         "there, and everything the flood did not reach is captured.",
    recipe=dict(graph="Every O is a point, linked to the O's above, below, left and right.",
                memory="Which O's are safe, and a queue of safe cells whose neighbours are unchecked.",
                step="Take a safe cell. Every O beside it is safe too.",
                why="A group escapes only if one of its cells is on the border. The flood starts at all of those at once.",
                answer="The board, with every O that was not reached turned into X."),
    time="O(rows · columns)", space="O(rows · columns)",
    legend={"now": "current cell", "good": "safe", "bad": "captured", "out": "X"},
    why=intro("Why starting at the border is easier.",
              ("Is the O in the middle surrounded? Looking from inside, you must explore its whole group before you know.",
               board(grid("b", [list("XXXX"), list("XOOX"), list("XXOX"), list("XXOX")], tones={(1, 1): "now"}))),
              ("This group sneaks out at the bottom. One single cell on the border saves all of it.",
               board(grid("b", [list("XXXX"), list("XOOX"), list("XXOX"), list("XXOX")], tones={(3, 2): "good"}))),
              ("So start there. From the border cell, everything connected is safe: the answer for the whole group in one flood.",
               board(grid("b", [list("XXXX"), list("XOOX"), list("XXOX"), list("XXOX")], tones={(3, 2): "good", (2, 2): "good", (1, 2): "good", (1, 1): "good"})),
               ask("One cell of a group lies on the border. How many cells of the group are saved?", "all of them", ("only that one", "The group stands or falls together."))),
              label="The key insight"),
    notes={"cpp": "The board is changed in place, so the function returns nothing.",
           "java": "The board is changed in place. Collecting the output in one StringBuilder is much faster than printing line by line.",
           "python": "Strings cannot be changed in Python, so a new board is built."},
    blocks={
        "border": text("Start at the border", "Every O on the edge of the board is safe and goes into the queue.",
                       "Starting at many cells at once is no problem: the queue does not care where its cells come from."),
        "take": text("Take the next safe cell", "Continues until no safe cell is waiting."),
        "spread": text("Its neighbours are safe too", "Every O beside a safe cell is safe and joins the queue.",
                       "Being safe spreads through a connected group, cell by cell."),
        "flip": text("Capture the rest", "Every cell that is not safe becomes X. X's stay X anyway.", None,
                     "Flipping while the flood is still running would cut it off."),
        "io": text("Read the input", "Reads the board and prints the result."),
    },
    frames={
        "border": lambda e: memory.clear() or ((f"O's on the border can never be surrounded. They are safe (green): {listed(sorted(e.a.safe))}." if e.a.safe else
                                                "There is no O on the border, so no O is safe.") + " " + GRID_NOTE, fort(e.a, waiting=list(e.a.waiting))),
        "take": remember("waiting", "r"),
        "spread": fort_spread,
        "flip": fort_flip,
    },
    cases=[
        case("Example", "One group is captured. The O at the bottom touches the border and escapes.", ["XXXX", "XOOX", "XXOX", "XOXX"]),
        case("A way out", "The group reaches the border around a corner.", ["XXXXX", "XOOXX", "XXOXX", "XXOOO"]),
        case("Everything on the border", "On a board with two rows every cell lies on the border.", ["OX", "XO"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Pacific Atlantic Water Flow
# ═════════════════════════════════════════════════════════════════════════════

OCEAN = ["Pacific", "Atlantic"]


def coast(v, now=None, waiting=(), **extra):
    a, b = v.wet
    tones = {**{c: "a" for c in a}, **{c: "b" for c in b}, **{c: "good" for c in a & b}}
    if now:
        tones[now] = "now"
    return board(grid("h", v.h, "heights: the Pacific is above and left, the Atlantic below and right", cols=range(v.cols), heads=range(v.rows), tones=tones),
                 line_up("queue", "waiting", [at(c) for c in waiting], 6), **extra)


def coast_new(e):
    v = e.a
    if not hasattr(v, "waiting") or (hasattr(e.b, "ocean") and e.b.ocean == v.ocean):
        return MERGE
    sides = ("top and left", "bottom and right")[v.ocean]
    return (f"The {OCEAN[v.ocean]} touches the {sides} edges. Water on those cells reaches it at once. Now climb inland from there: which cells could send water down to them?",
            coast(v, waiting=v.waiting))


def coast_climb(e):
    if not e.alone:
        return MERGE
    v, here = e.a, (e.a.r, e.a.c)
    new = list(v.waiting)[len(memory["before"]):]
    around = [c for c in beside(here, v.rows, v.cols) if c not in v.wet[v.ocean]]
    h = v.h[v.r][v.c]
    if new:
        said = (f"From {at(here)}, height {h}, go uphill or level: {', '.join(f'{at(c)} has {v.h[c[0]][c[1]]}' for c in new)}. "
                f"Water from there runs down to here and on to the {OCEAN[v.ocean]}.")
    elif around:
        said = f"From {at(here)}, height {h}, the unvisited neighbours are lower: {', '.join(f'{at(c)} has {v.h[c[0]][c[1]]}' for c in around)}. Water cannot flow up, so stop here."
    else:
        return None
    lower = next((c for c in around if v.h[c[0]][c[1]] < h), None)
    question = None
    if new:
        c = new[0]
        question = ask(f"{at(here)} has height {h} and reaches the {OCEAN[v.ocean]}. Its neighbour {at(c)} has height {v.h[c[0]][c[1]]}. Does water from there reach it too?", "yes",
                       ("no", "Water flows from there down (or level) to here, and then on to the ocean."))
    elif lower:
        question = ask(f"{at(here)} has height {h}. Its neighbour {at(lower)} has only {v.h[lower[0]][lower[1]]}. Can water flow from there to here?", "no", ("yes", "That would be uphill."))
    return said, coast(v, here, v.waiting), question


explain(
    "Pacific Atlantic Water Flow", "board", "both_oceans",
    plain="Rain falls on a hilly island between two oceans. From each cell, water runs to neighbours that are lower or equally high. From which cells can it reach both oceans?",
    slow="Following the water down from each cell means one search per cell. On a 200 × 200 map that is up to 1.6 billion steps.",
    idea="Go backwards. Start in the ocean and climb: from a cell that reaches the ocean, step to neighbours that are at least as high. One flood per ocean is enough. The "
         "cells reached by both floods are the answer.",
    recipe=dict(graph="Every cell is a point. Going backwards, it is linked to neighbours that are as high or higher.",
                memory="For each ocean, the cells that reach it, and a queue.",
                step="Take a cell and climb to every neighbour that is not lower.",
                why="Water flows from A down to B exactly when you can climb from B up to A. So climbing finds all sources.",
                answer="The cells found by both floods."),
    time="O(rows · columns)", space="O(rows · columns)",
    legend={"now": "current cell", "a": "reaches the Pacific", "b": "reaches the Atlantic", "good": "reaches both", "bad": "walked again"},
    why=intro("Why going backwards saves so much work.",
              ("Follow the rain from one cell: 5, 4, 3, and out. To know this for all cells, you would start again from every single one.",
               board(grid("h", [[3, 4, 5, 6]], "heights, the ocean is on the left", tones={2: "now", 1: "a", 0: "a"}))),
              ("From 6 the water takes the same way: 5, 4, 3. You walk it all over again.", board(grid("h", [[3, 4, 5, 6]], "heights, the ocean is on the left", tones={3: "now", 2: "bad", 1: "bad", 0: "bad"}))),
              ("Now backwards: start at the ocean with 3 and climb. 4 is higher, 5 is higher, 6 is higher. One walk has settled all four cells.",
               board(grid("h", [[3, 4, 5, 6]], "heights, the ocean is on the left", tones={3: "a", 2: "a", 1: "a", 0: "a"})),
               ask("Climbing from the ocean, you stand on height 5. Next to it is a cell of height 2. May you go there?", "no", ("yes", "Water does not flow from 2 up to 5. Backwards you may only climb or stay level."))),
              label="The key insight"),
    notes={"cpp": "wet[0] is for the Pacific, wet[1] for the Atlantic, so one loop serves both.",
           "java": "wet[0] is for the Pacific, wet[1] for the Atlantic, so one loop serves both.",
           "python": "With sets, the cells that reach both oceans are simply wet[0] & wet[1]."},
    blocks={
        "start": text("Two empty records", "One per ocean: which cells send water there."),
        "ocean": text("One ocean at a time", "All cells on its coast reach it directly. They go into the queue together."),
        "take": text("Take the next cell", "Continues until nothing is waiting."),
        "climb": text("Climb to the neighbours", "A neighbour that is as high or higher sends its water here, so it reaches this ocean too.",
                      "Backwards means uphill. The comparison is turned around.",
                      "Going downhill here would answer a different question: where does ocean water flow?"),
        "done": text("Cells found twice", "Collects the cells that both floods reached, row by row."),
        "io": text("Read the input", "Reads the heights and prints the cells."),
    },
    frames={
        "start": lambda e: memory.clear() or ("The heights of the island. " + GRID_NOTE, coast(e.a)),
        "ocean": coast_new,
        "take": remember("waiting", "r"),
        "climb": coast_climb,
        "done": lambda e: (f"Green cells were reached from both oceans: {listed(e.result)}." if e.result else "No cell was reached twice.", coast(e.b)),
    },
    cases=[
        case("Example", "Climb from the Pacific first (blue), then from the Atlantic. Green is reached by both.", [[1, 2, 3], [8, 9, 4], [7, 6, 5]]),
        case("A valley", "Water in the low middle is trapped.", [[4, 4, 4], [4, 1, 4], [4, 4, 4]]),
        case("One row", "Every cell touches both oceans.", [[3, 1, 2]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Rotting Oranges
# ═════════════════════════════════════════════════════════════════════════════

def crate(v, wave, **extra):
    tones = {(r, c): "out" if x == 0 else "bad" if x == 2 else "good" for r, row in enumerate(v.grid) for c, x in enumerate(row)}
    tones.update({tuple(c): "now" for c in wave})
    return board(grid("grid", [["" if x == 0 else "rot" if x == 2 else "ok" for x in row] for row in v.grid], "the oranges", cols=range(v.cols), heads=range(v.rows), look="round",
                      tones=tones), minutes=v.minutes, fresh=v.fresh, **extra)


def crate_next(e):
    v = e.a
    if v.wave:
        left = f"{v.fresh} still fresh." if v.fresh else "None is fresh any more."
        return (f"Minute {v.minutes}: every fresh orange beside a rotten one turns bad, all at the same time: {listed(v.wave)}. {left}", crate(v, v.wave),
                ask(f"Minute {v.minutes} passes. {plural(len(v.wave) + v.fresh, 'orange')} {'was' if len(v.wave) + v.fresh == 1 else 'were'} fresh. How many turn bad now?", len(v.wave),
                    (len(v.wave) + v.fresh, "Only those directly beside a rotten one. The others need more time."), (0, "At least one fresh orange lies beside a rotten one."),
                    (len(v.wave) + 1, "Count again, and remember that diagonal neighbours do not count.")))
    return (f"In minute {v.minutes} nothing new turns bad, although {v.fresh} {'is' if v.fresh == 1 else 'are'} fresh. No rotten orange touches {'it' if v.fresh == 1 else 'them'}.", crate(v, []))


explain(
    "Rotting Oranges", "board", "minutes_to_rot",
    plain="Oranges lie in a crate, some of them rotten. Every minute the rot jumps to all fresh oranges right beside a rotten one. After how many minutes is everything rotten? "
          "Or do some stay fresh forever?",
    slow="Searching the whole crate again every minute works, but it looks at every cell each time. With 90,000 cells and many minutes that adds up to billions of looks.",
    idea="Only the oranges that turned bad in the last minute can infect new ones: all older ones have done their work. So keep just this newest wave, and let it create the "
         "next one. The number of waves is the number of minutes.",
    recipe=dict(graph="Every orange is a point, linked to the oranges beside it.",
                memory="The newest wave of rotten oranges, and how many are still fresh.",
                step="One minute: all fresh neighbours of the wave turn bad. They are the next wave.",
                why="The waves reach every orange in the earliest possible minute, because all rotten oranges start at once.",
                answer="The number of waves, or -1 if some orange stays fresh."),
    time="O(rows · columns)", space="O(rows · columns)",
    legend={"now": "turned bad just now", "bad": "rotten", "good": "fresh", "out": "empty"},
    why=intro("Why all rotten oranges start together.",
              ("Two rotten oranges at the ends. How long until the middle is rotten?", board(grid("o", [["rot", "ok", "ok", "ok", "rot"]], look="round", tones={0: "bad", 4: "bad", 1: "good", 2: "good", 3: "good"}))),
              ("If only the left one spread, it would take 4 minutes to walk through the row.",
               board(grid("o", [["rot", 1, 2, 3, 4]], look="round", tones={0: "bad", 1: "now", 2: "now", 3: "now", 4: "bad"}), minutes="too many")),
              ("But both spread at the same time. After minute 1 the two neighbours are bad, after minute 2 the middle. So put ALL rotten oranges into the first wave.",
               board(grid("o", [["rot", 1, 2, 1, "rot"]], look="round", tones={0: "bad", 1: "now", 2: "now", 3: "now", 4: "bad"}), minutes=2),
               ask("Both ends are rotten, three fresh oranges between them. How many minutes?", 2, (3, "The rot comes from both sides and meets in the middle."), (4, "That would be one side alone, walking the whole way."))),
              label="The key insight"),
    notes={"cpp": "grid is passed by value, because the function marks rotten oranges in it.",
           "java": "The loop needs both conditions: without a wave nothing can change, and without fresh oranges the time must stop.",
           "python": "The next wave is called following, because next is a built-in function."},
    blocks={
        "start": text("The first wave", "All oranges that are rotten at the beginning, together. Fresh ones are counted."),
        "minute": text("One minute passes", "Goes on as long as something is fresh and the last wave was not empty.",
                       None, "Without fresh > 0 the last wave would add one minute in which nothing happens."),
        "spread": text("The wave infects its neighbours", "Every fresh orange beside the wave turns bad and joins the next wave.",
                       "Marking it at once makes sure that no orange is counted twice."),
        "next": text("The new wave takes over", "Only the newest rotten oranges matter from now on.",
                     "All neighbours of older ones are rotten already."),
        "done": text("Is everything rotten?", "Returns the minutes, or -1 if an orange stayed fresh."),
        "io": text("Read the input", "Reads the crate and prints the answer."),
    },
    frames={
        "start": lambda e: (f"Minute 0. {plural(len(e.a.wave), 'orange')} {'is' if len(e.a.wave) == 1 else 'are'} rotten and {e.a.fresh} fresh. The rotten ones form the first wave.", crate(e.a, e.a.wave)),
        "minute": lambda e: MERGE,
        "spread": lambda e: MERGE,
        "next": crate_next,
        "done": lambda e: (f"No fresh orange is left after {plural(e.result, 'minute')}. That is the answer." if e.result >= 0 else
                           f"{plural(e.b.fresh, 'orange')} can never be reached, so the answer is -1.", crate(e.b, [], answer=e.result)),
    },
    cases=[
        case("Example", "One rotten orange in the corner.", [[2, 1, 1], [1, 1, 0], [0, 1, 1]]),
        case("Two sources", "The rot comes from both ends.", [[2, 1, 1, 1, 2], [1, 0, 0, 0, 1]]),
        case("Out of reach", "The orange at the bottom left has no neighbour.", [[2, 1, 1], [0, 1, 1], [1, 0, 1]]),
        case("Nothing fresh", "0 minutes, because there is nothing to wait for.", [[0, 2]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Distance to the Nearest Zero
# ═════════════════════════════════════════════════════════════════════════════

def rings(v, ring, done=False, **extra):
    known = {(r, c): "good" if d else "base" for r, row in enumerate(v.distance) for c, d in enumerate(row) if d != -1}
    known.update({tuple(c): "now" for c in ring})
    return board(grid("matrix", v.matrix, "matrix", tones={(r, c): "base" for r, row in enumerate(v.matrix) for c, x in enumerate(row) if x == 0}),
                 grid("distance", [[None if d == -1 else d for d in row] for row in v.distance], "distance to the nearest 0", tones=known), **extra)


def ring_next(e):
    v = e.a
    if not v.ring:
        return None
    return (f"Ring {v.steps}: every empty cell beside the last ring is {plural(v.steps, 'step')} away from a 0: {listed(v.ring) if len(v.ring) < 7 else plural(len(v.ring), 'cell')}.",
            rings(v, v.ring, steps=v.steps),
            ask(f"The cells next to ring {v.steps - 1} are filled now. Which number do they get?", v.steps,
                (v.steps - 1, "They are one step further than the ring before."), (v.steps + 1, "One step from the last ring is one more, not two.")))


explain(
    "Distance to the Nearest Zero", "board", "nearest_zero",
    plain="A grid holds 0s and 1s. For every cell, how many steps is it to the nearest 0, going up, down, left or right?",
    slow="Starting a search at each 1 means up to 90,000 searches over the same grid.",
    idea="Turn it around: do not let the 1s look for a 0, let the 0s spread out. All 0s start together, and the distance grows ring by ring. The first ring that touches a cell "
         "comes from its nearest 0.",
    recipe=dict(graph="Every cell is a point, linked to the cells beside it.",
                memory="The distance of every cell reached so far, and the newest ring.",
                step="All empty neighbours of the ring get a distance one larger. They are the next ring.",
                why="Rings come in order of distance. So the first number written into a cell is the smallest possible.",
                answer="The table of distances."),
    time="O(rows · columns)", space="O(rows · columns)",
    legend={"now": "newest ring", "good": "finished", "base": "a 0"},
    why=intro("One search from many starts.",
              ("Which 0 is nearest to the cell in the middle? It could search in all directions, and so could every other 1.", board(grid("m", [[0, 1, 1, 1, 1, 0]], tones={0: "base", 5: "base", 2: "now"}))),
              ("Instead, let both 0s send out a wave. After one step the cells beside them know their distance: 1.", board(grid("m", [[0, 1, None, None, 1, 0]], tones={0: "base", 5: "base", 1: "now", 4: "now"}))),
              ("After the next step the remaining two know theirs: 2. Each got its number from the 0 that was closer. Nobody had to compare.",
               board(grid("m", [[0, 1, 2, 2, 1, 0]], tones={0: "base", 5: "base", 1: "good", 4: "good", 2: "now", 3: "now"})),
               ask("Two waves run towards each other. Which one reaches a cell first?", "the one from the nearest 0", ("the one from the left", "Both move at the same speed, so the shorter way wins."))),
              label="The key insight"),
    notes={"cpp": "-1 means: not reached yet. It also keeps a cell from being visited twice.",
           "java": "-1 means: not reached yet. It also keeps a cell from being visited twice.",
           "python": "-1 means: not reached yet. It also keeps a cell from being visited twice."},
    blocks={
        "start": text("All zeros start together", "Their distance is 0. Every other cell is marked as not reached: -1."),
        "ring": text("One step further out", "Continues as long as the last ring was not empty."),
        "spread": text("Fill the neighbours", "Every cell beside the ring without a distance gets this one.",
                       "A cell that already has a number was reached by an earlier ring, so its number is smaller. It must stay."),
        "next": text("The new ring takes over", "Only the newest cells can have empty neighbours."),
        "done": text("Every cell is reached", "Returns the table. The statement promises at least one 0, so nothing stays at -1."),
        "io": text("Read the input", "Reads the matrix and prints the distances."),
    },
    frames={
        "start": lambda e: ("Every 0 has distance 0. Together they form ring 0. " + GRID_NOTE, rings(e.a, e.a.ring)),
        "ring": lambda e: MERGE,
        "spread": lambda e: MERGE,
        "next": ring_next,
        "done": lambda e: ("No empty cell is left. Every number is the distance to the nearest 0.", rings(e.b, [])),
    },
    cases=[
        case("Example", "The 0s are at the top. The rings move down.", [[0, 0, 0], [0, 1, 0], [1, 1, 1]]),
        case("Two waves meet", "Each cell gets its number from the closer corner.", [[0, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 0]]),
        case("Only zeros", "Nothing to do.", [[0, 0], [0, 0]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Shortest Path in Binary Matrix
# ═════════════════════════════════════════════════════════════════════════════

def maze(v, now=None, waiting=(), path=(), **extra):
    n = v.n
    shown = [["✕" if v.grid[r][c] else (v.visited[r][c] or None) for c in range(n)] for r in range(n)]
    tones = {(r, c): "wall" if v.grid[r][c] else "good" for r in range(n) for c in range(n) if v.grid[r][c] or v.visited[r][c]}
    tones.update({c: "a" for c in waiting})
    if now:
        tones[now] = "now"
    if path:
        tones = {**{k: t if t == "wall" else "out" for k, t in tones.items()}, **{c: "good" for c in path}}
    links = [(("grid", *a), ("grid", *b), "good") for a, b in zip(path, path[1:])]
    return board(grid("grid", shown, "how many cells the shortest way from the start has", cols=range(n), heads=range(n), tones=tones),
                 line_up("queue", "waiting", [at(c) for c in waiting], 6), links=links, **extra)


def maze_spread(e):
    if not e.alone:
        return MERGE
    v, here = e.a, (e.a.r, e.a.c)
    new = list(v.waiting)[len(memory["before"]):]
    d = v.visited[v.r][v.c]
    if not new:
        return f"Take {at(here)}. All free cells around it have a number already.", maze(v, here, v.waiting)
    return (f"Take {at(here)}, number {d}. Free cells around it, corners included, without a number: {listed(new)}. {'It is' if len(new) == 1 else 'They are'} cell number {d + 1} on {'its' if len(new) == 1 else 'their'} way.",
            maze(v, here, v.waiting),
            ask(f"{at(here)} is cell number {d} on its way. Which number do its new neighbours get?", d + 1, (d, "Stepping there adds one more cell."), (d + 2, "A diagonal step is one step, not two.")))


def maze_goal(e):
    v = e.a
    if not e.returned:
        return MERGE
    goal, path = (v.n - 1, v.n - 1), []
    cell = goal
    while True:
        path.insert(0, cell)
        if v.visited[cell[0]][cell[1]] == 1:
            break
        cell = next((y, x) for y in range(max(cell[0] - 1, 0), min(cell[0] + 2, v.n)) for x in range(max(cell[1] - 1, 0), min(cell[1] + 2, v.n))
                    if v.visited[y][x] == v.visited[cell[0]][cell[1]] - 1 and not v.grid[y][x])
    out = [(f"The goal comes out of the queue. Its number is {e.result}, and no shorter way can exist: all shorter ones were finished before.", maze(v, goal, v.waiting, answer=e.result))]
    if len(path) > 1:
        out.append((f"Walk back from the goal, always to a number one smaller. That is a shortest way: {e.result} cells.", maze(v, path=path, answer=e.result)))
    return out


explain(
    "Shortest Path in Binary Matrix", "board", "shortest_path",
    plain="Walk from the top left to the bottom right corner over free cells. You may step in all 8 directions, also diagonally. How many cells does the shortest walk use?",
    slow="Trying all walks explodes. And simply running towards the goal can end in front of a wall.",
    idea="Let the search spread evenly in all directions. First all cells one step away, then all two steps away, and so on. The first time a cell is reached, it was reached "
         "by a shortest way.",
    recipe=dict(graph="Every free cell is a point, linked to the free cells around it, corners included.",
                memory="For each cell, how many cells its shortest way has, and a queue.",
                step="Take the oldest waiting cell. Its new neighbours get a number one larger and wait at the end.",
                why="A queue hands out cells in the order of their distance: first in, first out.",
                answer="The number at the goal, or -1 if the queue runs empty before."),
    time="O(n²)", space="O(n²)",
    legend={"now": "current cell", "a": "waiting", "good": "finished, or on the path", "wall": "blocked", "out": "not on the path", "bad": "no way in"},
    why=intro("Why the queue finds the shortest way.",
              ("Four free cells in a square. From the start, all three others are one step away.", board(grid("m", [[1, 2], [2, 2]], tones={(0, 0): "now", (0, 1): "a", (1, 0): "a", (1, 1): "a"}))),
              ("You could also walk around: right, then down. That uses 3 cells. But the diagonal reached the corner first, with 2.",
               board(grid("m", [[1, 2], [2, 2]], tones={(0, 0): "good", (1, 1): "good"}), direct=2, around=3)),
              ("The queue keeps this order for you. All cells with number 2 wait before any cell with number 3. So a shorter way always arrives first.",
               board(grid("m", [[1, 2], [2, 2]], tones={(0, 0): "good", (0, 1): "good", (1, 0): "good", (1, 1): "good"})),
               ask("A cell already has the number 4. Later the search comes by again and would write 5. What do you do?", "keep the 4", ("write 5", "The first number came by a shorter way."))),
              label="The key insight"),
    notes={"cpp": "The loops over y and x also visit the cell itself. It has a number already, so it is skipped.",
           "java": "The loops over y and x also visit the cell itself. It has a number already, so it is skipped.",
           "python": "AROUND also contains (0, 0), the cell itself. It has a number already, so it is skipped."},
    blocks={
        "start": text("Begin at the top left", "It is cell number 1 of every way. If it is blocked, there is no way at all.",
                      None, "The answer counts cells, not steps, so the start is 1 and not 0."),
        "take": text("Take the oldest waiting cell", "The one that has waited longest is also the one closest to the start.",
                     None, "A stack instead of a queue would dive deep first and find long detours."),
        "goal": text("Is it the goal?", "The first time the goal comes out, its number is the answer."),
        "spread": text("Number the cells around it", "Every free cell without a number gets one more than this cell.",
                       "Cells that have a number were reached earlier, by a way that is no longer."),
        "none": text("No way", "Everything reachable was visited, and the goal was not among it."),
        "io": text("Read the input", "Reads the grid and prints the answer."),
    },
    frames={
        "start": lambda e: memory.clear() or ([("The first cell to look at is the start itself.", board(grid("grid", [["✕" if x else None for x in row] for row in e.a.grid], tones={(0, 0): "now"}))),
                                               ("It is blocked. There is no way: -1.", board(grid("grid", [["✕" if x else None for x in row] for row in e.a.grid], tones={(0, 0): "bad"}), answer=-1))]
                                              if e.returned else ("Begin at (0,0) with number 1. " + GRID_NOTE, maze(e.a, waiting=[(0, 0)]))),
        "take": remember("waiting", "r"),
        "goal": maze_goal,
        "spread": maze_spread,
        "none": lambda e: ("The queue is empty, and the goal has no number. It cannot be reached: -1.", maze(e.b, answer=-1)),
    },
    cases=[
        case("Example", "Diagonal steps make the way shorter.", [[0, 0, 0], [1, 1, 0], [1, 1, 0]]),
        case("Around a wall", "The direct way is blocked.", [[0, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [1, 1, 0, 0]]),
        case("No way", "The goal is walled in.", [[0, 0, 1], [0, 1, 1], [1, 1, 0]]),
        case("Start blocked", "Decided at once.", [[1, 0], [0, 0]]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Minimum Obstacle Removal
# ═════════════════════════════════════════════════════════════════════════════

def rubble(v, now=None, path=(), **extra):
    far = v.FAR
    tones = {(r, c): "good" for r in range(v.rows) for c in range(v.cols) if v.removed[r][c] < far}
    tones.update({c: "a" for c in v.line})
    if now:
        tones[now] = "now"
    if path:
        tones = {c: "good" for c in path}
    links = [(("removed", *a), ("removed", *b), "good") for a, b in zip(path, path[1:])]
    return board(grid("grid", [["✕" if x else "" for x in row] for row in v.grid], "the grid", tones={**{(r, c): "wall" for r in range(v.rows) for c in range(v.cols) if v.grid[r][c]}, **{c: "good" for c in path}, **({now: "now"} if now else {})}),
                 grid("removed", [[None if d >= far else d for d in row] for row in v.removed], "fewest obstacles removed to get here", tones=tones, cols=range(v.cols), heads=range(v.rows)),
                 line_up("line", "the line (front on the left)", [at(c) for c in v.line], 6), links=links, **extra)


def rubble_spread(e):
    if not e.alone:
        return MERGE
    v, here, before = e.a, (e.a.r, e.a.c), memory["removed"]
    changed = [c for c in beside(here, v.rows, v.cols) if v.removed[c[0]][c[1]] != before[c[0]][c[1]]]
    free = [c for c in changed if v.grid[c[0]][c[1]] == 0]
    walls = [c for c in changed if v.grid[c[0]][c[1]] == 1]
    d = v.removed[v.r][v.c]
    if not changed:
        return f"Take {at(here)} from the front. No neighbour gets cheaper through it.", rubble(v, here)
    said = f"Take {at(here)} from the front, cost {d}."
    if free:
        said += f" Free: {listed(free)}, still {d}, so to the FRONT of the line."
    if walls:
        said += f" Obstacle: {listed(walls)}, now {d + 1}, so to the BACK."
    c = (walls or free)[0]
    return (said, rubble(v, here),
            ask(f"{at(c)} is {'an obstacle' if walls else 'free'} and costs {v.removed[c[0]][c[1]]} in total. Where in the line does it go?", "to the back" if walls else "to the front",
                ("to the front", "It costs one more than the cells waiting now, so those come first.") if walls else ("to the back", "It costs nothing extra, so nothing waiting is cheaper. It may go first.")))


def rubble_take(e):
    if hasattr(e.a, "r"):
        memory["removed"] = [list(row) for row in e.a.removed]
    return MERGE


def rubble_done(e):
    v = e.b
    came, todo = {(0, 0): None}, [(0, 0)]
    for c in todo:  # only steps that add exactly what the table says
        for y, x in beside(c, v.rows, v.cols):
            if (y, x) not in came and v.removed[y][x] == v.removed[c[0]][c[1]] + v.grid[y][x]:
                came[(y, x)] = c
                todo.append((y, x))
    cell, path = (v.rows - 1, v.cols - 1), []
    while cell:
        path.insert(0, cell)
        cell = came[cell]
    broken = sum(v.grid[r][c] for r, c in path)
    return [(f"The line is empty. The goal says {e.result}: that many obstacles must go.", rubble(v, answer=e.result)),
            (f"One such way, in green. It breaks through {plural(broken, 'obstacle')}.", rubble(v, path=path, answer=e.result))]


explain(
    "Minimum Obstacle Removal", "board", "fewest_removals",
    plain="Walk from the top left to the bottom right corner. Free cells cost nothing. An obstacle in your way can be removed. How few obstacles do you have to remove?",
    slow="Trying which obstacles to remove means trying every combination of them.",
    idea="Count the cost of a way as the number of obstacles on it, so every step costs 0 or 1. Keep the waiting cells in a line, cheapest in front. A step that costs 0 goes to the "
         "front, a step that costs 1 to the back. The line then stays sorted all by itself.",
    recipe=dict(graph="Every cell is a point. Stepping onto a free cell costs 0, onto an obstacle 1.",
                memory="The smallest cost known for each cell, and a line of waiting cells, cheapest first.",
                step="Take the front cell. If a neighbour gets cheaper through it, note the cost and let it join: at the front for 0, at the back for 1.",
                why="The line only ever holds two different costs, d and d + 1, with all the d's in front. So the front is always the cheapest.",
                answer="The cost of the bottom right cell."),
    time="O(rows · columns)", space="O(rows · columns)",
    legend={"now": "current cell", "a": "waiting", "good": "cost known, or on the path", "wall": "obstacle", "bad": "costs a removal"},
    why=intro("Why an ordinary queue is not enough.",
              ("From the start S, two ways lead to the goal G: over one obstacle (2 steps), or around it over free cells (4 steps).",
               board(grid("m", [["S", "✕", "G"], ["", "", ""]], tones={(0, 0): "now", (0, 2): "good", (0, 1): "wall"}))),
              ("An ordinary queue counts steps, so it finds the short way first. But that one costs a removal.",
               board(grid("m", [["S", "✕", "G"], ["", "", ""]], tones={(0, 0): "bad", (0, 1): "bad", (0, 2): "bad"}), steps=2, removals=1)),
              ("Here steps are free, and only obstacles count. The long way costs nothing. So the cheapest cells must come first, not the nearest.",
               board(grid("m", [["S", "✕", "G"], ["", "", ""]], tones={(0, 0): "good", (1, 0): "good", (1, 1): "good", (1, 2): "good", (0, 2): "good", (0, 1): "wall"}), steps=4, removals=0),
               ask("Which way is better here: 2 steps with 1 removal, or 4 steps with 0 removals?", "4 steps, 0 removals", ("2 steps, 1 removal", "Only removals count in this problem. Steps are free."))),
              label="The key insight"),
    notes={"cpp": "deque allows adding and removing at both ends.", "java": "ArrayDeque allows adding and removing at both ends.", "python": "deque allows adding and removing at both ends."},
    blocks={
        "start": text("Everything is far away", "All costs start as a very large number, except the start with 0."),
        "take": text("Take the front cell", "It is the cheapest of all waiting cells."),
        "spread": text("Can a neighbour get cheaper?", "The cost through this cell is its cost plus 0 or 1. If that beats the known one, store it and let the neighbour join the line.",
                       "Front for 0 and back for 1 keeps the line sorted without any sorting. This is called 0-1 BFS.",
                       "Putting everything at the back finds ways with few steps, not ways with few obstacles."),
        "done": text("Read the goal", "Its cost cannot get any smaller now."),
        "io": text("Read the input", "Reads the grid and prints the number."),
    },
    frames={
        "start": lambda e: memory.clear() or ("The start costs nothing. No other cell has been reached. " + GRID_NOTE, rubble(e.a)),
        "take": rubble_take,
        "spread": rubble_spread,
        "done": rubble_done,
    },
    cases=[
        case("Example", "Two obstacles must go, whichever way you take.", [[0, 1, 1], [1, 1, 0], [1, 1, 0]]),
        case("A free detour", "The long way around costs nothing.", [[0, 1, 0], [0, 1, 0], [0, 0, 0]]),
        case("One wall", "The wall has no gap, so one obstacle must go.", [[0, 1, 0], [0, 1, 0]]),
    ])
