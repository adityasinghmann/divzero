def longest(s, k):
    #@ start
    count = dict.fromkeys(s, 0)
    left = best = 0
    for right, c in enumerate(s):
        #@ enter
        count[c] += 1
        while right - left + 1 - max(count.values()) > k:
            #@ shrink
            count[s[left]] -= 1
            left += 1
        #@ record
        best = max(best, right - left + 1)
    #@ done
    return best


#@ io
print(longest(input(), int(input())))
