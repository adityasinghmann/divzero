def power(base, exp, mod):
    #@ start
    result = 1 % mod
    base %= mod
    while exp > 0:
        #@ use
        if exp % 2 == 1:
            result = result * base % mod
        #@ square
        base = base * base % mod
        exp //= 2
    #@ done
    return result


#@ io
print(power(int(input()), int(input()), int(input())))
