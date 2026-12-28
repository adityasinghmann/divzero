import sys

STEPS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def nearest_zero(matrix):
    #@ start
    rows, cols, steps = len(matrix), len(matrix[0]), 0
    distance = [[0 if cell == 0 else -1 for cell in row] for row in matrix]
    ring = [(r, c) for r in range(rows) for c in range(cols) if matrix[r][c] == 0]
    #@ ring
    while ring:
        steps += 1
        following = []
        #@ spread
        for r, c in ring:
            for dr, dc in STEPS:
                y, x = r + dr, c + dc
                if y < 0 or x < 0 or y == rows or x == cols:
                    continue
                if distance[y][x] != -1:
                    continue
                distance[y][x] = steps
                following.append((y, x))
        #@ next
        ring = following
    #@ done
    return distance


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
matrix = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
for row in nearest_zero(matrix):
    print(*row)
