import sys


def shortest_tour(cost):
    #@ table
    NONE = 1000000000
    n = len(cost)
    everyone = (1 << n) - 1
    best = [[NONE] * n for _ in range(everyone + 1)]
    best[1][0] = 0
    #@ states
    for seen in range(1, everyone + 1, 2):
        for last in range(n):
            if best[seen][last] == NONE:
                continue
            #@ go
            for next in range(1, n):
                if seen >> next & 1:
                    continue
                total = best[seen][last] + cost[last][next]
                more = seen | 1 << next
                best[more][next] = min(best[more][next], total)
    #@ home
    return min(best[everyone][last] + cost[last][0] for last in range(1, n))


#@ io
n, _, *cells = map(int, sys.stdin.read().split())
print(shortest_tour([cells[r * n:(r + 1) * n] for r in range(n)]))
