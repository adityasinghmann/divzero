import sys
from math import inf


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def valid(node, low, high):
    #@ empty
    if node is None:
        return True
    #@ range
    if not low < node.val < high:
        return False
    #@ below
    return valid(node.left, low, node.val) and valid(node.right, node.val, high)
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
sys.setrecursionlimit(20000)  # a tree can be 10,000 levels deep
_, *tokens = sys.stdin.read().split()
print("true" if valid(read_tree(tokens), -inf, inf) else "false")
