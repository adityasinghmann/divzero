import sys


def fewest_candies(ratings):
    #@ start
    n = len(ratings)
    candies = [1] * n
    #@ left
    for i in range(1, n):
        if ratings[i] > ratings[i - 1]:
            candies[i] = candies[i - 1] + 1
    #@ right
    for i in range(n - 2, -1, -1):
        if ratings[i] > ratings[i + 1]:
            candies[i] = max(candies[i], candies[i + 1] + 1)
    #@ done
    return sum(candies)


#@ io
_, *ratings = map(int, sys.stdin.read().split())
print(fewest_candies(ratings))
