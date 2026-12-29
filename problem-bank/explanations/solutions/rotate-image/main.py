import sys


def rotate(matrix):
    #@ flip
    n = len(matrix)
    for r in range(n):
        for c in range(r + 1, n):
            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
    #@ turn
    for row in matrix:
        row.reverse()


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
matrix = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
rotate(matrix)
for row in matrix:
    print(*row)
