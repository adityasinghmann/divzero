import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def reverse_between(head, left, right):
    #@ start
    dummy = Node(0, head)
    before = dummy
    #@ walk
    for _ in range(left - 1):
        before = before.next
    tail = before.next
    for _ in range(right - left):
        #@ move
        moved = tail.next
        tail.next = moved.next
        moved.next = before.next
        before.next = moved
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
_, *values, left, right = sys.stdin.read().split()
print_list(reverse_between(read_list(values), int(left), int(right)))
