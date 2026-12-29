import sys


def run(ops):
    #@ start
    root = {}  # a node is a dict: letter -> next node, and "end" where a word ends
    out = []
    for op, word in ops:
        if op == "add":
            #@ add
            node = root
            for c in word:
                node = node.setdefault(c, {})
            #@ end
            node["end"] = {}
        else:
            #@ begin
            here = [root]
            for c in word:
                #@ dot
                if c == ".":
                    here = [below for node in here
                            for key, below in node.items() if key != "end"]
                #@ letter
                else:
                    here = [node[c] for node in here if c in node]
            #@ answer
            out.append(any("end" in node for node in here))
    #@ done
    return out


#@ io
_, *ops = sys.stdin.read().splitlines()
for answer in run([op.split() for op in ops]):
    print("true" if answer else "false")
