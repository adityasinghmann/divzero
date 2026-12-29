import sys
from collections import deque


def maxima(nums, k):
    #@ start
    line = deque()
    out = []
    for i, x in enumerate(nums):
        #@ expire
        if line and line[0] == i - k:
            line.popleft()
        while line and nums[line[-1]] <= x:
            #@ weaker
            line.pop()
        #@ join
        line.append(i)
        #@ report
        if i >= k - 1:
            out.append(nums[line[0]])
    #@ done
    return out


#@ io
_, *nums, k = map(int, sys.stdin.read().split())
print(*maxima(nums, k))
