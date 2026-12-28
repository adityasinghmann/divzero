import sys


def fewest_coins(coins, amount):
    #@ start
    IMPOSSIBLE = 1000000000
    fewest = [IMPOSSIBLE] * (amount + 1)
    fewest[0] = 0
    #@ loop
    for a in range(1, amount + 1):
        #@ coin
        for coin in coins:
            #@ try
            if coin <= a:
                fewest[a] = min(fewest[a], fewest[a - coin] + 1)
    #@ done
    return fewest[amount] if fewest[amount] < IMPOSSIBLE else -1


#@ io
data = list(map(int, sys.stdin.read().split()))
print(fewest_coins(data[1:-1], data[-1]))
