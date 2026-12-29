import sys


def run(ops):
    #@ start
    store, out = {}, []
    for op, key, *rest in ops:
        versions = store.setdefault(key, [])
        if op == "set":
            #@ set
            versions.append((int(rest[1]), rest[0]))
        else:
            #@ get
            time = int(rest[0])
            low, high = 0, len(versions)
            while low < high:
                #@ half
                mid = (low + high) // 2
                if versions[mid][0] <= time:
                    low = mid + 1
                else:
                    high = mid
            #@ answer
            out.append(versions[low - 1][1] if low else "NONE")
    #@ done
    return out


#@ io
_, *lines = sys.stdin.read().splitlines()
for answer in run([line.split() for line in lines]):
    print(answer)
