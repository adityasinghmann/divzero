import sys


def critical(n, cables):
    #@ graph
    linked = [[] for _ in range(n + 1)]
    for a, b in cables:
        linked[a].append(b)
        linked[b].append(a)
    number = [0] * (n + 1)
    source = [0] * (n + 1)
    order = []
    waiting = [(1, 0)]
    #@ take
    while waiting:
        v, came = waiting.pop()
        if number[v]:
            continue
        #@ enter
        order.append(v)
        number[v] = len(order)
        source[v] = came
        for w in linked[v]:
            if not number[w]:
                waiting.append((w, v))
    #@ back
    low = number[:]
    found = []
    for v in reversed(order[1:]):
        for w in linked[v]:
            if w != source[v]:
                low[v] = min(low[v], low[w])
        #@ decide
        if low[v] == number[v]:
            found.append(sorted((source[v], v)))
    #@ done
    return sorted(found)


#@ io
n, _, *numbers = map(int, sys.stdin.read().split())
cables = list(zip(numbers[::2], numbers[1::2]))
lines = [f"{u} {v}" for u, v in critical(n, cables)]
print("\n".join(lines) or "EMPTY")
