import sys


def count_paths(grid):
    #@ table
    rows, cols = len(grid), len(grid[0])
    ways = [[0] * cols for _ in range(rows)]
    #@ cells
    for r in range(rows):
        for c in range(cols):
            #@ blocked
            if grid[r][c] == 1:
                ways[r][c] = 0
            #@ first
            elif r == 0 and c == 0:
                ways[r][c] = 1
            #@ add
            else:
                above = ways[r - 1][c] if r > 0 else 0
                left = ways[r][c - 1] if c > 0 else 0
                ways[r][c] = above + left
    #@ done
    return ways[rows - 1][cols - 1]


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
grid = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print(count_paths(grid))
