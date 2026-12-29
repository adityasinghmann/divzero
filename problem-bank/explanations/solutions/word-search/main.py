import sys


def spell(board, word, k, r, c):
    #@ fits
    if not (0 <= r < len(board) and 0 <= c < len(board[0])):
        return False
    if board[r][c] != word[k]:
        return False
    #@ last
    if k + 1 == len(word):
        return True
    #@ mark
    board[r][c] = "#"
    #@ around
    found = (spell(board, word, k + 1, r, c + 1)
             or spell(board, word, k + 1, r + 1, c)
             or spell(board, word, k + 1, r, c - 1)
             or spell(board, word, k + 1, r - 1, c))
    #@ undo
    board[r][c] = word[k]
    return found


def exists(board, word):
    #@ rare
    letters = "".join("".join(row) for row in board)
    if letters.count(word[0]) > letters.count(word[-1]):
        word = word[::-1]
    #@ start
    for r in range(len(board)):
        for c in range(len(board[0])):
            if spell(board, word, 0, r, c):
                return True
    #@ nowhere
    return False


#@ io
_, _, *rows, word = sys.stdin.read().split()
print("true" if exists([list(row) for row in rows], word) else "false")
