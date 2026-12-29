import sys


def spiral(matrix):
    #@ start
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    out = []
    while top <= bottom and left <= right:
        #@ east
        for c in range(left, right + 1):
            out.append(matrix[top][c])
        top += 1
        #@ south
        for r in range(top, bottom + 1):
            out.append(matrix[r][right])
        right -= 1
        #@ stop
        if top > bottom or left > right:
            break
        #@ west
        for c in range(right, left - 1, -1):
            out.append(matrix[bottom][c])
        bottom -= 1
        #@ north
        for r in range(bottom, top - 1, -1):
            out.append(matrix[r][left])
        left += 1
    #@ done
    return out


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
matrix = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print(*spiral(matrix))
