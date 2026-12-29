import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def middle(head):
    #@ start
    slow = fast = head
    while fast and fast.next:
        #@ run
        slow = slow.next
        fast = fast.next.next
    #@ done
    return slow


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
print_list(middle(read_list(values)))
