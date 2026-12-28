import sys


def count_numbers(n, s):
    #@ table
    m = len(n)
    free = [[0] * (s + 1) for _ in range(m)]
    free[0][0] = 1
    #@ fill
    for k in range(1, m):
        for t in range(s + 1):
            free[k][t] = sum(free[k - 1][t - x] for x in range(min(9, t) + 1))
    #@ digit
    total = 0
    left = s
    for i in range(m):
        d, rest = int(n[i]), m - 1 - i
        #@ smaller
        for x in range(min(d, left + 1)):
            total += free[rest][left - x]
        #@ follow
        left -= d
        if left < 0:
            return total
    #@ done
    return total + 1 if left == 0 else total


#@ io
n, s = sys.stdin.read().split()
print(count_numbers(n, int(s)))
