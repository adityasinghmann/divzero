import sys
from heapq import heappop, heappush
from math import inf


def last_arrival(n, edges, start):
    #@ graph
    arrows = [[] for _ in range(n + 1)]
    for u, v, w in edges:
        arrows[u].append((v, w))
    #@ start
    best = [inf] * (n + 1)
    best[start] = 0
    waiting = [(0, start)]
    #@ take
    while waiting:
        now, u = heappop(waiting)
        #@ stale
        if now > best[u]:
            continue
        #@ relax
        for v, w in arrows[u]:
            if now + w < best[v]:
                best[v] = now + w
                heappush(waiting, (best[v], v))
    #@ done
    last = max(best[1:])
    return last if last < inf else -1


#@ io
n, m, *numbers = map(int, sys.stdin.read().split())
edges = [tuple(numbers[i * 3:i * 3 + 3]) for i in range(m)]
print(last_arrival(n, edges, numbers[-1]))
