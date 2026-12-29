import sys


def possible(board, r, c):
    #@ digits
    box = [board[r // 3 * 3 + k // 3][c // 3 * 3 + k % 3] for k in range(9)]
    seen = {*board[r], *(row[c] for row in board), *box}
    return [digit for digit in "123456789" if digit not in seen]


def solve(board):
    #@ pick
    empty = [(r, c) for r in range(9) for c in range(9) if board[r][c] == "."]
    options = {cell: possible(board, *cell) for cell in empty}
    #@ full
    if not empty:
        return True
    #@ pick
    row, col = min(empty, key=lambda cell: len(options[cell]))
    for digit in options[row, col]:
        #@ choose
        board[row][col] = digit
        #@ deeper
        if solve(board):
            return True
        #@ undo
        board[row][col] = "."
    #@ stuck
    return False


#@ io
_, _, *rows = sys.stdin.read().split()
board = [list(row) for row in rows]
solve(board)
print(*("".join(row) for row in board), sep="\n")
