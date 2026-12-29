import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def reverse_groups(head, k):
    #@ start
    dummy = Node(0, head)
    before = dummy
    while True:
        #@ count
        last = before
        for _ in range(k):
            last = last.next
            if not last:
                return dummy.next
        #@ first
        tail = before.next
        while before.next is not last:
            #@ move
            moved = tail.next
            tail.next = moved.next
            moved.next = before.next
            before.next = moved
        #@ next
        before = tail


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
_, *values, k = sys.stdin.read().split()
print_list(reverse_groups(read_list(values), int(k)))
