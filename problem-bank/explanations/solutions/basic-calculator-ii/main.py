def calculate(expression):
    #@ start
    terms, number, sign = [], 0, "+"
    for c in expression + "+":
        #@ digit
        if c.isdigit():
            number = number * 10 + int(c)
        elif c != " ":
            #@ add
            if sign == "+":
                terms.append(number)
            elif sign == "-":
                terms.append(-number)
            #@ multiply
            elif sign == "*":
                terms.append(terms.pop() * number)
            else:
                terms.append(int(terms.pop() / number))
            #@ next
            sign = c
            number = 0
    #@ done
    return sum(terms)


#@ io
print(calculate(input()))
