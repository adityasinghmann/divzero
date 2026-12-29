import sys


def extend(nums, start, rest, chosen, out):
    #@ found
    if rest == 0:
        out.append(chosen[:])
        return
    #@ loop
    for i in range(start, len(nums)):
        if nums[i] > rest:
            break
        #@ choose
        chosen.append(nums[i])
        #@ deeper
        extend(nums, i, rest - nums[i], chosen, out)
        #@ undo
        chosen.pop()


def combinations(nums, target):
    #@ start
    nums.sort()
    out = []
    extend(nums, 0, target, [], out)
    return out


#@ io
_, *nums, target = map(int, sys.stdin.read().split())
for line in combinations(nums, target) or [["EMPTY"]]:
    print(*line)
