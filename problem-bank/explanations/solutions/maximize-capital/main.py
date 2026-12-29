import heapq
import sys


def richest(k, w, projects):
    #@ start
    projects.sort()
    profits = []  # holds -profit, so that the largest is on top
    start = 0
    for _ in range(k):
        #@ unlock
        while start < len(projects) and projects[start][0] <= w:
            heapq.heappush(profits, -projects[start][1])
            start += 1
        #@ stuck
        if not profits:
            break
        #@ best
        w -= heapq.heappop(profits)
    #@ done
    return w


#@ io
k, w, _, *numbers = map(int, sys.stdin.read().split())
print(richest(k, w, [*zip(numbers[::2], numbers[1::2])]))
