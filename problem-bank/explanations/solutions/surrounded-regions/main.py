import sys
from collections import deque

STEPS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def capture(board):
    #@ border
    rows, cols = len(board), len(board[0])
    edge = {(r, c) for r in range(rows) for c in range(cols)
            if r in (0, rows - 1) or c in (0, cols - 1)}
    waiting = deque(cell for cell in sorted(edge) if board[cell[0]][cell[1]] == "O")
    safe = set(waiting)
    #@ take
    while waiting:
        r, c = waiting.popleft()
        #@ spread
        for dr, dc in STEPS:
            y, x = r + dr, c + dc
            if y < 0 or x < 0 or y == rows or x == cols:
                continue
            if board[y][x] == "X" or (y, x) in safe:
                continue
            safe.add((y, x))
            waiting.append((y, x))
    #@ flip
    return [["O" if (r, c) in safe else "X" for c in range(cols)] for r in range(rows)]


#@ io
_, _, *board = sys.stdin.read().split()
for row in capture(board):
    print("".join(row))
