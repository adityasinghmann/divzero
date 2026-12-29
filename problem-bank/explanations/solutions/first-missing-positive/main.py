import sys


def first_missing(nums):
    #@ place
    n = len(nums)
    for i in range(n):
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            #@ swap
            home = nums[i] - 1
            nums[i], nums[home] = nums[home], nums[i]
    #@ search
    for i in range(n):
        if nums[i] != i + 1:
            return i + 1
    #@ full
    return n + 1


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(first_missing(nums))
