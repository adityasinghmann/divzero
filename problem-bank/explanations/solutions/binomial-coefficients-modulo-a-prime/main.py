import sys


MOD = 1_000_000_007


def power(base, exp):
    #@ power
    return pow(base, exp, MOD)


def choose(queries):
    #@ start
    most = max(n for n, _ in queries)
    fact, undo, out = [1] * (most + 1), [1] * (most + 1), []
    #@ factorials
    for i in range(1, most + 1):
        fact[i] = fact[i - 1] * i % MOD
    #@ inverse
    undo[most] = power(fact[most], MOD - 2)
    #@ backwards
    for i in range(most, 0, -1):
        undo[i - 1] = undo[i] * i % MOD
    for n, k in queries:
        #@ query
        if k > n:
            out.append(0)
        else:
            out.append(fact[n] * undo[k] % MOD * undo[n - k] % MOD)
    #@ done
    return out


#@ io
_, *numbers = map(int, sys.stdin.read().split())
print(*choose([*zip(numbers[::2], numbers[1::2])]), sep="\n")
