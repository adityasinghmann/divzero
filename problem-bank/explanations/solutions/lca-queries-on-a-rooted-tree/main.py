import sys


def meet(parent, queries):
    #@ depth
    n = len(parent)
    depth, out = [0] * n, []
    for x in range(1, n):
        depth[x] = depth[parent[x]] + 1
    #@ double
    up = [parent]
    while 1 << len(up) < n:
        half = up[-1]
        up.append([half[y] for y in half])
    for a, b in queries:
        #@ deeper
        if depth[a] < depth[b]:
            a, b = b, a
        #@ level
        gap = depth[a] - depth[b]
        for k in range(len(up)):
            if gap >> k & 1:
                a = up[k][a]
        #@ jump
        for row in reversed(up):
            if row[a] != row[b]:
                a, b = row[a], row[b]
        #@ answer
        out.append(a if a == b else parent[a])
    #@ done
    return out


#@ io
n, *numbers = map(int, sys.stdin.read().split())
parent, pairs = [0, *numbers[:n]], numbers[n + 1:]  # the root is its own parent
print(*meet(parent, [*zip(pairs[::2], pairs[1::2])]), sep="\n")
