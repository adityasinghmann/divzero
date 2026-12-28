import sys
from collections import deque

STEPS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def both_oceans(h):
    #@ start
    rows, cols = len(h), len(h[0])
    cells = [(r, c) for r in range(rows) for c in range(cols)]
    wet = [set(), set()]
    #@ ocean
    for ocean in range(2):
        coast = (0, 0) if ocean == 0 else (rows - 1, cols - 1)
        waiting = deque(p for p in cells if p[0] == coast[0] or p[1] == coast[1])
        wet[ocean].update(waiting)
        #@ take
        while waiting:
            r, c = waiting.popleft()
            #@ climb
            for dr, dc in STEPS:
                y, x = r + dr, c + dc
                if y < 0 or x < 0 or y == rows or x == cols:
                    continue
                if (y, x) in wet[ocean] or h[y][x] < h[r][c]:
                    continue
                wet[ocean].add((y, x))
                waiting.append((y, x))
    #@ done
    return sorted(wet[0] & wet[1])


#@ io
rows, cols, *cells = map(int, sys.stdin.read().split())
h = [cells[r * cols:(r + 1) * cols] for r in range(rows)]
for r, c in both_oceans(h):
    print(r, c)
