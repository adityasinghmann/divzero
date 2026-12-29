import sys

INF = float("inf")


def median(a, b):
    #@ start
    if len(a) > len(b):
        a, b = b, a
    n, m = len(a), len(b)
    half = (n + m + 1) // 2
    lo, hi = 0, n
    while True:
        #@ cut
        i = (lo + hi) // 2
        j = half - i
        #@ borders
        a_left, a_right = a[i - 1] if i > 0 else -INF, a[i] if i < n else INF
        b_left, b_right = b[j - 1] if j > 0 else -INF, b[j] if j < m else INF
        #@ move
        if a_left > b_right:
            hi = i - 1
        elif b_left > a_right:
            lo = i + 1
        else:
            #@ done
            low = max(a_left, b_left)
            if (n + m) % 2 == 1:
                return low
            return (low + min(a_right, b_right)) / 2


#@ io
_, first, _, second = sys.stdin.read().splitlines()
result = median([*map(int, first.split())], [*map(int, second.split())])
print(f"{result:.1f}")
