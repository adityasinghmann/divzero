import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def cycle_start(head):
    #@ start
    slow = fast = head
    while fast and fast.next:
        #@ run
        slow = slow.next
        fast = fast.next.next
        #@ meet
        if slow is fast:
            finder = head
            while finder is not slow:
                #@ walk
                finder = finder.next
                slow = slow.next
            #@ found
            return finder
    #@ none
    return None


#@ io
_, *values, pos = sys.stdin.read().split()
nodes = [Node(int(x)) for x in values]
for node, after in zip(nodes, nodes[1:]):
    node.next = after
if int(pos) >= 0:
    nodes[-1].next = nodes[int(pos)]
start = cycle_start(nodes[0])
print(start.val if start else "NONE")
