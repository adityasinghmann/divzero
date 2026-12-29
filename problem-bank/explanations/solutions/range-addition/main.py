import sys


def final_array(n, updates):
    #@ start
    change = [0] * (n + 1)
    #@ mark
    for left, right, value in updates:
        change[left] += value
        change[right + 1] -= value
    #@ add
    out = []
    height = 0
    for i in range(n):
        height += change[i]
        out.append(height)
    #@ done
    return out


#@ io
n, m, *numbers = map(int, sys.stdin.read().split())
print(*final_array(n, [numbers[i * 3:i * 3 + 3] for i in range(m)]))
