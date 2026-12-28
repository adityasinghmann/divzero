import sys


def components(n, edges):
    #@ graph
    ahead = [[] for _ in range(n + 1)]
    back = [[] for _ in range(n + 1)]
    for u, v in edges:
        ahead[u].append(v)
        back[v].append(u)
    seen = [False] * (n + 1)
    finished = []
    #@ take
    for start in range(1, n + 1):
        waiting = [(start, False)]
        while waiting:
            v, leaving = waiting.pop()
            #@ leave
            if leaving:
                finished.append(v)
            #@ enter
            elif not seen[v]:
                seen[v] = True
                waiting.append((v, True))
                waiting += [(w, False) for w in ahead[v] if not seen[w]]
    #@ again
    group = [0] * (n + 1)
    groups = 0
    for start in reversed(finished):
        if group[start]:
            continue
        #@ new
        groups += 1
        group[start] = groups
        waiting = [start]
        #@ flood
        while waiting:
            v = waiting.pop()
            for w in back[v]:
                if not group[w]:
                    group[w] = groups
                    waiting.append(w)
    #@ done
    return groups


#@ io
n, _, *numbers = map(int, sys.stdin.read().split())
edges = list(zip(numbers[::2], numbers[1::2]))
print(components(n, edges))
