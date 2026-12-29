def count_primes(n):
    #@ start
    prime = bytearray([1]) * max(n, 2)
    prime[0] = prime[1] = 0
    p = 2
    while p * p < n:
        #@ skip
        if prime[p]:
            #@ cross
            prime[p * p::p] = bytes(len(range(p * p, n, p)))
        #@ skip
        p += 1
    #@ done
    return sum(prime)


#@ io
n = int(input())
print(count_primes(n))
