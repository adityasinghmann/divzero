def extend(n, opened, closed, text, out):
    #@ full
    if len(text) == 2 * n:
        out.append(text)
        return
    #@ open
    if opened < n:
        extend(n, opened + 1, closed, text + "(", out)
    #@ close
    if closed < opened:
        extend(n, opened, closed + 1, text + ")", out)


def parentheses(n):
    #@ start
    out = []
    extend(n, 0, 0, "", out)
    return out


#@ io
print(*parentheses(int(input())), sep="\n")
