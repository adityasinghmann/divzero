import sys


def max_subarray(nums):
    #@ start
    here = best = nums[0]
    for i in range(1, len(nums)):
        #@ choose
        here = max(nums[i], here + nums[i])
        #@ best
        best = max(best, here)
    #@ done
    return best


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(max_subarray(nums))
