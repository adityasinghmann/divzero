import sys
from collections import defaultdict, deque


class Node:
    def __init__(self, val):
        self.val = val
        self.left = self.right = None


def columns(root):
    #@ start
    lines = defaultdict(list)
    waiting = deque([(root, 0)])
    #@ take
    while waiting:
        node, column = waiting.popleft()
        lines[column].append(node.val)
        if node.left:
            waiting.append((node.left, column - 1))
        if node.right:
            waiting.append((node.right, column + 1))
    #@ done
    return [lines[column] for column in sorted(lines)]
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
for line in columns(read_tree(tokens)):
    print(*line)
