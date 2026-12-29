import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def find(node, p, q):
    #@ stop
    if node is None or node.val in (p, q):
        return node
    #@ below
    left = find(node.left, p, q)
    right = find(node.right, p, q)
    #@ both
    if left and right:
        return node
    #@ up
    return left or right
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
_, *tokens, p, q = sys.stdin.read().split()
print(find(read_tree(tokens), int(p), int(q)).val)
