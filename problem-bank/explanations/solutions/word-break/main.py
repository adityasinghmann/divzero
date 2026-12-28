import sys


def can_cut(s, dictionary):
    #@ start
    n = len(s)
    can = [False] * (n + 1)
    can[0] = True
    #@ loop
    for i in range(1, n + 1):
        #@ word
        for word in dictionary:
            start = i - len(word)
            #@ check
            if start >= 0 and can[start] and s[start:i] == word:
                can[i] = True
                break
    #@ done
    return can[n]


#@ io
s, _, *dictionary = sys.stdin.read().split()
print("true" if can_cut(s, dictionary) else "false")
