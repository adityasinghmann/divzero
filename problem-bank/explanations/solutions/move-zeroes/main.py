import sys


def move_zeroes(nums):
    #@ init
    write = 0
    #@ scan
    for read in range(len(nums)):
        #@ keep
        if nums[read] != 0:
            nums[write], nums[read] = nums[read], nums[write]
            write += 1


#@ io
data = list(map(int, sys.stdin.read().split()))
nums = data[1:]
move_zeroes(nums)
#@ output
print(*nums)
