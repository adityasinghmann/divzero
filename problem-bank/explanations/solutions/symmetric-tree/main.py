import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def mirror(a, b):
    #@ missing
    if a is None or b is None:
        return a is b
    #@ values
    if a.val != b.val:
        return False
    #@ below
    return mirror(a.left, b.right) and mirror(a.right, b.left)
#@ -


def symmetric(root):
    #@ done
    return mirror(root.left, root.right)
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
print("true" if symmetric(read_tree(tokens)) else "false")
