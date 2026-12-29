MOD = 1_000_000_007


def times(a, b):
    #@ times
    return [[(row[0] * b[0][c] + row[1] * b[1][c]) % MOD for c in (0, 1)] for row in a]


def fibonacci(n):
    #@ start
    result = [[1, 0], [0, 1]]
    step = [[1, 1], [1, 0]]
    while n > 0:
        #@ use
        if n % 2 == 1:
            result = times(result, step)
        #@ square
        step = times(step, step)
        n //= 2
    #@ done
    return result[0][1]


#@ io
print(fibonacci(int(input())))
