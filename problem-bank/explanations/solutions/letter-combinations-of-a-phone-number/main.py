KEYS = ["", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"]


def extend(digits, chosen, out):
    #@ full
    if len(chosen) == len(digits):
        out.append("".join(chosen))
        return
    #@ loop
    for letter in KEYS[int(digits[len(chosen)])]:
        #@ choose
        chosen.append(letter)
        #@ deeper
        extend(digits, chosen, out)
        #@ undo
        chosen.pop()


def combinations(digits):
    #@ start
    out = []
    extend(digits, [], out)
    return out


#@ io
print(*combinations(input()), sep="\n")
