ALL = 0xFFFFFFFF  # 32 ones


def add(a, b):
    while b:
        #@ carry
        carry = (a & b) << 1 & ALL
        #@ add
        a = a ^ b
        b = carry
    #@ done
    return a if a >> 31 == 0 else ~(a ^ ALL)


#@ io
a, b = int(input()), int(input())
print(add(a & ALL, b & ALL))
