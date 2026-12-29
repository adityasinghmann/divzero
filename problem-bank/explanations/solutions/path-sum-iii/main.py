import sys
from collections import defaultdict


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def paths(root, target):
    #@ start
    seen = defaultdict(int)
    seen[0] = 1

    def count(node, above):
        #@ empty
        if node is None:
            return 0
        #@ look
        now = above + node.val
        total = seen[now - target]
        #@ enter
        seen[now] += 1
        #@ below
        total += count(node.left, now)
        total += count(node.right, now)
        #@ leave
        seen[now] -= 1
        return total

    #@ done
    return count(root, 0)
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
_, *tokens, target = sys.stdin.read().split()
print(paths(read_tree(tokens), int(target)))
