import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def merge(a, b):
    #@ start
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
    #@ done
    return dummy.next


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
_, first, _, second = sys.stdin.read().splitlines()
print_list(merge(read_list(first.split()), read_list(second.split())))
