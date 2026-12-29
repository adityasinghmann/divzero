import sys


def cows_that_fit(stalls, gap):
    #@ place
    placed, last = 1, stalls[0]
    for stall in stalls:
        if stall - last >= gap:
            placed += 1
            last = stall
    return placed


def widest_gap(stalls, c):
    #@ start
    stalls.sort()
    lo, hi = 1, stalls[-1] - stalls[0]
    while lo < hi:
        #@ middle
        mid = (lo + hi + 1) // 2
        placed = cows_that_fit(stalls, mid)
        #@ cut
        if placed >= c:
            lo = mid
        else:
            hi = mid - 1
    #@ done
    return lo


#@ io
_, *stalls, c = map(int, sys.stdin.read().split())
print(widest_gap(stalls, c))
