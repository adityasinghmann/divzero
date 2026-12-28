import sys
from heapq import heappop, heappush


def find_order(n, rules):
    #@ graph
    opens = [[] for _ in range(n)]
    missing = [0] * n
    for course, before in rules:
        opens[before].append(course)
        missing[course] += 1
    #@ ready
    ready = [course for course in range(n) if missing[course] == 0]
    order = []
    #@ take
    while ready:
        course = heappop(ready)
        order.append(course)
        #@ open
        for later in opens[course]:
            missing[later] -= 1
            if missing[later] == 0:
                heappush(ready, later)
    #@ done
    return order if len(order) == n else []


#@ io
n, _, *numbers = map(int, sys.stdin.read().split())
rules = list(zip(numbers[::2], numbers[1::2]))
print(*(find_order(n, rules) or ["EMPTY"]))
