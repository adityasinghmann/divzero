MOD, BASE = 1_000_000_007, 31


def repeated(s, size):
    #@ first
    code = [ord(c) - 96 for c in s]
    hash_ = 0
    for x in code[:size]:
        hash_ = (hash_ * BASE + x) % MOD
    top = pow(BASE, size - 1, MOD)
    seen = {hash_: [0]}
    for i in range(1, len(s) - size + 1):
        #@ roll
        hash_ = (hash_ - code[i - 1] * top) % MOD
        hash_ = (hash_ * BASE + code[i + size - 1]) % MOD
        #@ compare
        if hash_ in seen:
            if any(s[j:j + size] == s[i:i + size] for j in seen[hash_]):
                return True
        #@ remember
        seen.setdefault(hash_, []).append(i)
    #@ nothing
    return False


def longest(s):
    #@ start
    low, high = 0, len(s)
    while high - low > 1:
        #@ middle
        mid = (low + high) // 2
        #@ shift
        if repeated(s, mid):
            low = mid
        else:
            high = mid
    #@ done
    return low


#@ io
print(longest(input()))
