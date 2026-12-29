import sys


def shortest(nums, target):
    #@ start
    left = total = 0
    best = len(nums) + 1
    for right, x in enumerate(nums):
        #@ enter
        total += x
        while total >= target:
            #@ shrink
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1
    #@ done
    return 0 if best > len(nums) else best


#@ io
_, *nums, target = map(int, sys.stdin.read().split())
print(shortest(nums, target))
