import sys


def fewest_removals(intervals):
    #@ sort
    intervals.sort(key=lambda interval: interval[1])
    busy, removed = -1, 0
    for start, end in intervals:
        #@ keep
        if start >= busy:
            busy = end
        #@ remove
        else:
            removed += 1
    #@ done
    return removed


#@ io
_, *numbers = map(int, sys.stdin.read().split())
intervals = [*zip(numbers[::2], numbers[1::2])]
print(fewest_removals(intervals))
