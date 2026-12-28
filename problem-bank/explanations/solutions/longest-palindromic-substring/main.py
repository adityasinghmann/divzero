def longest_palindrome(s):
    #@ start
    n = len(s)
    best_start, best_length = 0, 0
    #@ centre
    for centre in range(2 * n - 1):
        left = centre // 2
        right = left + centre % 2
        #@ grow
        while left >= 0 and right < n and s[left] == s[right]:
            left -= 1
            right += 1
        #@ keep
        length = right - left - 1
        if length > best_length:
            best_length = length
            best_start = left + 1
    #@ done
    return s[best_start:best_start + best_length]


#@ io
print(longest_palindrome(input().strip()))
