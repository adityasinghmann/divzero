import sys


def has_duplicate(nums):
    #@ start
    seen = set()
    for x in nums:
        #@ check
        if x in seen:
            return True
        #@ add
        seen.add(x)
    #@ done
    return False


#@ io
_, *nums = map(int, sys.stdin.read().split())
print("true" if has_duplicate(nums) else "false")
