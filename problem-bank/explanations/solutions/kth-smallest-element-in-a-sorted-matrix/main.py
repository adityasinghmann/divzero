import sys


def count_up_to(matrix, limit):
    #@ stairs
    n, count = len(matrix), 0
    c = n - 1
    for row in matrix:
        while c >= 0 and row[c] > limit:
            c -= 1
        count += c + 1
    return count


def kth_smallest(matrix, k):
    #@ start
    lo, hi = matrix[0][0], matrix[-1][-1]
    while lo < hi:
        #@ middle
        mid = (lo + hi) // 2
        count = count_up_to(matrix, mid)
        #@ cut
        if count >= k:
            hi = mid
        else:
            lo = mid + 1
    #@ done
    return lo


#@ io
rows, cols, *cells, k = map(int, sys.stdin.read().split())
matrix = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print(kth_smallest(matrix, k))
