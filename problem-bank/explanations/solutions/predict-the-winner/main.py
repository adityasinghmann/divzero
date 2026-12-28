import sys


def first_can_win(nums):
    #@ single
    n = len(nums)
    lead = [[nums[l] if l == r else 0 for r in range(n)] for l in range(n)]
    #@ cells
    for l in range(n - 1, -1, -1):
        for r in range(l + 1, n):
            #@ choose
            take_left = nums[l] - lead[l + 1][r]
            take_right = nums[r] - lead[l][r - 1]
            lead[l][r] = max(take_left, take_right)
    #@ done
    return lead[0][n - 1] >= 0


#@ io
data = list(map(int, sys.stdin.read().split()))
print("true" if first_can_win(data[1:]) else "false")
