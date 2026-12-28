import sys
from math import inf


def connect_all(points):
    #@ start
    total = 0
    cost = [inf] * len(points)
    outside = set(range(len(points)))
    cost[0] = 0
    #@ pick
    while outside:
        p = min(outside, key=lambda q: (cost[q], q))
        outside.remove(p)
        total += cost[p]
        #@ update
        x, y = points[p]
        for q in outside:
            cost[q] = min(cost[q], abs(points[q][0] - x) + abs(points[q][1] - y))
    #@ done
    return total


#@ io
_, *numbers = map(int, sys.stdin.read().split())
print(connect_all(list(zip(numbers[::2], numbers[1::2]))))
