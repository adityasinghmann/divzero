import sys


def peak(nums):
    #@ start
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        #@ middle
        mid = (lo + hi) // 2
        #@ cut
        if nums[mid] < nums[mid + 1]:
            lo = mid + 1
        else:
            hi = mid
    #@ done
    return lo


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(peak(nums))
