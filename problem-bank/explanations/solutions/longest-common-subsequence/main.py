import sys


def common_length(a, b):
    #@ table
    n, m = len(a), len(b)
    length = [[0] * (m + 1) for _ in range(n + 1)]
    #@ cells
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            #@ same
            if a[i - 1] == b[j - 1]:
                length[i][j] = length[i - 1][j - 1] + 1
            #@ differ
            else:
                length[i][j] = max(length[i - 1][j], length[i][j - 1])
    #@ done
    return length[n][m]


#@ io
a, b = sys.stdin.read().split()
print(common_length(a, b))
