import sys


def combinations(amount, coins):
    #@ start
    n = len(coins)
    ways = [[0] * (amount + 1) for _ in range(n + 1)]
    ways[0][0] = 1
    #@ coin
    for i in range(1, n + 1):
        coin = coins[i - 1]
        #@ amount
        for a in range(amount + 1):
            #@ without
            ways[i][a] = ways[i - 1][a]
            #@ with
            if coin <= a:
                ways[i][a] += ways[i][a - coin]
    #@ done
    return ways[n][amount]


#@ io
data = list(map(int, sys.stdin.read().split()))
print(combinations(data[0], data[2:]))
