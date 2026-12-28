def decodings(digits):
    #@ start
    n = len(digits)
    ways = [0] * (n + 1)
    ways[0] = 1
    #@ loop
    for i in range(1, n + 1):
        #@ one
        if digits[i - 1] != "0":
            ways[i] += ways[i - 1]
        #@ two
        if i >= 2:
            pair = int(digits[i - 2:i])
            if 10 <= pair <= 26:
                ways[i] += ways[i - 2]
    #@ done
    return ways[n]


#@ io
print(decodings(input().strip()))
