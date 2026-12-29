import sys


def next_greater(nums):
    #@ start
    n = len(nums)
    answer = [-1] * n
    stack = []
    for step in range(2 * n):
        i = step % n
        while stack and nums[stack[-1]] < nums[i]:
            #@ larger
            answer[stack.pop()] = nums[i]
        #@ push
        if step < n:
            stack.append(i)
    #@ done
    return answer


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(*next_greater(nums))
