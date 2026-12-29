import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def kth_smallest(node, k):
    #@ start
    stack = []
    #@ dive
    while True:
        while node:
            stack.append(node)
            node = node.left
        #@ visit
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val
        #@ turn
        node = node.right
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
_, *tokens, k = sys.stdin.read().split()
print(kth_smallest(read_tree(tokens), int(k)))
