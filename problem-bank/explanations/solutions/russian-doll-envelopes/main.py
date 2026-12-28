import sys
from bisect import bisect_left


def nested(envelopes):
    #@ sort
    envelopes.sort(key=lambda e: (e[0], -e[1]))
    #@ start
    tails = []
    #@ loop
    for w, h in envelopes:
        #@ find
        spot = bisect_left(tails, h)
        #@ extend
        if spot == len(tails):
            tails.append(h)
        #@ improve
        else:
            tails[spot] = h
    #@ done
    return len(tails)


#@ io
data = list(map(int, sys.stdin.read().split()))
print(nested(list(zip(data[1::2], data[2::2]))))
