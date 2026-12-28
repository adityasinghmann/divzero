import sys


def rob(money):
    #@ start
    n = len(money)
    best = [0] * (n + 1)
    best[1] = money[0]
    #@ loop
    for i in range(2, n + 1):
        #@ choose
        skip = best[i - 1]
        take = best[i - 2] + money[i - 1]
        best[i] = max(skip, take)
    #@ done
    return best[n]


#@ io
data = list(map(int, sys.stdin.read().split()))
print(rob(data[1:]))
