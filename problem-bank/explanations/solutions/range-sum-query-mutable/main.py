import sys


def add(tree, i, change):
    #@ add
    i += 1
    while i < len(tree):
        tree[i] += change
        i += i & -i


def prefix(tree, count):
    #@ prefix
    total, i = 0, count
    while i > 0:
        total += tree[i]
        i -= i & -i
    return total


def run(nums, ops):
    #@ start
    tree = [0] * (len(nums) + 1)  # places are counted from 1
    out = []
    #@ build
    for i, x in enumerate(nums):
        add(tree, i, x)
    for op, x, y in ops:
        #@ set
        if op == "set":
            add(tree, x, y - nums[x])
            nums[x] = y
        #@ sum
        else:
            out.append(prefix(tree, y + 1) - prefix(tree, x))
    #@ done
    return out


#@ io
lines = sys.stdin.read().splitlines()
nums = [*map(int, lines[1].split())]
ops = [(op, int(x), int(y)) for op, x, y in (line.split() for line in lines[3:])]
for answer in run(nums, ops):
    print(answer)
