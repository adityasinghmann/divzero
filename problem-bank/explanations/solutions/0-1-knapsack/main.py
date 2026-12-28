import sys


def knapsack(capacity, weight, value):
    #@ start
    n = len(weight)
    best = [[0] * (capacity + 1) for _ in range(n + 1)]
    #@ item
    for i in range(1, n + 1):
        w, v = weight[i - 1], value[i - 1]
        #@ room
        for c in range(capacity + 1):
            #@ leave
            best[i][c] = best[i - 1][c]
            #@ take
            if w <= c:
                best[i][c] = max(best[i][c], best[i - 1][c - w] + v)
    #@ done
    return best[n][capacity]


#@ io
data = list(map(int, sys.stdin.read().split()))
print(knapsack(data[0], data[2::2], data[3::2]))
