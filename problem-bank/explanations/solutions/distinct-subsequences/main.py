import sys


def count_spellings(s, t):
    #@ table
    MOD = 1000000007
    n, m = len(s), len(t)
    ways = [[1] + [0] * m for _ in range(n + 1)]
    #@ cells
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            #@ skip
            ways[i][j] = ways[i - 1][j]
            #@ use
            if s[i - 1] == t[j - 1]:
                ways[i][j] = (ways[i][j] + ways[i - 1][j - 1]) % MOD
    #@ done
    return ways[n][m]


#@ io
s, t = sys.stdin.read().split()
print(count_spellings(s, t))
