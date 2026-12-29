import sys


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def remove_from_end(head, k):
    #@ start
    dummy = Node(0, head)
    slow = fast = dummy
    #@ lead
    for _ in range(k):
        fast = fast.next
    while fast.next:
        #@ run
        slow = slow.next
        fast = fast.next
    #@ remove
    slow.next = slow.next.next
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
_, *values, k = sys.stdin.read().split()
left = remove_from_end(read_list(values), int(k))
if left:
    print_list(left)
else:
    print("EMPTY")
