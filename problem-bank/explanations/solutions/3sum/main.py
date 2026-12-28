import sys


def three_sum(nums):
    #@ sort
    nums.sort()
    triples = []
    n = len(nums)
    #@ fix-first
    for i in range(n - 2):
        #@ stop-early
        if nums[i] > 0:
            break
        #@ skip-first
        if i > 0 and nums[i] == nums[i - 1]:
            continue
        #@ init
        left, right = i + 1, n - 1
        #@ loop
        while left < right:
            #@ sum
            total = nums[i] + nums[left] + nums[right]
            #@ found
            if total == 0:
                triples.append((nums[i], nums[left], nums[right]))
                left += 1
                #@ skip-second
                while left < right and nums[left] == nums[left - 1]:
                    left += 1
            #@ need-more
            elif total < 0:
                left += 1
            #@ need-less
            else:
                right -= 1
    #@ done
    return triples


#@ io
data = list(map(int, sys.stdin.read().split()))
triples = three_sum(data[1:])
for triple in triples:
    print(*triple)
if not triples:
    print("EMPTY")
