import sys


def two_singles(nums):
    #@ start
    both = 0
    #@ flip
    for x in nums:
        both ^= x
    #@ split
    bit = both & -both
    one = other = 0
    #@ groups
    for x in nums:
        if x & bit:
            one ^= x
        else:
            other ^= x
    #@ done
    return min(one, other), max(one, other)


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(*two_singles(nums))
