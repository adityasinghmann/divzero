import sys


class Cache:
    def __init__(self):
        self.value, self.uses = {}, {}  # by key
        self.group = {}  # number of uses -> keys, the oldest first
        self.least = 0


def touch(c, key):
    #@ touch
    count = c.uses[key]
    c.uses[key] += 1
    del c.group[count][key]
    if not c.group[count] and c.least == count:
        c.least += 1
    c.group.setdefault(count + 1, {})[key] = None


def run(capacity, ops):
    #@ start
    c, out = Cache(), []
    for op, key, *rest in ops:
        known = key in c.value
        #@ absent
        if op == "get" and not known:
            out.append(-1)
        #@ get
        elif op == "get":
            out.append(c.value[key])
            touch(c, key)
        #@ change
        elif known:
            c.value[key] = rest[0]
            touch(c, key)
        #@ -
        else:
            #@ evict
            if len(c.value) == capacity:
                oldest = next(iter(c.group[c.least]))
                del c.group[c.least][oldest], c.value[oldest], c.uses[oldest]
            #@ insert
            c.value[key] = rest[0]
            c.uses[key] = c.least = 1
            c.group.setdefault(1, {})[key] = None
    #@ done
    return out


#@ io
lines = sys.stdin.read().splitlines()
ops = [(op, *map(int, rest)) for op, *rest in (line.split() for line in lines[2:])]
for answer in run(int(lines[0]), ops):
    print(answer)
