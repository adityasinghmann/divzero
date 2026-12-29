import heapq
import sys


def medians(nums):
    #@ start
    low, high, out = [], [], []  # low holds -x, so that its largest number is on top
    for x in nums:
        #@ sort
        heapq.heappush(low, -x)
        heapq.heappush(high, -heapq.heappop(low))
        #@ balance
        if len(high) > len(low):
            heapq.heappush(low, -heapq.heappop(high))
        #@ median
        odd = len(low) > len(high)
        out.append(-low[0] if odd else (high[0] - low[0]) / 2)
    #@ done
    return out


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(*(f"{x:.1f}" for x in medians(nums)), sep="\n")
