def shortest(s):
    #@ start
    n, k = len(s), 0
    border = [0] * n
    for i in range(1, n):
        #@ shorter
        while k > 0 and s[i] != s[k]:
            k = border[k - 1]
        #@ longer
        if s[i] == s[k]:
            k += 1
        border[i] = k
    #@ turn
    back = s[::-1]
    k = 0
    for c in back:
        #@ slide
        while k > 0 and c != s[k]:
            k = border[k - 1]
        #@ match
        if c == s[k]:
            k += 1
    #@ done
    return back[:n - k] + s


#@ io
print(shortest(input()))
