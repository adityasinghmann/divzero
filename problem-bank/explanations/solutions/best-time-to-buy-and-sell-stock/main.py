import sys


def best_profit(prices):
    #@ start
    cheapest, best = prices[0], 0
    for price in prices:
        #@ sell
        best = max(best, price - cheapest)
        #@ buy
        cheapest = min(cheapest, price)
    #@ done
    return best


#@ io
_, *prices = map(int, sys.stdin.read().split())
print(best_profit(prices))
