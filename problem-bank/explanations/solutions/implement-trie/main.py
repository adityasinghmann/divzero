import sys
from array import array


def run(ops):
    #@ start
    # Node 0 is the root. A node knows its first child and its next sibling.
    first, sibling = array("i", [0]), array("i", [0])
    letter, is_word = [""], set()
    out = []
    for op, word in ops:
        node = 0
        for c in word:
            #@ look
            child = first[node]
            while child and letter[child] != c:
                child = sibling[child]
            #@ missing
            if not child and op != "insert":
                node = -1
                break
            #@ grow
            if not child:
                child = len(first)
                first.append(0)
                sibling.append(first[node])
                letter.append(c)
                first[node] = child
            #@ step
            node = child
        #@ insert
        if op == "insert":
            is_word.add(node)
        #@ search
        elif op == "search":
            out.append(node in is_word)
        #@ prefix
        else:
            out.append(node > 0)
    #@ done
    return out


#@ io
_, *ops = sys.stdin.read().splitlines()
for answer in run([op.split() for op in ops]):
    print("true" if answer else "false")
