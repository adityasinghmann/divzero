import sys
from bisect import bisect_left


def longest_increasing(nums):
    #@ start
    tails = []
    #@ loop
    for x in nums:
        #@ find
        spot = bisect_left(tails, x)
        #@ extend
        if spot == len(tails):
            tails.append(x)
        #@ improve
        else:
            tails[spot] = x
    #@ done
    return len(tails)


#@ io
data = list(map(int, sys.stdin.read().split()))
print(longest_increasing(data[1:]))
