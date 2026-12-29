import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def erase(node, key):
    #@ missing
    if node is None:
        return None
    #@ search
    if key < node.val:
        node.left = erase(node.left, key)
    elif key > node.val:
        node.right = erase(node.right, key)
    #@ simple
    elif node.left is None or node.right is None:
        return node.left or node.right
    #@ successor
    else:
        following = node.right
        while following.left:
            following = following.left
        node.val = following.val
        #@ again
        node.right = erase(node.right, following.val)
    #@ up
    return node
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
_, *tokens, key = sys.stdin.read().split()
print_tree(erase(read_tree(tokens), int(key)))
