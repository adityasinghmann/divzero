import sys


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def is_subtree(root, sub):
    numbers = {}

    def number(node):
        #@ empty
        if node is None:
            return 0
        #@ below
        left = number(node.left)
        right = number(node.right)
        #@ give
        kind = (node.val, left, right)
        return numbers.setdefault(kind, len(numbers) + 1)

    #@ root
    number(root)
    #@ sub
    known = len(numbers)
    number(sub)
    return len(numbers) == known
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
_, first, _, second = sys.stdin.read().splitlines()
answer = is_subtree(read_tree(first.split()), read_tree(second.split()))
print("true" if answer else "false")
