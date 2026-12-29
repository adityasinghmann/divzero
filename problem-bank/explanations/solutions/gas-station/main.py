import sys


def best_start(gas, cost):
    #@ start
    start = tank = total = 0
    for i in range(len(gas)):
        #@ drive
        tank += gas[i] - cost[i]
        total += gas[i] - cost[i]
        #@ empty
        if tank < 0:
            start = i + 1
            tank = 0
    #@ done
    return start if total >= 0 else -1


#@ io
n, *numbers = map(int, sys.stdin.read().split())
print(best_start(numbers[:n], numbers[n + 1:]))
