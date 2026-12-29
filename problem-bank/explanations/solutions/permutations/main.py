import sys


def extend(nums, used, chosen, out):
    #@ full
    if len(chosen) == len(nums):
        out.append(chosen[:])
        return
    #@ loop
    for i in range(len(nums)):
        if used[i]:
            continue
        #@ choose
        used[i] = True
        chosen.append(nums[i])
        #@ deeper
        extend(nums, used, chosen, out)
        #@ undo
        chosen.pop()
        used[i] = False


def permutations(nums):
    #@ start
    nums.sort()
    out = []
    extend(nums, [False] * len(nums), [], out)
    return out


#@ io
_, *nums = map(int, sys.stdin.read().split())
for line in permutations(nums):
    print(*line)
