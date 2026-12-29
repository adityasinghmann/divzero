import sys
from collections import deque


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def levels(root):
    #@ start
    lines = []
    waiting = deque([root])
    #@ level
    while waiting:
        line = []
        for _ in range(len(waiting)):
            #@ take
            node = waiting.popleft()
            line.append(node.val)
            if node.left:
                waiting.append(node.left)
            if node.right:
                waiting.append(node.right)
        #@ write
        if len(lines) % 2 == 1:
            line.reverse()
        lines.append(line)
    #@ done
    return lines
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
for line in levels(read_tree(tokens)):
    print(*line)
