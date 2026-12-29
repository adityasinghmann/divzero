import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def build(nums, low, high):
    #@ empty
    if low > high:
        return None
    #@ middle
    middle = (low + high) // 2
    node = Node(nums[middle])
    #@ below
    node.left = build(nums, low, middle - 1)
    node.right = build(nums, middle + 1, high)
    #@ up
    return node
#@ -


#@ io
def print_tree(root):
    row, tokens = [root], []
    for node in row:
        tokens.append(str(node.val) if node else "null")
        if node:
            row += [node.left, node.right]
    while tokens and tokens[-1] == "null":
        tokens.pop()
    print(*tokens or ["EMPTY"])


#@ io
_, *nums = map(int, sys.stdin.read().split())
print_tree(build(nums, 0, len(nums) - 1))
