import sys


def smallest(nums, queries):
    #@ start
    table, out = [nums], []
    half = 1
    #@ double
    while 2 * half <= len(nums):
        row = table[-1]
        table.append([*map(min, row, row[half:])])
        half *= 2
    for l, r in queries:
        #@ level
        k = (r - l + 1).bit_length() - 1
        #@ answer
        out.append(min(table[k][l], table[k][r - (1 << k) + 1]))
    #@ done
    return out


#@ io
n, *numbers = map(int, sys.stdin.read().split())
nums, pairs = numbers[:n], numbers[n + 1:]
print(*smallest(nums, [*zip(pairs[::2], pairs[1::2])]), sep="\n")
