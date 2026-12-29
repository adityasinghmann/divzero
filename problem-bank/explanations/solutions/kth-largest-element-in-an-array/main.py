import heapq
import sys


def kth_largest(nums, k):
    #@ start
    heap = []
    for x in nums:
        #@ add
        heapq.heappush(heap, x)
        #@ drop
        if len(heap) > k:
            heapq.heappop(heap)
    #@ done
    return heap[0]


#@ io
_, *nums, k = map(int, sys.stdin.read().split())
print(kth_largest(nums, k))
