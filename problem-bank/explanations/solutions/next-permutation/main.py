import sys


def next_permutation(nums):
    #@ dip
    i = len(nums) - 2
    while i >= 0 and nums[i] >= nums[i + 1]:
        i -= 1
    #@ partner
    if i >= 0:
        j = len(nums) - 1
        while nums[j] <= nums[i]:
            j -= 1
        #@ swap
        nums[i], nums[j] = nums[j], nums[i]
    #@ tail
    nums[i + 1:] = reversed(nums[i + 1:])


#@ io
_, *nums = map(int, sys.stdin.read().split())
next_permutation(nums)
print(*nums)
