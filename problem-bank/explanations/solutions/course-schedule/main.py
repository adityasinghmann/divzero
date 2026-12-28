import sys
from collections import deque


def can_finish(n, rules):
    #@ graph
    opens = [[] for _ in range(n)]
    missing = [0] * n
    for course, before in rules:
        opens[before].append(course)
        missing[course] += 1
    #@ ready
    ready = deque(course for course in range(n) if missing[course] == 0)
    done = 0
    #@ take
    while ready:
        course = ready.popleft()
        done += 1
        #@ open
        for later in opens[course]:
            missing[later] -= 1
            if missing[later] == 0:
                ready.append(later)
    #@ done
    return done == n


#@ io
n, _, *numbers = map(int, sys.stdin.read().split())
rules = list(zip(numbers[::2], numbers[1::2]))
print("true" if can_finish(n, rules) else "false")
