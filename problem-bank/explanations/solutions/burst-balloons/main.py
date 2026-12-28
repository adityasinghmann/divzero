import sys


def most_coins(nums):
    #@ border
    a = [1] + nums + [1]
    n = len(a)
    best = [[0] * n for _ in range(n)]
    #@ gap
    for width in range(2, n):
        for l in range(n - width):
            r = l + width
            #@ last
            for k in range(l + 1, r):
                coins = best[l][k] + a[l] * a[k] * a[r] + best[k][r]
                best[l][r] = max(best[l][r], coins)
    #@ done
    return best[0][n - 1]


#@ io
data = list(map(int, sys.stdin.read().split()))
print(most_coins(data[1:]))
