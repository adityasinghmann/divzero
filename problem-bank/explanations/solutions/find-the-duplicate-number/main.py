import sys


def duplicate(nums):
    #@ start
    slow = fast = 0
    while True:
        #@ run
        slow = nums[slow]
        fast = nums[nums[fast]]
        #@ meet
        if slow == fast:
            break
    #@ again
    finder = 0
    while finder != slow:
        #@ walk
        finder = nums[finder]
        slow = nums[slow]
    #@ found
    return finder


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(duplicate(nums))
