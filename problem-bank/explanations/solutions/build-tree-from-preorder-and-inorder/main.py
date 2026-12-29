import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def rebuild(preorder, inorder):
    #@ start
    place = {value: i for i, value in enumerate(inorder)}
    roots = iter(preorder)

    def build(low, high):
        #@ empty
        if low > high:
            return None
        #@ root
        node = Node(next(roots))
        #@ split
        middle = place[node.val]
        node.left = build(low, middle - 1)
        node.right = build(middle + 1, high)
        #@ up
        return node

    #@ done
    return build(0, len(inorder) - 1)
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
sys.setrecursionlimit(20000)  # a tree can be 10,000 levels deep
_, first, _, second = sys.stdin.read().splitlines()
print_tree(rebuild([*map(int, first.split())], [*map(int, second.split())]))
