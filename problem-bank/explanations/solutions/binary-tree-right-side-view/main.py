import sys
from collections import deque


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def right_side(root):
    #@ start
    seen = []
    waiting = deque([root])
    #@ level
    while waiting:
        for _ in range(len(waiting)):
            #@ take
            node = waiting.popleft()
            if node.left:
                waiting.append(node.left)
            if node.right:
                waiting.append(node.right)
        #@ write
        seen.append(node.val)
    #@ done
    return seen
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
print(*right_side(read_tree(tokens)))
