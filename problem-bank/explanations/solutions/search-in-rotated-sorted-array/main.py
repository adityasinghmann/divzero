import sys


def search(nums, target):
    #@ start
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        #@ middle
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        #@ side
        if nums[lo] <= nums[mid]:
            #@ left
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        #@ right
        else:
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    #@ done
    return -1


#@ io
_, *nums, target = map(int, sys.stdin.read().split())
print(search(nums, target))
