import sys
from collections import defaultdict


def anagrams(s, t):
    #@ length
    if len(s) != len(t):
        return False
    #@ up
    count = defaultdict(int)
    for c in s:
        count[c] += 1
    #@ down
    for c in t:
        count[c] -= 1
        if count[c] < 0:
            return False
    #@ done
    return True


#@ io
s, t = sys.stdin.read().split()
print("true" if anagrams(s, t) else "false")
