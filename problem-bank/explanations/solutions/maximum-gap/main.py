import sys


def maximum_gap(nums):
    #@ start
    n, low, high = len(nums), min(nums), max(nums)
    if low == high:
        return 0
    #@ width
    width = max(1, (high - low) // (n - 1))
    count = (high - low) // width + 1
    least, most = [float("inf")] * count, [-1] * count
    for x in nums:
        #@ drop
        b = (x - low) // width
        least[b] = min(least[b], x)
        most[b] = max(most[b], x)
    #@ -
    gap, before = 0, low
    for b in range(count):
        #@ empty
        if most[b] < 0:
            continue
        #@ gap
        gap = max(gap, least[b] - before)
        before = most[b]
    #@ done
    return gap


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(maximum_gap(nums))
