import sys


def largest_xor(nums):
    #@ start
    bits = max(nums).bit_length()
    # The children of a node are at 2 * node and 2 * node + 1.
    child = [0, 0]
    for x in nums:
        node = 0
        for k in range(bits - 1, -1, -1):
            #@ insert
            bit = x >> k & 1
            if not child[2 * node + bit]:
                child[2 * node + bit] = len(child) // 2
                child += [0, 0]
            node = child[2 * node + bit]
    #@ -
    best = 0
    for x in nums:
        #@ begin
        node = result = 0
        for k in range(bits - 1, -1, -1):
            #@ wish
            bit = x >> k & 1
            if child[2 * node + 1 - bit]:
                node = child[2 * node + 1 - bit]
                result += 1 << k
            #@ settle
            else:
                node = child[2 * node + bit]
        #@ record
        best = max(best, result)
    #@ done
    return best


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(largest_xor(nums))
