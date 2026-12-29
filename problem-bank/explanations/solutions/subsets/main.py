import sys


def extend(nums, start, chosen, out):
    #@ loop
    for i in range(start, len(nums)):
        #@ choose
        chosen.append(nums[i])
        out.append(chosen[:])
        #@ deeper
        extend(nums, i + 1, chosen, out)
        #@ undo
        chosen.pop()


def subsets(nums):
    #@ start
    nums.sort()
    out = []
    extend(nums, 0, [], out)
    return out


#@ io
_, *nums = map(int, sys.stdin.read().split())
for line in subsets(nums):
    print(*line)
