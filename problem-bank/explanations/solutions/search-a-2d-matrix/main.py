import sys


def contains(matrix, target):
    #@ start
    rows, cols = len(matrix), len(matrix[0])
    lo, hi = 0, rows * cols - 1
    while lo <= hi:
        #@ middle
        mid = (lo + hi) // 2
        value = matrix[mid // cols][mid % cols]
        if value == target:
            return True
        #@ cut
        if value < target:
            lo = mid + 1
        else:
            hi = mid - 1
    #@ done
    return False


#@ io
rows, cols, *cells, target = map(int, sys.stdin.read().split())
matrix = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print("true" if contains(matrix, target) else "false")
