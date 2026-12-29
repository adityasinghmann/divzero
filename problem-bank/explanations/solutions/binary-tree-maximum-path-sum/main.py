import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def max_path_sum(root):
    #@ start
    best = root.val

    def gain(node):
        nonlocal best
        #@ empty
        if node is None:
            return 0
        #@ below
        left = max(0, gain(node.left))
        right = max(0, gain(node.right))
        #@ bend
        best = max(best, node.val + left + right)
        #@ up
        return node.val + max(left, right)

    #@ done
    gain(root)
    return best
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
print(max_path_sum(read_tree(tokens)))
