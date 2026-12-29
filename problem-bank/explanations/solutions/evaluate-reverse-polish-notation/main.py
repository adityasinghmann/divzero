def evaluate(tokens):
    #@ start
    stack = []
    for token in tokens:
        #@ number
        if token not in ("+", "-", "*", "/"):
            stack.append(int(token))
        else:
            #@ operands
            b = stack.pop()
            a = stack.pop()
            #@ compute
            if token == "+":
                stack.append(a + b)
            elif token == "-":
                stack.append(a - b)
            elif token == "*":
                stack.append(a * b)
            else:
                stack.append(int(a / b))
    #@ done
    return stack[0]


#@ io
print(evaluate(input().split()))
