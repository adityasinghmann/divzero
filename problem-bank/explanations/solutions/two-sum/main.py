import sys


def two_sum(nums, target):
    #@ start
    place = {}
    for j, x in enumerate(nums):
        #@ check
        if target - x in place:
            return place[target - x], j
        #@ add
        place[x] = j
    #@ never
    return -1, -1


#@ io
_, *nums, target = map(int, sys.stdin.read().split())
print(*two_sum(nums, target))
