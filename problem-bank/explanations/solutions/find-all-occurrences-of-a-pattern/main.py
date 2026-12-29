def occurrences(text, pattern):
    #@ start
    m, k = len(pattern), 0
    border, out = [0] * m, []
    for i in range(1, m):
        #@ shorter
        while k > 0 and pattern[i] != pattern[k]:
            k = border[k - 1]
        #@ longer
        if pattern[i] == pattern[k]:
            k += 1
        border[i] = k
    #@ scan
    k = 0
    for i, c in enumerate(text):
        #@ slide
        while k > 0 and c != pattern[k]:
            k = border[k - 1]
        #@ match
        if c == pattern[k]:
            k += 1
        #@ found
        if k == m:
            out.append(i - m + 1)
            k = border[k - 1]
    #@ done
    return out


#@ io
print(*occurrences(input(), input()) or ["EMPTY"])
