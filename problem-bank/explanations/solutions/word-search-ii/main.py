import sys


def walk(board, node, r, c, found):
    #@ fits
    if not (0 <= r < len(board) and 0 <= c < len(board[0])):
        return
    letter = board[r][c]
    if letter not in node:
        return
    #@ word
    child = node[letter]
    if "word" in child:
        found.append(child.pop("word"))
    #@ mark
    board[r][c] = "#"
    #@ around
    walk(board, child, r, c + 1, found)
    walk(board, child, r + 1, c, found)
    walk(board, child, r, c - 1, found)
    walk(board, child, r - 1, c, found)
    #@ undo
    board[r][c] = letter
    #@ prune
    if not child:
        del node[letter]


def spelled(board, words):
    #@ build
    root = {}  # a node is a dict: letter -> next node, and "word" where a word ends
    for word in words:
        node = root
        for c in word:
            node = node.setdefault(c, {})
        node["word"] = word
    #@ start
    found = []
    for r in range(len(board)):
        for c in range(len(board[0])):
            walk(board, root, r, c, found)
    #@ done
    return sorted(found)


#@ io
rows, _, *lines = sys.stdin.read().split()
board, words = lines[:int(rows)], lines[int(rows) + 1:]
print("\n".join(spelled([list(row) for row in board], words)) or "EMPTY")
