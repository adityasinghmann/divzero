import sys


def product_except_self(nums):
    #@ start
    n = len(nums)
    out = [None] * n
    before = after = 1
    #@ left
    for i in range(n):
        out[i] = before
        before *= nums[i]
    #@ right
    for i in range(n - 1, -1, -1):
        out[i] *= after
        after *= nums[i]
    #@ done
    return out


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(*product_except_self(nums))
