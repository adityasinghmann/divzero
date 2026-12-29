import sys


def corner_sums(matrix):
    #@ table
    rows, cols = len(matrix), len(matrix[0])
    sums = [[0] * (cols + 1) for _ in range(rows + 1)]
    #@ walk
    for r in range(rows):
        for c in range(cols):
            #@ fill
            both = sums[r][c + 1] + sums[r + 1][c] - sums[r][c]
            sums[r + 1][c + 1] = matrix[r][c] + both
    #@ ready
    return sums
#@ -


def ask(sums, r1, c1, r2, c2):
    #@ ask
    whole = sums[r2 + 1][c2 + 1]
    above, left, corner = sums[r1][c2 + 1], sums[r2 + 1][c1], sums[r1][c1]
    return whole - above - left + corner


#@ io
rows, cols, *numbers = map(int, sys.stdin.read().split())
matrix = [numbers[r * cols:(r + 1) * cols] for r in range(rows)]
sums = corner_sums(matrix)
queries = numbers[rows * cols + 1:]
print(*(ask(sums, *queries[i:i + 4]) for i in range(0, len(queries), 4)), sep="\n")
