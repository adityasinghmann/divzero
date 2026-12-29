import sys


def collide(asteroids):
    #@ start
    stack = []
    for x in asteroids:
        alive = True
        while alive and x < 0 and stack and stack[-1] > 0:
            #@ crash
            top = stack[-1]
            alive = top < -x
            if top <= -x:
                stack.pop()
        #@ push
        if alive:
            stack.append(x)
    #@ done
    return stack


#@ io
_, *asteroids = map(int, sys.stdin.read().split())
print(*collide(asteroids) or ["EMPTY"])
