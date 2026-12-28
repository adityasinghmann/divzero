import sys


def rob(money, left, right):
    #@ start
    n = len(money)
    take, leave = [0] * (n + 1), [0] * (n + 1)
    #@ loop
    for i in range(n - 1, -1, -1):
        l, r = left[i], right[i]
        #@ take
        take[i] = money[i] + leave[l] + leave[r]
        #@ leave
        leave[i] = max(take[l], leave[l]) + max(take[r], leave[r])
    #@ done
    return max(take[0], leave[0])


#@ io
_, *tokens = sys.stdin.read().split()
money = [int(t) for t in tokens if t != "null"]
# Houses are numbered in level order. The number n stands for a missing child.
n = len(money)
left, right = [n] * n, [n] * n
child = 0
for t, token in enumerate(tokens):
    if token == "null":
        continue
    if t > 0:
        (left if t % 2 == 1 else right)[(t - 1) // 2] = child
    child += 1
print(rob(money, left, right))
