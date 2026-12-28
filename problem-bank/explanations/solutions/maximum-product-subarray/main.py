import sys


def max_product(nums):
    #@ start
    n = len(nums)
    high, low = [0] * n, [0] * n
    high[0] = low[0] = nums[0]
    best = nums[0]
    #@ loop
    for i in range(1, n):
        #@ extend
        x = nums[i]
        a = high[i - 1] * x
        b = low[i - 1] * x
        #@ keep
        high[i] = max(x, a, b)
        low[i] = min(x, a, b)
        best = max(best, high[i])
    #@ done
    return best


#@ io
data = list(map(int, sys.stdin.read().split()))
print(max_product(data[1:]))
