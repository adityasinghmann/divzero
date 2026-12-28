import sys
from collections import defaultdict


def itinerary(tickets):
    #@ sort
    flights = defaultdict(list)
    for start, end in sorted(tickets, reverse=True):
        flights[start].append(end)
    path = ["JFK"]
    route = []
    #@ look
    while path:
        here = path[-1]
        #@ fly
        if flights[here]:
            path.append(flights[here].pop())
        #@ stuck
        else:
            route.append(path.pop())
    #@ done
    return route[::-1]


#@ io
_, *words = sys.stdin.read().split()
print(*itinerary(list(zip(words[::2], words[1::2]))))
