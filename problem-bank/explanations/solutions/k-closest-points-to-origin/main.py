import heapq
import sys


def closest(points, k):
    #@ start
    heap = []
    for x, y in points:
        #@ add
        heapq.heappush(heap, (-(x * x + y * y), -x, -y))
        #@ drop
        if len(heap) > k:
            heapq.heappop(heap)
    #@ empty
    out = []
    while heap:
        _, x, y = heapq.heappop(heap)
        out.append((-x, -y))
    #@ turn
    out.reverse()
    return out


#@ io
_, *numbers, k = map(int, sys.stdin.read().split())
points = [*zip(numbers[::2], numbers[1::2])]
for point in closest(points, k):
    print(*point)
