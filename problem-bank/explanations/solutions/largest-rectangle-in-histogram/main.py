import sys


def largest_rectangle(heights):
    #@ start
    heights.append(0)
    stack, best = [], 0
    for i, bar in enumerate(heights):
        while stack and heights[stack[-1]] >= bar:
            #@ close
            height = heights[stack.pop()]
            left = stack[-1] + 1 if stack else 0
            best = max(best, height * (i - left))
        #@ push
        stack.append(i)
    #@ done
    return best


#@ io
_, *heights = map(int, sys.stdin.read().split())
print(largest_rectangle(heights))
