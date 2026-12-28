import sys


def trap(height):
    #@ init
    left, right = 0, len(height) - 1
    left_max = right_max = 0
    water = 0
    #@ loop
    while left < right:
        #@ left-side
        if height[left] < height[right]:
            left_max = max(left_max, height[left])
            water += left_max - height[left]
            left += 1
        #@ right-side
        else:
            right_max = max(right_max, height[right])
            water += right_max - height[right]
            right -= 1
    #@ done
    return water


#@ io
data = list(map(int, sys.stdin.read().split()))
print(trap(data[1:]))
