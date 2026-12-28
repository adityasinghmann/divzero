import sys
from collections import deque


def two_groups(n, edges):
    #@ graph
    linked = [[] for _ in range(n + 1)]
    for u, v in edges:
        linked[u].append(v)
        linked[v].append(u)
    group = [0] * (n + 1)
    waiting = deque()
    #@ begin
    for start in range(1, n + 1):
        if group[start] != 0:
            continue
        group[start] = 1
        waiting.append(start)
        #@ take
        while waiting:
            u = waiting.popleft()
            #@ look
            for v in linked[u]:
                if group[v] == group[u]:
                    return False
                if group[v] == 0:
                    group[v] = 3 - group[u]
                    waiting.append(v)
    #@ done
    return True


#@ io
n, _, *numbers = map(int, sys.stdin.read().split())
edges = list(zip(numbers[::2], numbers[1::2]))
print("true" if two_groups(n, edges) else "false")
