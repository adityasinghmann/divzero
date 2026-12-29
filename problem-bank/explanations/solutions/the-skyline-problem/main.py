import heapq
import sys


def skyline(buildings):
    #@ sort
    buildings.sort()
    edges = sorted(x for left, right, _ in buildings for x in (left, right))
    open_ = []  # (-height, right edge), so that the tallest is on top
    out = []
    start = before = 0
    for x in edges:
        #@ begin
        while start < len(buildings) and buildings[start][0] <= x:
            _, right, height = buildings[start]
            heapq.heappush(open_, (-height, right))
            start += 1
        #@ over
        while open_ and open_[0][1] <= x:
            heapq.heappop(open_)
        #@ report
        height = -open_[0][0] if open_ else 0
        if height != before:
            out.append((x, height))
            before = height
    #@ done
    return out


#@ io
_, *numbers = map(int, sys.stdin.read().split())
buildings = [*zip(numbers[::3], numbers[1::3], numbers[2::3])]
for pair in skyline(buildings):
    print(*pair)
