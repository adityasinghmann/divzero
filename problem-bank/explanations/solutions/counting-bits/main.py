def count_bits(n):
    #@ start
    ones = [0] * (n + 1)
    #@ count
    for i in range(1, n + 1):
        ones[i] = ones[i // 2] + i % 2
    #@ done
    return ones


#@ io
print(*count_bits(int(input())))
