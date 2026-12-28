import sys


def cheapest_order(dims):
    #@ single
    n = len(dims) - 1
    cost = [[0] * n for _ in range(n)]
    #@ piece
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            cost[i][j] = 1000000000
            #@ split
            for k in range(i, j):
                join = dims[i] * dims[k + 1] * dims[j + 1]
                total = cost[i][k] + cost[k + 1][j] + join
                cost[i][j] = min(cost[i][j], total)
    #@ done
    return cost[0][n - 1]


#@ io
data = list(map(int, sys.stdin.read().split()))
print(cheapest_order(data[1:]))
