import sys


def sort_and_count(nums, low, high):
    #@ small
    if high - low < 2:
        return 0
    #@ halves
    mid = (low + high) // 2
    count = sort_and_count(nums, low, mid) + sort_and_count(nums, mid, high)
    #@ merge
    merged = []
    i, j = low, mid
    while i < mid or j < high:
        #@ left
        if j == high or i < mid and nums[i] <= nums[j]:
            merged.append(nums[i])
            i += 1
        #@ right
        else:
            merged.append(nums[j])
            j += 1
            count += mid - i
    #@ back
    nums[low:high] = merged
    return count


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(sort_and_count(nums, 0, len(nums)))
