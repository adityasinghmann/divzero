"""Backtracking on a board."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names

# ═════════════════════════════════════════════════════════════════════════════
# Word Search
# ═════════════════════════════════════════════════════════════════════════════

def trail(e):
    """The cells of all open calls that have found their letter."""
    return [(c.r, c.c) for c in e.calls if hasattr(c, "k")]


def letters(way, extra=None, tones=None, **values):
    """The board with the way so far: blue, and yellow where we are."""
    b = memory["board"]
    marks = {spot: "a" for spot in way[:-1]}
    if way:
        marks[way[-1]] = "now"
    marks.update(tones or {})
    word = memory["word"]
    k = len(way) if extra is None else extra
    links = [(("b", *p), ("b", *q), "a") for p, q in zip(way, way[1:])]
    return board(grid("b", b, "board", cols=range(len(b[0])), heads=range(len(b)), tones=marks), grid("w", list(word), "the word", tones={i: "out" for i in range(k)}), links=links, **values)


def article(letter):
    return "an" if letter.upper() in "AEFHILMNORSX" else "a"


def spell_rare(e):
    if not hasattr(e.b, "word") or hasattr(e.b, "letters") or not hasattr(e.a, "letters"):
        return MERGE
    v = e.a
    memory.clear()
    memory.update(board=[list(r) for r in e.b.board], word=v.word)
    w = e.b.word
    first, last = v.letters.count(w[0]), v.letters.count(w[-1])
    if v.word != w:
        return f"{w[0]} is on the board {plural(first, 'time')}, {w[-1]} only {plural(last, 'time')}. So look for the word backwards, {v.word}: the way is the same, but there are fewer places to begin.", letters([])
    return f"Look for {w}. Its first letter {w[0]} is on the board {plural(first, 'time')}. The last one is not rarer, so begin at the front.", letters([])


def spell_fits(e):
    if not e.returned:
        return MERGE
    v = e.a
    rows, cols = len(v.board), len(v.board[0])
    if v.k == 0 or not (0 <= v.r < rows and 0 <= v.c < cols):
        return MERGE
    way = trail(e)[:-1]
    want = v.word[v.k]
    if v.board[v.r][v.c] == "#":
        if memory["board"][v.r][v.c] != want:
            return MERGE
        return f"Row {v.r}, column {v.c} holds {article(want)} {want}, but we have used this cell already. It is marked, so it does not count.", letters(way, len(way), {(v.r, v.c): "bad"})
    return f"We need {article(want)} {want}. Row {v.r}, column {v.c} holds {v.board[v.r][v.c]}. No.", letters(way, len(way), {(v.r, v.c): "bad"})


def spell_last(e):
    if not e.returned:
        return MERGE
    way = trail(e)
    return f"Row {e.a.r}, column {e.a.c}: {e.a.word[e.a.k]}, the last letter. The word is complete: true.", letters(way, None, {s: "good" for s in way}, answer="true")


def spell_mark(e):
    v = e.a
    way = trail(e)
    letter = v.word[v.k]
    following = v.word[v.k + 1]
    here = f"Row {v.r}, column {v.c} holds {letter}."
    return ((f"{here} The word can begin here." if v.k == 0 else f"{here} It fits.") + f" Mark the cell as used, then look for {following} right, below, left and above.", letters(way),
            ask(f"We stand at {letter}. The next letter is {following}. Where can it be?", "right beside this cell", ("anywhere on the board", "Only moves to one of the four neighbours are allowed."), ("beside any cell of the way", "The word must continue from its last letter.")) if v.k == 1 else None)


def spell_undo(e):
    v = e.a
    if v.found:
        return MERGE
    way = trail(e)
    k = v.k
    return (f"No neighbour leads on from the {v.word[k]} in row {v.r}, column {v.c}. Dead end: unmark the cell, another way may need it. " + ("Go back one letter." if k else "Look for another beginning."), letters(way, k, {(v.r, v.c): "bad"}),
            ask(f"No neighbour of this {v.word[k]} fits. What now?", "go back one letter" if k else "try another beginning", ("the word is not on the board", "There may be another way."), ("jump to another cell", "Jumping is not allowed.")))


def spell_start(e):
    return MERGE


def spell_nowhere(e):
    return f"Every cell has been tried as the beginning. {memory['word']} is not on the board: false.", letters([], answer="false")


MAP = ["ABCE", "SFCS", "ADEE"]


def scrap(tones, links=(), **values):
    return board(grid("b", [list(r) for r in MAP], "board", tones=tones), links=[(("b", *p), ("b", *q), "a") for p, q in links], **values)


explain(
    "Word Search", "board", ("exists", "spell"),
    plain="Can you spell a word on a board of letters by moving from cell to neighbouring cell, without using a cell twice?",
    slow="Listing all ways on the board and comparing them with the word: a 6 × 6 board has almost 2 million ways with 15 cells.",
    idea="Follow the word letter by letter. From each cell, only a neighbour with the RIGHT next letter is interesting. Mark the cells on the way as used. When it goes no further, unmark the last cell, step back, and try another direction.",
    recipe=dict(keep="The way so far, marked on the board itself, and the number of the next letter.", start="Try every cell as the beginning.", step="Does the cell hold the right letter? Mark it, ask the four neighbours, unmark it.",
                why="A wrong letter ends a way at once, so hardly any of the 2 million ways is walked to its end.", answer="true, as soon as the last letter is found. false, if no beginning works."),
    time="O(cells · 3^length) in the worst case, much less in practice", space="O(length)", legend={"now": "we stand here", "a": "the way so far", "bad": "does not fit, or a dead end", "good": "the word", "out": "found letters"},
    why=intro("Like a finger on the board.",
              ("Look for ABCCED. Put your finger on an A. The next letter must be B, right beside it. Only one of the neighbours has it, so go there.", scrap({(0, 0): "a", (0, 1): "now", (1, 0): "bad"}, [((0, 0), (0, 1))])),
              ("Follow the letters: A B C C E D. At each cell, only a neighbour with the right letter counts. All other ways end at once.", scrap({s: "good" for s in ((0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1))}, [((0, 0), (0, 1)), ((0, 1), (0, 2)), ((0, 2), (1, 2)), ((1, 2), (2, 2)), ((2, 2), (2, 1))])),
              ("Now ABCB. After A B C you need a B again. There is one right beside, but you have just come from it. A cell may be used only once, so mark the way.", scrap({(0, 0): "a", (0, 1): "bad", (0, 2): "now"}, [((0, 0), (0, 1)), ((0, 1), (0, 2))]),
               ask("When you step back from a cell, what happens to its mark?", "it is removed", ("it stays", "Another way may need this cell."))),
              label="The key insight"),
    notes={"cpp": "|| stops at the first true. So the other directions are not even tried once the word is found.", "java": "|| stops at the first true. So the other directions are not even tried once the word is found.", "python": "or stops at the first True. So the other directions are not even tried once the word is found."},
    blocks={
        "rare": text("Begin with the rarer end", "A word can be followed from either end. The end whose letter is rarer has fewer places to begin.", None, "A board full of A and the word AAAAAAAAAAAAAAB: from the front, that is a million ways that all fail at the last letter. From the back, it is clear at once."),
        "start": text("Every cell as the beginning", "Tries the cells row by row, until one of them works."),
        "fits": text("The right letter?", "Outside the board, a wrong letter, or a used cell (marked with #): this way ends here."),
        "last": text("The last letter?", "Then the word is complete."),
        "mark": text("Mark the cell", "# is no letter, so the cell cannot be used a second time on this way."),
        "around": text("Ask the neighbours", "The same question for the next letter, in all four directions."),
        "undo": text("Unmark the cell", "Puts the letter back, because another way may need this cell.", None, "Without it, each failed attempt would leave holes in the board."),
        "nowhere": text("Nothing found", "No cell works as the beginning."),
        "io": text("Read the input", "Reads the board and the word."),
    },
    frames={"rare": spell_rare, "start": spell_start, "fits": spell_fits, "last": spell_last, "mark": spell_mark, "around": lambda e: MERGE, "undo": spell_undo, "nowhere": spell_nowhere},
    cases=[
        case("Example", "Found, although some steps lead nowhere.", MAP, "SEECCB"),
        case("The same cell twice", "The way would have to go back.", MAP, "ABCB"),
        case("A wrong turn", "The first B is a dead end, the other one works.", ["BAB", "CXX", "DXX"], "ABCD"),
        case("One letter", "The first letter is also the last one.", ["XY"], "Y"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# N-Queens Count
# ═════════════════════════════════════════════════════════════════════════════

def chess(n, queens, row=None, tones=None, **values):
    """queens: the column of the queen in each row. Attacked cells of the rows below are dimmed."""
    cells = [["Q" if r < len(queens) and queens[r] == c else None for c in range(n)] for r in range(n)]
    marks = {}
    for r in range(len(queens), n):
        for c in range(n):
            if any(c == q or abs(c - q) == r - k for k, q in enumerate(queens)):
                marks[r, c] = "out"
                cells[r][c] = "×"
    marks.update({(r, q): "a" for r, q in enumerate(queens)})
    marks.update(tones or {})
    return board(grid("b", cells, "the board (Q: a queen, ×: attacked)", cols=range(n), heads=range(n), tones=marks), solutions=memory["found"], **values)


def queen_full(e):
    v = e.a
    if hasattr(e.b, "ways"):
        return MERGE
    if len(e.calls) == 1:
        memory.clear()
        memory.update(queens=[], blocked=[], found=0, n=v.n)
        return "Every row must hold exactly one queen. So go row by row, and ask only: in which column?", chess(v.n, [])
    if not e.returned:
        memory["blocked"] = []
        return MERGE
    memory["found"] += 1
    q = memory["queens"]
    return (f"All {v.n} rows are filled, and no queen attacks another." if v.n > 1 else "The only row is filled.") + f" That is solution number {memory['found']}.", chess(v.n, q, None, {(r, c): "good" for r, c in enumerate(q)})


def queen_free(e):
    v = e.a
    if v.columns[v.c] or v.falling[v.row - v.c + v.n] or v.rising[v.row + v.c]:
        memory["blocked"].append(v.c)
    return MERGE


def queen_choose(e):
    v = e.a
    r, c = v.row, v.c
    skipped = [k for k in memory["blocked"] if k < c]
    memory["blocked"] = []
    free = [k for k in range(v.n) if not any(k == q or abs(k - q) == r - i for i, q in enumerate(memory["queens"]))]
    memory["queens"].append(c)
    attacked = f"{'Column' if len(skipped) == 1 else 'Columns'} {names(skipped)} {'is' if len(skipped) == 1 else 'are'} attacked. " if skipped else ""
    return (f"Row {r}: {attacked}Column {c} is free. Place a queen. It attacks its column and both diagonals.", chess(v.n, memory["queens"], None, {(r, c): "now"}),
            ask(f"Which columns are free in row {r}?", names(free), *[(names(o), w) for o, w in ((list(range(v.n)), "Queens above attack some of them."), (free[1:] or [k for k in range(v.n) if k not in free][:1], "Look at the columns and both diagonals of the queens above.")) if o != free][:2]) if 0 < r else None)


def queen_undo(e):
    v = e.a
    gone = memory["queens"].pop()
    memory["blocked"] = []
    return f"Everything with this queen in row {v.row}, column {gone} has been tried. Take it away. {'Try the next column.' if gone + 1 < v.n else 'It was the last column.'}", chess(v.n, memory["queens"], None, {(v.row, gone): "bad"})


def queen_back(e):
    v = e.a
    n, row = v.n, v.row
    if row == 0:
        return f"Every column has been tried in row 0. {plural(e.result, 'way')} to place {plural(n, 'queen')}.", chess(n, [], answer=e.result)
    if all(any(k == q or abs(k - q) == row - i for i, q in enumerate(memory["queens"])) for k in range(n)):
        memory["blocked"] = []
        return (f"Row {row}: every column is attacked. No queen fits, so this cannot be completed. Go back to row {row - 1}.", chess(n, memory["queens"], None, {(row, k): "bad" for k in range(n)}),
                ask(f"Every column in row {row} is attacked. What does that mean?", "a queen above must move", ("skip this row", "Then one queen too few would be placed."), ("there is no solution", "Another place for a queen above may work.")))
    memory["blocked"] = []
    return MERGE


def four(queens, tones=None, **values):
    memory["found"] = 0
    shown = chess(4, queens, None, tones, **values)
    for (r, c), tone in (tones or {}).items():
        if tone == "now":
            shown["board"]["grids"][0]["rows"][r][c] = "Q"
    return shown


explain(
    "N-Queens Count", "board", "place",
    plain="Place n queens on an n × n chessboard so that none can attack another. In how many ways is that possible?",
    slow="Choosing any n cells: for n = 8 there are more than 4 billion choices.",
    idea="Each row holds exactly one queen, so go row by row and choose only a column. Whether a cell is attacked can be answered at once with three lists: used columns, used falling diagonals, used rising diagonals. If a row has no free cell, go back and move the queen above.",
    recipe=dict(keep="Which columns and which diagonals are taken.", start="An empty board, row 0.", step="For each free column: place a queen, solve the next row, take the queen away.",
                why="On a falling diagonal, row - column is always the same. On a rising one, row + column is. So one number describes a whole diagonal.", answer="1 for each time the last row is filled, all added up."),
    time="O(n!) at most, much less in practice", space="O(n)", legend={"now": "placed just now", "a": "a queen", "out": "attacked", "bad": "does not work", "good": "a solution", "b": "one diagonal", "c": "the other diagonal"},
    why=intro("Three questions instead of a search.",
              ("A queen attacks her row, her column and both diagonals. So two queens never share a row: with 4 rows and 4 queens, each row gets exactly one.", four([], {(1, 1): "now", **{(1, c): "bad" for c in (0, 2, 3)}, **{(r, 1): "bad" for r in (0, 2, 3)}, (0, 0): "bad", (2, 2): "bad", (3, 3): "bad", (0, 2): "bad", (2, 0): "bad"})),
              ("Is a cell attacked by a queen further up? Look at row minus column along a falling diagonal: 1 - 0, 2 - 1, 3 - 2. Always 1! One number for the whole diagonal.", four([], {(1, 0): "b", (2, 1): "b", (3, 2): "b"}), ask("Row 2, column 1 and row 3, column 0: what do they have in common?", "row + column is 3", ("row - column is 3", "2 - 1 = 1, but 3 - 0 = 3."), ("nothing", "They lie on the same rising diagonal."))),
              ("Along a rising diagonal, row PLUS column stays the same: 3 + 0, 2 + 1, 1 + 2, 0 + 3. So three small lists of yes and no answer everything, without looking at the board.", four([], {(3, 0): "c", (2, 1): "c", (1, 2): "c", (0, 3): "c"})),
              ("And if a row has no free cell at all? Then a queen above stands wrong. Take the last one away and try her next column.", four([0, 2], {(2, c): "bad" for c in range(4)})),
              label="The key insight"),
    notes={"cpp": "row - c can be negative, so n is added to get a valid place in the list.", "java": "row - c can be negative, so n is added to get a valid place in the array.", "python": "row - c can be negative, so n is added. (Python would accept negative places, but it is clearer this way.)"},
    blocks={
        "full": text("All rows filled?", "Then the queens stand correctly: one more way."),
        "free": text("Is the cell attacked?", "Its column, its falling diagonal and its rising diagonal must all be free."),
        "choose": text("Place a queen", "Marks the column and both diagonals as taken."),
        "deeper": text("The next row", "Counts the ways to fill the remaining rows."),
        "undo": text("Take her away", "Frees the column and the diagonals again."),
        "back": text("The sum for this row", "If no column was free, it is 0, and the row above goes on."),
        "io": text("Read the input", "Reads n, creates the three empty lists, and prints the count."),
    },
    frames={"full": queen_full, "free": queen_free, "choose": queen_choose, "deeper": lambda e: MERGE, "undo": queen_undo, "back": queen_back},
    cases=[
        case("Example", "Two solutions, and one is the mirror image of the other.", 4),
        case("Three queens", "There is no way at all.", 3),
        case("One queen", "One way.", 1),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Sudoku Solver
# ═════════════════════════════════════════════════════════════════════════════

def paper(b, tones=None, **values):
    marks = {(r, c): "base" for r, c in memory["given"]}
    marks.update(tones or {})
    left = sum(x == "." for line in b for x in line)
    return board(grid("s", [[None if x == "." else x for x in line] for line in b], None, tones=marks, look="sudoku"), **{"empty cells": left, **values})


def sudoku_pick(e):
    v = e.a
    if len(e.calls) == 1 and not hasattr(e.b, "options"):
        memory.clear()
        memory.update(given=[(r, c) for r in range(9) for c in range(9) if v.board[r][c] != "."], tried={})
        n = 81 - len(memory["given"])
        return f"{plural(n, 'empty cell')}. For each of them, ask: which digits are not yet in its row, its column or its 3 × 3 box? Begin where the fewest digits are possible.", paper(v.board)
    return MERGE


def seen_by(b, r, c):
    """The cells that share the row, the column or the box with this one."""
    return {(r, k) for k in range(9)} | {(k, c) for k in range(9)} | {(r // 3 * 3 + k // 3, c // 3 * 3 + k % 3) for k in range(9)}


def sudoku_choose(e):
    v = e.a
    r, c, d = v.row, v.col, v.digit
    can = v.options[r, c]
    around = {s: "a" for s in seen_by(v.board, r, c)}
    if len(can) == 1:
        said = f"Row {r}, column {c}: the row, the column and the box (blue) already hold every digit except {d}. So it must be {d}."
        quiz = ask(f"In row {r}, column {c}, only one digit is possible. Which one?", d, *[(x, f"There is a {x} in the row, the column or the box already.") for x in "123456789" if x != d][int(d) % 6:int(d) % 6 + 2])
    elif d == can[0]:
        said = f"No cell has a single possibility. Row {r}, column {c} has the fewest: {names(can)}. We cannot know which is right, so try {d} and see how far it gets."
        quiz = None
    else:
        said = f"Row {r}, column {c}: {can[can.index(d) - 1]} was wrong. Now try {d}."
        quiz = None
    return said, paper(v.board, {**around, (r, c): "now"}), quiz


def sudoku_stuck(e):
    v = e.a
    r, c = v.row, v.col
    if v.options[r, c]:
        return MERGE
    return (f"Row {r}, column {c}: all nine digits are already in its row, column or box. Nothing fits! So something we tried before was wrong.", paper(v.board, {**{s: "a" for s in seen_by(v.board, r, c)}, (r, c): "bad"}),
            ask(f"No digit fits in row {r}, column {c}. What does that mean?", "an earlier guess was wrong", ("the puzzle has no solution", "It has exactly one. We took a wrong turn."), ("leave the cell empty", "Every cell has to be filled.")))


def sudoku_undo(e):
    v = e.a
    r, c = v.row, v.col
    return f"Erase the {v.digit} in row {r}, column {c}. " + ("It was the only possibility there, so the mistake is further back." if len(v.options[r, c]) == 1 else "This was the guess."), paper(v.board, {(r, c): "bad"})


def sudoku_full(e):
    if not e.returned:
        return MERGE
    return "No cell is empty any more, and every digit was placed without a conflict. Solved!", paper(e.a.board, {(r, c): "good" for r in range(9) for c in range(9) if (r, c) not in memory["given"]})


SOLVED = "534678912 672195348 198342567 859761423 426853791 713924856 961537284 287419635 345286179".split()


def holes(*spots):
    return ["".join("." if (r, c) in spots else x for c, x in enumerate(line)) for r, line in enumerate(SOLVED)]


def sheet(b, tones=None, **values):
    memory["given"] = [(r, c) for r in range(9) for c in range(9) if b[r][c] != "."]
    return board(grid("s", [[None if x == "." else x for x in line] for line in b], None, tones=tones, look="sudoku"), **values)


REAL = ["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]
GUESS = ["417369825", ".3.1.8947", "..87.4316", ".2..3716.", "7.1.86432", "3.6.1275.", ".8.643571", "573291684", "164875293"]

explain(
    "Sudoku Solver", "board", "solve",
    plain="Fill the empty cells of a Sudoku so that each row, each column and each 3 × 3 box contains the digits 1 to 9.",
    slow="Trying all digits in all empty cells: for 51 empty cells that is a number with 49 digits.",
    idea="Do what a person does: look for the cell with the fewest possible digits. Often only one fits, then write it. If several fit, try one and go on. If some cell runs out of digits, the guess was wrong: erase back to it and try the next one.",
    recipe=dict(keep="The board itself.", start="The given digits.", step="Pick the empty cell with the fewest possible digits. Try each of them: write it, solve the rest, erase it.",
                why="Every cell must be filled somehow. So one of the digits that are possible there is the right one, and the others lead to a contradiction sooner or later.", answer="The board, when no cell is empty."),
    time="Exponential in the worst case, but only a few guesses in practice", space="O(empty cells)", legend={"now": "written just now", "a": "its row, column and box", "base": "given", "good": "solved", "bad": "wrong"},
    why=intro("Look for the cell without a choice.",
              ("Which digit belongs into the empty cell in the middle? Look at its row, its column and its box.", sheet(holes((4, 4)), {(4, 4): "now"})),
              ("Together they hold 1, 2, 3, 4, 6, 7, 8 and 9. Only 5 is missing. No guessing needed, it is certain.", sheet(holes((4, 4)), {**{s: "a" for s in seen_by(None, 4, 4)}, (4, 4): "good"})),
              ("So always begin with the cell that has the fewest possibilities. In a hard Sudoku, there comes a moment when no cell has only one. Then you have to guess, and be able to go back.", sheet(GUESS, {(1, 0): "now", (1, 2): "now"}),
               ask("One cell allows 2 digits, another one 5. Where do you guess?", "at the cell with 2", ("at the cell with 5", "Then only 1 guess in 5 is right."), ("it does not matter", "With 2 possibilities, every second guess is right."))),
              label="The key insight"),
    notes={"cpp": "board is passed by reference, so every try is written into the same board and must be erased.", "java": "The array is shared by all calls, so every try must be erased.", "python": "The board is shared by all calls, so every try must be erased."},
    blocks={
        "pick": text("The cell with the fewest digits", "Goes through all empty cells and counts what is possible in each.", None, "Simply taking the first empty cell also works, but hard puzzles take many times longer."),
        "digits": text("Which digits are possible?", "Those that are not in the row, the column or the box."),
        "full": text("No empty cell?", "Then the puzzle is solved."),
        "choose": text("Try a digit", "Writes it into the cell."),
        "deeper": text("Solve the rest", "The same with one empty cell less. If that works, everything is done."),
        "undo": text("Erase it", "The rest could not be solved with this digit."),
        "stuck": text("Nothing fits", "Every digit failed here, so something further back is wrong."),
        "io": text("Read the input", "Reads the board, solves it, and prints it."),
    },
    frames={"pick": sudoku_pick, "full": sudoku_full, "choose": sudoku_choose, "deeper": lambda e: MERGE, "undo": sudoku_undo, "stuck": sudoku_stuck},
    cases=[
        case("A few cells", "Each one has only a single possibility, if you begin in the right place.", holes((0, 0), (0, 1), (1, 0), (4, 4), (8, 8))),
        case("A wrong guess", "Two digits are possible, and the first one leads nowhere.", GUESS),
        case("A whole puzzle", "51 empty cells, and never a guess.", REAL),
    ])
