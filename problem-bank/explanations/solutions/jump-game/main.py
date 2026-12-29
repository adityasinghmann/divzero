import sys


def can_reach(nums):
    #@ start
    far = 0
    for i, x in enumerate(nums):
        #@ stuck
        if i > far:
            return False
        #@ reach
        far = max(far, i + x)
    #@ done
    return True


#@ io
_, *nums = map(int, sys.stdin.read().split())
print("true" if can_reach(nums) else "false")
