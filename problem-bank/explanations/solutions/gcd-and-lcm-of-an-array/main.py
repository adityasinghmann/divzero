import sys


def gcd(a, b):
    while b:
        #@ divide
        rest = a % b
        a = b
        b = rest
    #@ found
    return a


def gcd_and_lcm(nums):
    #@ start
    divisor = multiple = nums[0]
    for x in nums:
        #@ divisor
        divisor = gcd(divisor, x)
        #@ multiple
        multiple = multiple // gcd(multiple, x) * x
    #@ done
    return divisor, multiple


#@ io
_, *nums = map(int, sys.stdin.read().split())
print(*gcd_and_lcm(nums))
