import sys


def is_palindrome(text):
    #@ init
    left, right = 0, len(text) - 1
    #@ loop
    while left < right:
        #@ skip-left
        if not text[left].isalnum():
            left += 1
        #@ skip-right
        elif not text[right].isalnum():
            right -= 1
        #@ mismatch
        elif text[left].lower() != text[right].lower():
            return False
        #@ match
        else:
            left += 1
            right -= 1
    #@ done
    return True


#@ io
text = sys.stdin.readline().rstrip("\n")
print("true" if is_palindrome(text) else "false")
