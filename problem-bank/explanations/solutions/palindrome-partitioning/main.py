def is_palindrome(piece):
    #@ mirror
    return piece == piece[::-1]


def extend(s, start, chosen, out):
    #@ full
    if start == len(s):
        out.append(" ".join(chosen))
        return
    #@ loop
    for end in range(start + 1, len(s) + 1):
        #@ check
        piece = s[start:end]
        if not is_palindrome(piece):
            continue
        #@ choose
        chosen.append(piece)
        #@ deeper
        extend(s, end, chosen, out)
        #@ undo
        chosen.pop()


def partitions(s):
    #@ start
    out = []
    extend(s, 0, [], out)
    return out


#@ io
print(*partitions(input()), sep="\n")
