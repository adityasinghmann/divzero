import sys


def run(ops):
    #@ start
    stack = []  # value, smallest so far
    out = []
    for op, *rest in ops:
        #@ push
        if op == "push":
            x = int(rest[0])
            smallest = min(x, stack[-1][1]) if stack else x
            stack.append((x, smallest))
        #@ pop
        elif op == "pop":
            stack.pop()
        #@ top
        elif op == "top":
            out.append(stack[-1][0])
        #@ min
        else:
            out.append(stack[-1][1])
    #@ done
    return out


#@ io
_, *ops = sys.stdin.read().splitlines()
print(*run([op.split() for op in ops]), sep="\n")
