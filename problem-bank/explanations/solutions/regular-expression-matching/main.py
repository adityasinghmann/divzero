import sys


def matches(s, pattern):
    #@ table
    n, m = len(s), len(pattern)
    ok = [[False] * (m + 1) for _ in range(n + 1)]
    ok[0][0] = True
    #@ cells
    for i in range(n + 1):
        for j in range(1, m + 1):
            p = pattern[j - 1]
            #@ star
            if p == "*":
                x = pattern[j - 2]
                more = i > 0 and x in (".", s[i - 1]) and ok[i - 1][j]
                ok[i][j] = ok[i][j - 2] or more
            #@ single
            else:
                ok[i][j] = i > 0 and p in (".", s[i - 1]) and ok[i - 1][j - 1]
    #@ done
    return ok[n][m]


#@ io
s, pattern = sys.stdin.read().split()
print("true" if matches(s, pattern) else "false")
