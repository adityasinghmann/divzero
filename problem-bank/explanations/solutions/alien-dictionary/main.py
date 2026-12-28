import sys
from heapq import heappop, heappush


def first_difference(a, b):
    """The first two letters that differ, or None if one word begins with the other."""
    return next(((x, y) for x, y in zip(a, b) if x != y), None)


def alphabet(words):
    #@ letters
    after = {letter: set() for letter in sorted(set("".join(words)))}
    missing = dict.fromkeys(after, 0)
    #@ compare
    for a, b in zip(words, words[1:]):
        pair = first_difference(a, b)
        if pair is None and len(a) > len(b):
            return "INVALID"
        if pair and pair[1] not in after[pair[0]]:
            after[pair[0]].add(pair[1])
            missing[pair[1]] += 1
    #@ ready
    ready = [letter for letter in after if missing[letter] == 0]
    order = ""
    #@ take
    while ready:
        letter = heappop(ready)
        order += letter
        #@ open
        for later in sorted(after[letter]):
            missing[later] -= 1
            if missing[later] == 0:
                heappush(ready, later)
    #@ done
    return order if len(order) == len(after) else "INVALID"


#@ io
_, *words = sys.stdin.read().split()
print(alphabet(words))
