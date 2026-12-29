import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def reverse(head):
    #@ start
    prev, cur = None, head
    while cur:
        #@ save
        after = cur.next
        #@ turn
        cur.next = prev
        #@ step
        prev = cur
        cur = after
    #@ done
    return prev


#@ io
def read_list(values):
    head = None
    for x in reversed(values):
        head = Node(int(x), head)
    return head


#@ io
def print_list(node):
    values = []
    while node:
        values.append(node.val)
        node = node.next
    print(*values)


#@ io
_, *values = sys.stdin.read().split()
print_list(reverse(read_list(values)))
