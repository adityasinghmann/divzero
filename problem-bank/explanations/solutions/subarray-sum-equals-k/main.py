import sys


def count_subarrays(nums, k):
    #@ start
    seen = {0: 1}
    now = total = 0
    for x in nums:
        #@ look
        now += x
        total += seen.get(now - k, 0)
        #@ add
        seen[now] = seen.get(now, 0) + 1
    #@ done
    return total


#@ io
_, *nums, k = map(int, sys.stdin.read().split())
print(count_subarrays(nums, k))
