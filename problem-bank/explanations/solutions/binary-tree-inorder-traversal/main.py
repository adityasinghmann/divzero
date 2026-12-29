import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def inorder(node):
    #@ start
    order = []
    stack = []
    #@ dive
    while node or stack:
        while node:
            stack.append(node)
            node = node.left
        #@ visit
        node = stack.pop()
        order.append(node.val)
        #@ turn
        node = node.right
    #@ done
    return order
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
_, *tokens = sys.stdin.read().split()
print(*inorder(read_tree(tokens)))
