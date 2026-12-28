import sys


def best_profit(prices):
    #@ first
    IMPOSSIBLE = -1000000000
    n = len(prices)
    hold, sold, rest = [0] * n, [0] * n, [0] * n
    hold[0] = -prices[0]
    sold[0] = IMPOSSIBLE
    rest[0] = 0
    #@ day
    for d in range(1, n):
        #@ hold
        hold[d] = max(hold[d - 1], rest[d - 1] - prices[d])
        #@ sold
        sold[d] = hold[d - 1] + prices[d]
        #@ rest
        rest[d] = max(rest[d - 1], sold[d - 1])
    #@ done
    return max(sold[n - 1], rest[n - 1])


#@ io
data = list(map(int, sys.stdin.read().split()))
print(best_profit(data[1:]))
