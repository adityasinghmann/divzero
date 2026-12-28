import sys

STEPS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def minutes_to_rot(grid):
    #@ start
    rows, cols, minutes = len(grid), len(grid[0]), 0
    cells = [(r, c) for r in range(rows) for c in range(cols)]
    wave = [(r, c) for r, c in cells if grid[r][c] == 2]
    fresh = sum(grid[r][c] == 1 for r, c in cells)
    #@ minute
    while fresh > 0 and wave:
        minutes += 1
        following = []
        #@ spread
        for r, c in wave:
            for dr, dc in STEPS:
                y, x = r + dr, c + dc
                if y < 0 or x < 0 or y == rows or x == cols:
                    continue
                if grid[y][x] != 1:
                    continue
                grid[y][x] = 2
                fresh -= 1
                following.append((y, x))
        #@ next
        wave = following
    #@ done
    return minutes if fresh == 0 else -1


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
grid = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print(minutes_to_rot(grid))
