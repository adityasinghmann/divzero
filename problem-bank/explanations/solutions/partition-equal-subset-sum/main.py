import sys


def can_split(nums):
    #@ half
    total = sum(nums)
    if total % 2 == 1:
        return False
    half = total // 2
    #@ start
    n = len(nums)
    can = [[False] * (half + 1) for _ in range(n + 1)]
    can[0][0] = True
    #@ item
    for i in range(1, n + 1):
        x = nums[i - 1]
        #@ sum
        for s in range(half + 1):
            #@ leave
            can[i][s] = can[i - 1][s]
            #@ take
            if x <= s and can[i - 1][s - x]:
                can[i][s] = True
    #@ done
    return can[n][half]


#@ io
data = list(map(int, sys.stdin.read().split()))
print("true" if can_split(data[1:]) else "false")
