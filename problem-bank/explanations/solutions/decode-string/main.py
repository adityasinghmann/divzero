def decode(s):
    #@ start
    stack, text, times = [], "", 0
    for c in s:
        #@ digit
        if c.isdigit():
            times = times * 10 + int(c)
        #@ open
        elif c == "[":
            stack.append((text, times))
            text, times = "", 0
        #@ close
        elif c == "]":
            before, count = stack.pop()
            text = before + text * count
        #@ letter
        else:
            text += c
    #@ done
    return text


#@ io
print(decode(input()))
