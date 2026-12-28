import sys


def cheapest_path(grid):
    #@ table
    WALL = 1000000000
    rows, cols = len(grid), len(grid[0])
    cost = [[0] * cols for _ in range(rows)]
    #@ cells
    for r in range(rows):
        for c in range(cols):
            #@ first
            if r == 0 and c == 0:
                cost[r][c] = grid[r][c]
            #@ cheaper
            else:
                above = cost[r - 1][c] if r > 0 else WALL
                left = cost[r][c - 1] if c > 0 else WALL
                cost[r][c] = grid[r][c] + min(above, left)
    #@ done
    return cost[rows - 1][cols - 1]


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
grid = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print(cheapest_path(grid))
