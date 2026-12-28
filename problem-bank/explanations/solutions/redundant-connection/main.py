import sys


#@ find
def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
#@ -


def extra_edge(edges):
    #@ start
    parent = list(range(len(edges) + 1))
    #@ take
    for u, v in edges:
        a, b = find(parent, u), find(parent, v)
        #@ same
        if a == b:
            return u, v
        #@ join
        parent[a] = b
    #@ never
    return 0, 0


#@ io
_, *numbers = map(int, sys.stdin.read().split())
print(*extra_edge(list(zip(numbers[::2], numbers[1::2]))))
