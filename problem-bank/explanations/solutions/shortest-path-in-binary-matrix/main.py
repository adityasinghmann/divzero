import sys
from collections import deque

AROUND = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)]


def shortest_path(grid):
    #@ start
    n = len(grid)
    if grid[0][0] == 1:
        return -1
    visited = [[0] * n for _ in range(n)]
    visited[0][0] = 1
    waiting = deque([(0, 0)])
    #@ take
    while waiting:
        r, c = waiting.popleft()
        #@ goal
        if r == n - 1 and c == n - 1:
            return visited[r][c]
        #@ spread
        for dr, dc in AROUND:
            y, x = r + dr, c + dc
            if y < 0 or x < 0 or y == n or x == n or grid[y][x] == 1 or visited[y][x]:
                continue
            visited[y][x] = visited[r][c] + 1
            waiting.append((y, x))
    #@ none
    return -1


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
grid = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print(shortest_path(grid))
