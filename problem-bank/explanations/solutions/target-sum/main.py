import sys


def count_signs(nums, target):
    #@ goal
    total = sum(nums)
    if abs(target) > total or (total + target) % 2 != 0:
        return 0
    goal = (total + target) // 2
    #@ start
    n = len(nums)
    ways = [[0] * (goal + 1) for _ in range(n + 1)]
    ways[0][0] = 1
    #@ item
    for i in range(1, n + 1):
        x = nums[i - 1]
        #@ sum
        for s in range(goal + 1):
            #@ minus
            ways[i][s] = ways[i - 1][s]
            #@ plus
            if x <= s:
                ways[i][s] += ways[i - 1][s - x]
    #@ done
    return ways[n][goal]


#@ io
data = list(map(int, sys.stdin.read().split()))
print(count_signs(data[1:-1], data[-1]))
