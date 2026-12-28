import sys
from collections import deque

STEPS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def count_islands(grid):
    #@ start
    rows, cols, count = len(grid), len(grid[0]), 0
    island = [[0] * cols for _ in range(rows)]
    waiting = deque()
    #@ scan
    for i in range(rows * cols):
        r0, c0 = divmod(i, cols)
        if grid[r0][c0] == "0" or island[r0][c0]:
            continue
        #@ new
        count += 1
        island[r0][c0] = count
        waiting.append((r0, c0))
        #@ take
        while waiting:
            r, c = waiting.popleft()
            #@ spread
            for dr, dc in STEPS:
                y, x = r + dr, c + dc
                if y < 0 or x < 0 or y == rows or x == cols:
                    continue
                if grid[y][x] == "0" or island[y][x]:
                    continue
                island[y][x] = count
                waiting.append((y, x))
    #@ done
    return count


#@ io
_, _, *grid = sys.stdin.read().split()
print(count_islands(grid))
