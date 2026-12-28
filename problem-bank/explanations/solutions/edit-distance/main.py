import sys


def edit_distance(a, b):
    #@ table
    n, m = len(a), len(b)
    edits = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    #@ cells
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            #@ same
            if a[i - 1] == b[j - 1]:
                edits[i][j] = edits[i - 1][j - 1]
            #@ differ
            else:
                replace = edits[i - 1][j - 1]
                remove = edits[i - 1][j]
                insert = edits[i][j - 1]
                edits[i][j] = 1 + min(replace, remove, insert)
    #@ done
    return edits[n][m]


#@ io
a, b = sys.stdin.read().split()
print(edit_distance(a, b))
