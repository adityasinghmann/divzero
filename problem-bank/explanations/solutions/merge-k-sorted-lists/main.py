import heapq
import sys


def merge(lists):
    #@ start
    heap = [(values[0], i, 0) for i, values in enumerate(lists) if values]
    heapq.heapify(heap)
    out = []
    while heap:
        #@ take
        value, i, place = heapq.heappop(heap)
        out.append(value)
        #@ next
        if place + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][place + 1], i, place + 1))
    #@ done
    return out


#@ io
lines = sys.stdin.read().splitlines()[1:]
print(*merge([[*map(int, line.split())][1:] for line in lines]) or ["EMPTY"])
