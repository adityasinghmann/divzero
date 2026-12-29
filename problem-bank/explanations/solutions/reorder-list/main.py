import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def reorder(head):
    #@ start
    slow = fast = head
    while fast.next and fast.next.next:
        #@ middle
        slow = slow.next
        fast = fast.next.next
    #@ cut
    prev, cur = None, slow.next
    slow.next = None
    while cur:
        #@ turn
        after = cur.next
        cur.next = prev
        prev = cur
        cur = after
    #@ zip
    a, b = head, prev
    while b:
        #@ weave
        next_a, next_b = a.next, b.next
        a.next = b
        b.next = next_a
        a, b = next_a, next_b
    #@ done
    return head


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
print_list(reorder(read_list(values)))
