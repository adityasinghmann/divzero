import sys


def two_sum(nums, target):
    #@ init
    left, right = 0, len(nums) - 1
    #@ loop
    while left < right:
        #@ sum
        total = nums[left] + nums[right]
        #@ found
        if total == target:
            return left + 1, right + 1
        #@ need-more
        elif total < target:
            left += 1
        #@ need-less
        else:
            right -= 1
    #@ no-pair
    return -1, -1


#@ io
data = list(map(int, sys.stdin.read().split()))
n = data[0]
nums, target = data[1:n + 1], data[n + 1]
print(*two_sum(nums, target))
