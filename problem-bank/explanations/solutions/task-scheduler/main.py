import heapq
from collections import Counter


def shortest_time(tasks, n):
    #@ start
    # -times instead of times, so that the most frequent letter is on top
    heap = [-times for times in Counter(tasks).values()]
    heapq.heapify(heap)
    time = 0
    while heap:
        #@ round
        again, ran = [], 0
        while ran <= n and heap:
            left = -heapq.heappop(heap) - 1
            if left > 0:
                again.append(left)
            ran += 1
        #@ back
        for left in again:
            heapq.heappush(heap, -left)
        #@ time
        time += n + 1 if heap else ran
    #@ done
    return time


#@ io
print(shortest_time(input(), int(input())))
