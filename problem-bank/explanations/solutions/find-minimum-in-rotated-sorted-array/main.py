import sys


def smallest(nums):
    #@ start
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        #@ middle
        mid = (lo + hi) // 2
        #@ cut
        if nums[mid] > nums[hi]:
            lo = mid + 1
        else:
            hi = mid
    #@ done
    return nums[lo]


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(smallest(nums))
