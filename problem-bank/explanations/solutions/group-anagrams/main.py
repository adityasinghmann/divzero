import sys
from collections import defaultdict


def group_anagrams(words):
    #@ start
    boxes = defaultdict(list)
    for word in words:
        #@ key
        key = "".join(sorted(word))
        #@ add
        boxes[key].append(word)
    #@ order
    groups = [sorted(group) for group in boxes.values()]
    return sorted(groups)


#@ io
_, *words = sys.stdin.read().split()
for group in group_anagrams(words):
    print(*group)
