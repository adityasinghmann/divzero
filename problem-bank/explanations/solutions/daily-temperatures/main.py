import sys


def waiting_days(temperatures):
    #@ start
    wait = [0] * len(temperatures)
    stack = []
    for i, today in enumerate(temperatures):
        while stack and temperatures[stack[-1]] < today:
            #@ warmer
            day = stack.pop()
            wait[day] = i - day
        #@ push
        stack.append(i)
    #@ done
    return wait


#@ io
_, *temperatures = map(int, sys.stdin.read().split())
print(*waiting_days(temperatures))
