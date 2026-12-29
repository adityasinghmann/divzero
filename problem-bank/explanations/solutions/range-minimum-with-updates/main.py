import sys


INF = float("inf")


def run(nums, ops):
    #@ start
    size = 1
    while size < len(nums):
        size *= 2
    tree = [INF] * size + nums + [INF] * (size - len(nums))
    out = []
    #@ build
    for i in range(size - 1, 0, -1):
        tree[i] = min(tree[2 * i], tree[2 * i + 1])
    for op, x, y in ops:
        if op == "set":
            #@ set
            i = x + size
            tree[i] = y
            while i > 1:
                #@ climb
                i //= 2
                tree[i] = min(tree[2 * i], tree[2 * i + 1])
        else:
            #@ query
            best = INF
            left, right = x + size, y + size + 1
            while left < right:
                #@ left
                if left % 2 == 1:
                    best = min(best, tree[left])
                    left += 1
                #@ right
                if right % 2 == 1:
                    right -= 1
                    best = min(best, tree[right])
                #@ up
                left //= 2
                right //= 2
            #@ answer
            out.append(best)
    #@ done
    return out


#@ io
lines = sys.stdin.read().splitlines()
nums = [*map(int, lines[1].split())]
ops = [(op, int(x), int(y)) for op, x, y in (line.split() for line in lines[3:])]
for answer in run(nums, ops):
    print(answer)
