import sys


def sort_colors(nums):
    #@ init
    low, mid, high = 0, 0, len(nums) - 1
    #@ loop
    while mid <= high:
        #@ zero
        if nums[mid] == 0:
            nums[low], nums[mid] = nums[mid], nums[low]
            low += 1
            mid += 1
        #@ one
        elif nums[mid] == 1:
            mid += 1
        #@ two
        else:
            nums[mid], nums[high] = nums[high], nums[mid]
            high -= 1


#@ io
data = list(map(int, sys.stdin.read().split()))
nums = data[1:]
sort_colors(nums)
#@ output
print(*nums)
