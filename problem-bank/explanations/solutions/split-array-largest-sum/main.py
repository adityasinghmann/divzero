import sys


def parts_needed(nums, limit):
    #@ fill
    parts, total = 1, 0
    for x in nums:
        if total + x > limit:
            parts += 1
            total = 0
        total += x
    return parts


def smallest_limit(nums, k):
    #@ start
    lo, hi = max(nums), sum(nums)
    while lo < hi:
        #@ middle
        mid = (lo + hi) // 2
        parts = parts_needed(nums, mid)
        #@ cut
        if parts <= k:
            hi = mid
        else:
            lo = mid + 1
    #@ done
    return lo


#@ io
_, *nums, k = map(int, sys.stdin.read().split())
print(smallest_limit(nums, k))
