def longest(s):
    #@ start
    last = {}
    left = best = 0
    for right, c in enumerate(s):
        #@ jump
        if last.get(c, -1) >= left:
            left = last[c] + 1
        #@ enter
        last[c] = right
        best = max(best, right - left + 1)
    #@ done
    return best


#@ io
print(longest(input()))
