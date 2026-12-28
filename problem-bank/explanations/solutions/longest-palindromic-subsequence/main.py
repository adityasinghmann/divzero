def longest_palindrome(s):
    #@ table
    n = len(s)
    keep = [[1 if l == r else 0 for r in range(n)] for l in range(n)]
    #@ cells
    for l in range(n - 1, -1, -1):
        for r in range(l + 1, n):
            #@ same
            if s[l] == s[r]:
                keep[l][r] = keep[l + 1][r - 1] + 2
            #@ differ
            else:
                keep[l][r] = max(keep[l + 1][r], keep[l][r - 1])
    #@ done
    return keep[0][n - 1]


#@ io
print(longest_palindrome(input().strip()))
