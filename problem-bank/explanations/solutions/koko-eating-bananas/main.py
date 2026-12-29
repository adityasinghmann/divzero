import sys


def hours_at(piles, speed):
    #@ hours
    return sum((pile + speed - 1) // speed for pile in piles)


def slowest(piles, h):
    #@ start
    lo, hi = 1, max(piles)
    while lo < hi:
        #@ middle
        mid = (lo + hi) // 2
        needed = hours_at(piles, mid)
        #@ cut
        if needed <= h:
            hi = mid
        else:
            lo = mid + 1
    #@ done
    return lo


#@ io
_, *piles, h = map(int, sys.stdin.read().split())
print(slowest(piles, h))
