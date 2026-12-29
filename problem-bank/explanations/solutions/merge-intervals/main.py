import sys


def merge(intervals):
    #@ sort
    intervals.sort()
    out = []
    for start, end in intervals:
        #@ join
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        #@ new
        else:
            out.append([start, end])
    #@ done
    return out


#@ io
_, *numbers = map(int, sys.stdin.read().split())
intervals = [*zip(numbers[::2], numbers[1::2])]
for pair in merge(intervals):
    print(*pair)
