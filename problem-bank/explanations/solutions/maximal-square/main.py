import sys


def largest_square(matrix):
    #@ table
    rows, cols = len(matrix), len(matrix[0])
    side = [[0] * (cols + 1) for _ in range(rows + 1)]
    best = 0
    #@ cells
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            #@ zero
            if matrix[r - 1][c - 1] == "0":
                side[r][c] = 0
            #@ grow
            else:
                above, left = side[r - 1][c], side[r][c - 1]
                corner = side[r - 1][c - 1]
                side[r][c] = 1 + min(above, left, corner)
                best = max(best, side[r][c])
    #@ done
    return best * best


#@ io
_, _, *matrix = sys.stdin.read().split()
print(largest_square(matrix))
