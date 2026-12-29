def smallest(num, k):
    #@ start
    kept = []
    for digit in num:
        while k > 0 and kept and kept[-1] > digit:
            #@ drop
            kept.pop()
            k -= 1
        #@ push
        kept.append(digit)
    #@ cut
    kept = kept[:len(kept) - k]
    #@ zeros
    return "".join(kept).lstrip("0") or "0"


#@ io
print(smallest(input(), int(input())))
