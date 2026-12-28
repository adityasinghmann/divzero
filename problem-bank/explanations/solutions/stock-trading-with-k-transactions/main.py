import sys


def best_profit(k, prices):
    #@ table
    n = len(prices)
    profit = [[0] * n for _ in range(k + 1)]
    #@ trade
    for t in range(1, k + 1):
        bought = -prices[0]
        #@ day
        for d in range(1, n):
            #@ sell
            profit[t][d] = max(profit[t][d - 1], bought + prices[d])
            #@ buy
            bought = max(bought, profit[t - 1][d] - prices[d])
    #@ done
    return profit[k][n - 1]


#@ io
data = list(map(int, sys.stdin.read().split()))
print(best_profit(data[0], data[2:]))
