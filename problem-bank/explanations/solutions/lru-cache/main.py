import sys


OLD, NEW = -1, -2  # the two ends of the list
VALUE, OLDER, NEWER = 0, 1, 2  # an entry is [value, older key, newer key]


def unlink(cache, key):
    #@ unlink
    _, older, newer = cache[key]
    cache[older][NEWER] = newer
    cache[newer][OLDER] = older


def append(cache, key, value):
    #@ append
    last = cache[NEW][OLDER]
    cache[key] = [value, last, NEW]
    cache[last][NEWER] = key
    cache[NEW][OLDER] = key


def run(capacity, ops):
    #@ start
    cache = {OLD: [0, OLD, NEW], NEW: [0, OLD, NEW]}
    out = []
    for op, key, *rest in ops:
        known = key in cache
        if op == "get":
            #@ get
            if known:
                value = cache[key][VALUE]
                unlink(cache, key)
                append(cache, key, value)
                out.append(value)
            #@ absent
            else:
                out.append(-1)
        else:
            #@ put
            if known:
                unlink(cache, key)
            append(cache, key, rest[0])
            #@ evict
            if len(cache) > capacity + 2:
                oldest = cache[OLD][NEWER]
                unlink(cache, oldest)
                del cache[oldest]
    #@ done
    return out


#@ io
lines = sys.stdin.read().splitlines()
ops = [(op, *map(int, rest)) for op, *rest in (line.split() for line in lines[2:])]
for answer in run(int(lines[0]), ops):
    print(answer)
