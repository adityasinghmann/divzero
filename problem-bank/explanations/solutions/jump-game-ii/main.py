import sys


def fewest_jumps(nums):
    #@ start
    jumps = end = far = 0
    for i in range(len(nums) - 1):
        #@ reach
        far = max(far, i + nums[i])
        #@ jump
        if i == end:
            jumps += 1
            end = far
    #@ done
    return jumps


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(fewest_jumps(nums))
