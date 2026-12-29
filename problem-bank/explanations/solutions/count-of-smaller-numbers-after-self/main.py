import sys


def smaller_after(nums):
    #@ ranks
    order = {x: k for k, x in enumerate(sorted(set(nums)))}
    #@ start
    n, size = len(nums), len(order)
    tree, out = [0] * (size + 1), [0] * n
    for i in range(n - 1, -1, -1):
        rank = order[nums[i]]
        #@ count
        k = rank
        while k > 0:
            out[i] += tree[k]
            k -= k & -k
        #@ add
        k = rank + 1
        while k <= size:
            tree[k] += 1
            k += k & -k
    #@ done
    return out


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(*smaller_after(nums))
