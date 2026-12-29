import sys


def fewest_rooms(meetings):
    #@ sort
    starts = sorted(start for start, _ in meetings)
    ends = sorted(end for _, end in meetings)
    rooms = first = 0
    for start in starts:
        #@ reuse
        if ends[first] <= start:
            first += 1
        #@ open
        else:
            rooms += 1
    #@ done
    return rooms


#@ io
_, *numbers = map(int, sys.stdin.read().split())
meetings = [*zip(numbers[::2], numbers[1::2])]
print(fewest_rooms(meetings))
