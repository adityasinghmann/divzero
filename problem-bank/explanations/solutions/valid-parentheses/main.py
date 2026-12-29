def is_valid(s):
    #@ start
    partner = {"(": ")", "[": "]", "{": "}"}
    waiting = []
    for c in s:
        #@ open
        if c in partner:
            waiting.append(partner[c])
        #@ close
        else:
            if not waiting or waiting[-1] != c:
                return False
            waiting.pop()
    #@ done
    return not waiting


#@ io
print("true" if is_valid(input()) else "false")
