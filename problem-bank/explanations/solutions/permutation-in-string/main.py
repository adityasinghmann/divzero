def contains_permutation(pattern, text):
    #@ start
    need, have = [0] * 26, [0] * 26
    for c in pattern:
        need[ord(c) - ord("a")] += 1
    size = len(pattern)
    for i, c in enumerate(text):
        #@ enter
        have[ord(c) - ord("a")] += 1
        #@ leave
        if i >= size:
            have[ord(text[i - size]) - ord("a")] -= 1
        #@ compare
        if have == need:
            return True
    #@ done
    return False


#@ io
print("true" if contains_permutation(input(), input()) else "false")
