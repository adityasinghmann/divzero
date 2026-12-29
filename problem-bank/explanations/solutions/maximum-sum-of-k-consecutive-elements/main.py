import sys


def largest_sum(nums, k):
    #@ first
    total = sum(nums[:k])
    best = total
    for i in range(k, len(nums)):
        #@ slide
        total += nums[i] - nums[i - k]
        #@ record
        best = max(best, total)
    #@ done
    return best


#@ io
_, *nums, k = map(int, sys.stdin.read().split())
print(largest_sum(nums, k))
