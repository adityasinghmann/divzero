import sys
from collections import deque

STEPS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def fewest_removals(grid):
    #@ start
    FAR = 1000000000
    rows, cols = len(grid), len(grid[0])
    removed = [[FAR] * cols for _ in range(rows)]
    removed[0][0] = 0
    line = deque([(0, 0)])
    #@ take
    while line:
        r, c = line.popleft()
        #@ spread
        for dr, dc in STEPS:
            y, x = r + dr, c + dc
            if y < 0 or x < 0 or y == rows or x == cols:
                continue
            total = removed[r][c] + grid[y][x]
            if total >= removed[y][x]:
                continue
            removed[y][x] = total
            if grid[y][x] == 0:
                line.appendleft((y, x))
            else:
                line.append((y, x))
    #@ done
    return removed[rows - 1][cols - 1]


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
grid = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print(fewest_removals(grid))
