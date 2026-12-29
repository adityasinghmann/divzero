import sys


def first_at_least(nums, x):
    #@ start
    lo, hi = 0, len(nums)
    while lo < hi:
        #@ middle
        mid = (lo + hi) // 2
        if nums[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    #@ border
    return lo


def positions(nums, target):
    #@ first
    first = first_at_least(nums, target)
    #@ missing
    if first == len(nums) or nums[first] != target:
        return -1, -1
    #@ last
    last = first_at_least(nums, target + 1) - 1
    return first, last


#@ io
_, *nums, target = map(int, sys.stdin.read().split())
print(*positions(nums, target))
