import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def invert(node):
    #@ empty
    if node is None:
        return
    #@ swap
    node.left, node.right = node.right, node.left
    #@ below
    invert(node.left)
    invert(node.right)
#@ -


#@ io
def read_tree(tokens):
    nodes = [None if t == "null" else Node(int(t)) for t in tokens]
    parents = [node for node in nodes if node]
    for i, node in enumerate(nodes[1:]):
        if i % 2 == 0:
            parents[i // 2].left = node
        else:
            parents[i // 2].right = node
    return nodes[0]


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
_, *tokens = sys.stdin.read().split()
root = read_tree(tokens)
invert(root)
print_tree(root)
