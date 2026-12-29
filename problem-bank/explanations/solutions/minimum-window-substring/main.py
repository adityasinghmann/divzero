def shortest(s, t):
    #@ start
    need = dict.fromkeys(s, 0)
    for c in t:
        need[c] = need.get(c, 0) + 1
    missing = len(t)
    left = start = 0
    best = len(s) + 1
    for right, c in enumerate(s):
        #@ enter
        if need[c] > 0:
            missing -= 1
        need[c] -= 1
        while missing == 0:
            #@ record
            if right - left + 1 < best:
                best = right - left + 1
                start = left
            #@ shrink
            need[s[left]] += 1
            if need[s[left]] > 0:
                missing += 1
            left += 1
    #@ done
    return "-1" if best > len(s) else s[start:start + best]


#@ io
print(shortest(input(), input()))
