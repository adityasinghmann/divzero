import sys


def max_circular(nums):
    #@ start
    high = low = total = 0
    best = worst = nums[0]
    for x in nums:
        #@ high
        high = max(x, high + x)
        best = max(best, high)
        #@ low
        low = min(x, low + x)
        worst = min(worst, low)
        total += x
    #@ negative
    if best < 0:
        return best
    #@ done
    return max(best, total - worst)


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(max_circular(nums))
