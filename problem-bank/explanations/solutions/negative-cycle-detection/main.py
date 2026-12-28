import sys


def negative_cycle(n, edges):
    #@ start
    cost = [0] * (n + 1)
    #@ round
    for round in range(1, n + 1):
        changed = False
        #@ relax
        for u, v, w in edges:
            if cost[u] + w < cost[v]:
                cost[v] = cost[u] + w
                changed = True
        #@ calm
        if not changed:
            return False
    #@ done
    return True


#@ io
n, m, *numbers = map(int, sys.stdin.read().split())
edges = [tuple(numbers[i * 3:i * 3 + 3]) for i in range(m)]
print("true" if negative_cycle(n, edges) else "false")
