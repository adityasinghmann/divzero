import sys
from collections import defaultdict


#@ find
def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
#@ -


def merge_accounts(accounts):
    #@ start
    parent = list(range(len(accounts)))
    owner = {}
    #@ each
    for i, (_, *handles) in enumerate(accounts):
        for handle in handles:
            #@ join
            first = owner.setdefault(handle, i)
            parent[find(parent, i)] = find(parent, first)
    #@ collect
    groups = defaultdict(set)
    for i, (_, *handles) in enumerate(accounts):
        groups[find(parent, i)].update(handles)
    #@ write
    lines = []
    for root, handles in groups.items():
        lines.append(" ".join([accounts[root][0], *sorted(handles)]))
    return sorted(lines)


#@ io
_, *lines = sys.stdin.read().splitlines()
print(*merge_accounts([line.split() for line in lines]), sep="\n")
