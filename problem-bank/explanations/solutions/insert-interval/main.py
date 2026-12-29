import sys


def insert(intervals, s, e):
    #@ start
    out = []
    i, n = 0, len(intervals)
    #@ before
    while i < n and intervals[i][1] < s:
        out.append(intervals[i])
        i += 1
    #@ join
    while i < n and intervals[i][0] <= e:
        s = min(s, intervals[i][0])
        e = max(e, intervals[i][1])
        i += 1
    #@ place
    out.append((s, e))
    #@ after
    while i < n:
        out.append(intervals[i])
        i += 1
    #@ done
    return out


#@ io
_, *numbers, s, e = map(int, sys.stdin.read().split())
intervals = [*zip(numbers[::2], numbers[1::2])]
for pair in insert(intervals, s, e):
    print(*pair)
