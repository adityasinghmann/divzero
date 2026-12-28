import sys


#@ find
def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
#@ -


def count_provinces(linked):
    #@ start
    n = groups = len(linked)
    parent = list(range(n))
    #@ look
    for i in range(n):
        for j in range(i):
            if linked[i][j] == 0:
                continue
            #@ join
            a, b = find(parent, i), find(parent, j)
            if a != b:
                parent[a] = b
                groups -= 1
    #@ done
    return groups


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
linked = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
print(count_provinces(linked))
