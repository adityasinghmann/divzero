import sys
from math import inf


def quietest(n, roads, limit):
    #@ start
    dist = [[inf] * (n + 1) for _ in range(n + 1)]
    for city in range(1, n + 1):
        dist[city][city] = 0
    for a, b, length in roads:
        dist[a][b] = dist[b][a] = length
    #@ middle
    for k in range(1, n + 1):
        #@ shorter
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    #@ count
    best, fewest = 0, n
    for city in range(1, n + 1):
        near = sum(d <= limit for d in dist[city]) - 1
        if near <= fewest:
            best, fewest = city, near
    #@ done
    return best


#@ io
n, m, *numbers = map(int, sys.stdin.read().split())
roads = [tuple(numbers[i * 3:i * 3 + 3]) for i in range(m)]
print(quietest(n, roads, numbers[-1]))
