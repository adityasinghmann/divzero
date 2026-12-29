import sys


def single(nums):
    #@ start
    every = 0
    #@ flip
    for x in nums:
        every ^= x
    #@ done
    return every


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(single(nums))
