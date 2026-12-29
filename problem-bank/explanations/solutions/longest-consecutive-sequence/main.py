import sys


def longest_run(nums):
    #@ start
    numbers = set(nums)
    best = 0
    for x in numbers:
        #@ skip
        if x - 1 in numbers:
            continue
        #@ count
        end = x + 1
        while end in numbers:
            end += 1
        #@ best
        best = max(best, end - x)
    #@ done
    return best


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(longest_run(nums))
