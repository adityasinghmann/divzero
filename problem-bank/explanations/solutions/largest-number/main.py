from functools import cmp_to_key


def before(a, b):
    #@ compare
    return -1 if a + b > b + a else 1


def largest(words):
    #@ sort
    words.sort(key=cmp_to_key(before))
    #@ zero
    if words[0] == "0":
        return "0"
    #@ join
    return "".join(words)


#@ io
input()
print(largest(input().split()))
