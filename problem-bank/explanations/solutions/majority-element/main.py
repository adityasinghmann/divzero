import sys


def majority(nums):
    #@ start
    leader, votes = None, 0
    for x in nums:
        #@ empty
        if votes == 0:
            leader = x
        #@ vote
        votes += 1 if x == leader else -1
    #@ done
    return leader


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(majority(nums))
