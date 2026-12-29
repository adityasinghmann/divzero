import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def meeting(node, p, q):
    #@ left
    while True:
        if p < node.val and q < node.val:
            node = node.left
        #@ right
        elif p > node.val and q > node.val:
            node = node.right
        #@ split
        else:
            return node.val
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
_, *tokens, p, q = sys.stdin.read().split()
print(meeting(read_tree(tokens), int(p), int(q)))
