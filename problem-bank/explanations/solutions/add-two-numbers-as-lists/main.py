import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def add(a, b):
    #@ start
    dummy = tail = Node(0)
    carry = 0
    while a or b or carry:
        #@ add
        total = (a.val if a else 0) + (b.val if b else 0) + carry
        #@ write
        tail.next = Node(total % 10)
        tail = tail.next
        carry = total // 10
        #@ step
        a = a.next if a else None
        b = b.next if b else None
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
print_list(add(read_list(first.split()), read_list(second.split())))
