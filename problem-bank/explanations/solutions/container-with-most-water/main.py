import sys


def max_area(height):
    #@ init
    left, right = 0, len(height) - 1
    best = 0
    #@ loop
    while left < right:
        #@ area
        area = (right - left) * min(height[left], height[right])
        best = max(best, area)
        #@ move-left
        if height[left] < height[right]:
            left += 1
        #@ move-right
        else:
            right -= 1
    #@ done
    return best


#@ io
data = list(map(int, sys.stdin.read().split()))
print(max_area(data[1:]))
