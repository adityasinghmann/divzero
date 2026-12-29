def place(n, row, columns, falling, rising):
    #@ full
    if row == n:
        return 1
    ways = 0
    for c in range(n):
        #@ free
        if columns[c] or falling[row - c + n] or rising[row + c]:
            continue
        #@ choose
        columns[c] = falling[row - c + n] = rising[row + c] = True
        #@ deeper
        ways += place(n, row + 1, columns, falling, rising)
        #@ undo
        columns[c] = falling[row - c + n] = rising[row + c] = False
    #@ back
    return ways


#@ io
n = int(input())
print(place(n, 0, [False] * n, [False] * (2 * n), [False] * (2 * n)))
