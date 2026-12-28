import sys
from math import inf


def cheapest(n, flights, src, dst, k):
    #@ start
    cost = [inf] * n
    cost[src] = 0
    #@ round
    for flight in range(1, k + 2):
        after = cost[:]
        #@ fly
        for a, b, price in flights:
            if cost[a] + price < after[b]:
                after[b] = cost[a] + price
        #@ finish
        cost = after
    #@ done
    return cost[dst] if cost[dst] < inf else -1


#@ io
n, m, *numbers = map(int, sys.stdin.read().split())
flights = [tuple(numbers[i * 3:i * 3 + 3]) for i in range(m)]
print(cheapest(n, flights, *numbers[-3:]))
