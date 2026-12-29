import sys


def at_most(nums, k):
    #@ start
    count = [0] * (len(nums) + 1)
    left = different = pieces = 0
    for right, x in enumerate(nums):
        #@ enter
        if count[x] == 0:
            different += 1
        count[x] += 1
        while different > k:
            #@ shrink
            count[nums[left]] -= 1
            if count[nums[left]] == 0:
                different -= 1
            left += 1
        #@ add
        pieces += right - left + 1
    #@ total
    return pieces


def exactly(nums, k):
    #@ both
    most = at_most(nums, k)
    fewer = at_most(nums, k - 1)
    #@ subtract
    return most - fewer


#@ io
_, *nums, k = map(int, sys.stdin.read().split())
print(exactly(nums, k))
