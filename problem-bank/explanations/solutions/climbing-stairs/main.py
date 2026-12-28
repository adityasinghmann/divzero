def climb(n):
    #@ start
    ways = [0] * (n + 1)
    ways[0] = 1
    ways[1] = 1
    #@ loop
    for i in range(2, n + 1):
        #@ fill
        ways[i] = ways[i - 1] + ways[i - 2]
    #@ done
    return ways[n]


#@ io
print(climb(int(input())))
