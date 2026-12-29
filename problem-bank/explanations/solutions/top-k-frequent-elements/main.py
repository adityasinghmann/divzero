import sys
from collections import defaultdict


def top_k(nums, k):
    #@ count
    count = defaultdict(int)
    for x in nums:
        count[x] += 1
    #@ rank
    ranking = sorted(count, key=lambda x: (-count[x], x))
    #@ take
    return ranking[:k]


#@ io
_, *nums, k = map(int, sys.stdin.read().split())
print(*top_k(nums, k))
