import sys


def build(node, low, high):
    #@ leaf
    if low == high:
        best[node] = nums[low]
        return
    #@ build
    mid = (low + high) // 2
    build(2 * node, low, mid)
    build(2 * node + 1, mid + 1, high)
    best[node] = max(best[2 * node], best[2 * node + 1])


def add(node, low, high, l, r, v):
    #@ cover
    if l <= low and high <= r:
        best[node] += v
        extra[node] += v
        return
    #@ parts
    mid = (low + high) // 2
    if l <= mid:
        add(2 * node, low, mid, l, r, v)
    if r > mid:
        add(2 * node + 1, mid + 1, high, l, r, v)
    #@ again
    a, b = best[2 * node], best[2 * node + 1]
    best[node] = (a if a > b else b) + extra[node]


def largest(node, low, high, l, r):
    #@ whole
    if l <= low and high <= r:
        return best[node]
    #@ ask
    mid = (low + high) // 2
    if r <= mid:
        out = largest(2 * node, low, mid, l, r)
    elif l > mid:
        out = largest(2 * node + 1, mid + 1, high, l, r)
    else:
        out = max(largest(2 * node, low, mid, l, r),
                  largest(2 * node + 1, mid + 1, high, l, r))
    #@ plus
    return out + extra[node]


#@ io
lines = sys.stdin.read().splitlines()
nums = [*map(int, lines[1].split())]
n = len(nums)
best, extra = [0] * (4 * n), [0] * (4 * n)
build(1, 0, n - 1)
for line in lines[3:]:
    op, *rest = line.split()
    if op == "add":
        add(1, 0, n - 1, *map(int, rest))
    else:
        print(largest(1, 0, n - 1, *map(int, rest)))
