def pieces(s):
    #@ last
    last = {c: i for i, c in enumerate(s)}
    #@ start
    out = []
    start = end = 0
    for i, c in enumerate(s):
        #@ reach
        end = max(end, last[c])
        #@ cut
        if i == end:
            out.append(i - start + 1)
            start = i + 1
    #@ done
    return out


#@ io
print(*pieces(input()))
