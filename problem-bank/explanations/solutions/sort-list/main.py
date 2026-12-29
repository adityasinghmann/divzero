import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def merge(a, b):
    #@ empty
    dummy = tail = Node(0)
    while a and b:
        #@ take
        if a.val <= b.val:
            tail.next = a
            a = a.next
        else:
            tail.next = b
            b = b.next
        tail = tail.next
    #@ rest
    tail.next = a or b
    return dummy.next


def sort_list(head):
    #@ small
    if not head.next:
        return head
    #@ split
    slow, fast = head, head.next
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    #@ cut
    second = slow.next
    slow.next = None
    #@ halves
    a = sort_list(head)
    b = sort_list(second)
    #@ join
    return merge(a, b)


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
print_list(sort_list(read_list(values)))
