import sys


def sum_of_totals(nums):
    #@ start
    seen = 0
    #@ collect
    for x in nums:
        seen |= x
    #@ done
    return seen << (len(nums) - 1)


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(sum_of_totals(nums))
