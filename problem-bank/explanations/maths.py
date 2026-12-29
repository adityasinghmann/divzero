"""Numbers: primes, divisors, powers and choices."""
from math import gcd, lcm

from board import NO, ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names

MOD = 1_000_000_007

# ═════════════════════════════════════════════════════════════════════════════
# Count Primes
# ═════════════════════════════════════════════════════════════════════════════

def table(n, tones, **values):
    """The numbers from 0 to n - 1, ten in a row."""
    size = max(n, 2)
    wide = min(10, size)
    rows = [[k if k < size else NO for k in range(r, r + wide)] for r in range(0, size, wide)]
    return board(grid("t", rows, "the numbers smaller than n" if n > 1 else "0 and 1", tones={(k // wide, k % wide): t for k, t in tones.items()}), **values)


def sieve_tones(prime, extra=None):
    return {**{k: "out" for k, p in enumerate(prime) if not p}, **(extra or {})}


def sieve_start(e):
    v = e.a
    if hasattr(e.b, "p") or not hasattr(v, "p"):
        return MERGE
    memory.clear()
    if v.n < 3:
        return "Prime numbers begin with 2. There is no prime number below " + str(v.n) + ".", table(v.n, sieve_tones(v.prime))
    return "Assume that all numbers are prime, except 0 and 1. Then cross out everything that is a multiple of a smaller number.", table(v.n, sieve_tones(v.prime))


def sieve_skip(e):
    v, b = e.a, e.b
    if v.p == b.p and not v.prime[v.p] and v.p * v.p < v.n:
        return MERGE
    if v.p != b.p and not b.prime[b.p] and b.p * b.p < v.n:
        q = next(d for d in range(2, b.p) if b.p % d == 0)
        return f"{b.p} is crossed out already, because it is a multiple of {q}. Its own multiples are gone as well. Skip it.", table(v.n, sieve_tones(v.prime, {b.p: "now"}))
    return MERGE


def sieve_cross(e):
    v, b = e.a, e.b
    p = v.p
    many = list(range(p * p, v.n, p))
    new = [k for k in many if b.prime[k]]
    shown = f"{', '.join(map(str, many[:3]))}{' and so on' if len(many) > 3 else ''}"
    before = [k for k in range(2 * p, p * p, p)][:3]
    first = f" The smaller ones ({', '.join(map(str, before))}{' …' if p > 5 else ''}) are gone because of smaller factors." if p > 3 else " 6 is gone already, because of the 2." if p == 3 else ""
    gone = [k for k in many if not b.prime[k]]
    return (f"{p} is not crossed out, so it is prime. Cross out its multiples from {p} · {p} = {p * p} on: {shown}.{first}", table(v.n, {**sieve_tones(v.prime), **{k: "bad" for k in gone}, **{k: "a" for k in new}, p: "now"}),
            ask(f"{p} is prime. At which multiple do we begin to cross out?", f"at {p * p}", (f"at {p}", f"{p} itself is prime."), (f"at {p * (p - 1)}", f"{p * (p - 1)} is a multiple of {p - 1}, so it is gone already.")) if p > 2 else None)


def sieve_done(e):
    v = e.b
    left = [k for k, p in enumerate(v.prime) if p]
    p = v.p
    why = f"{p} · {p} = {p * p} is not smaller than {v.n}, so nothing else can be crossed out. " if v.n > 2 else ""
    return why + (f"{e.result} prime numbers are left: {', '.join(map(str, left))}." if len(left) > 1 else f"One prime number is left: {left[0]}." if left else "The answer is 0."), table(v.n, sieve_tones(v.prime, {k: "good" for k in left}), answer=e.result)


def dozen(tones, **values):
    return table(20, tones, **values)


explain(
    "Count Primes", "board", "count_primes",
    plain="How many prime numbers are there below n? A prime number can be divided only by 1 and by itself.",
    slow="Testing every number by dividing: hundreds of millions of divisions for n = 5,000,000.",
    idea="Turn it around. Do not ask of each number whether it has a divisor. Instead, let every prime number cross out its own multiples. What is never crossed out is prime. This is the sieve of Eratosthenes, more than 2,000 years old.",
    recipe=dict(keep="For each number: crossed out or not.", start="Nothing is crossed out except 0 and 1.", step="Take the next number that is not crossed out. It is prime. Cross out p · p, p · p + p, and so on.",
                why="Every number that is not prime has a prime factor p with p · p not larger than the number. So it gets crossed out in time.", answer="How many numbers are left."),
    time="O(n log log n), almost O(n)", space="O(n)", legend={"now": "this number", "a": "crossed out now", "bad": "crossed out before", "out": "not prime", "good": "prime"},
    why=intro("Cross out instead of testing.",
              ("2 is prime. So 4, 6, 8, 10 … are not: they are multiples of 2. One walk removes half of all numbers.", dozen({0: "out", 1: "out", 2: "now", **{k: "a" for k in range(4, 20, 2)}})),
              ("The next number left is 3. Nobody smaller divides it, so it is prime. Cross out 9 and 15. 6, 12 and 18 are gone already.", dozen({0: "out", 1: "out", **{k: "out" for k in range(4, 20, 2)}, 3: "now", 9: "a", 15: "a", 12: "bad", 18: "bad"}),
               ask("Why does crossing out for 3 begin at 9, not at 6?", "6 = 2 · 3 is gone because of the 2", ("6 is prime", "6 = 2 · 3."), ("to save the 6 for later", "It has been crossed out by the 2."))),
              ("And where do we stop? The next one, 5, would begin at 25. That is beyond 20, so all numbers left are prime: 2, 3, 5, 7, 11, 13, 17 and 19.", dozen({**{k: "out" for k in range(20)}, **{k: "good" for k in (2, 3, 5, 7, 11, 13, 17, 19)}})),
              label="The key insight"),
    notes={"cpp": "vector<bool> needs only one bit for each number. p * p stays small, because the loop ends at the root of n.", "java": "p * p stays small, because the loop ends at the root of n.", "python": "A whole row of places is overwritten with zeros at once. That is much faster than a loop."},
    blocks={
        "start": text("All of them could be prime", "Except 0 and 1."),
        "skip": text("Crossed out?", "Then it is not prime, and its multiples are gone, too."),
        "cross": text("Cross out the multiples", "From p · p on, in steps of p.", None, "Beginning at 2 · p is not wrong, but crosses out many numbers twice."),
        "done": text("Count what is left", "Nobody has crossed them out, so they are prime."),
        "io": text("Read the input", "Reads n."),
    },
    frames={"start": sieve_start, "skip": sieve_skip, "cross": sieve_cross, "done": sieve_done},
    cases=[
        case("Example", "The four prime numbers below 10.", 10),
        case("Up to 50", "Four rounds are enough.", 50),
        case("The limit does not count", "25 itself is not smaller than 25.", 25),
        case("Too small", "There is no prime number below 2.", 2),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# GCD and LCM of an Array
# ═════════════════════════════════════════════════════════════════════════════

def bars(a, b, tones=None, **values):
    """a as a bar, the largest multiple of b that fits, and the rest."""
    top = memory["top"]
    if not b:
        a = None
    q, rest = divmod(a, b) if b else (0, 0)
    return board(grid("nums", memory["nums"], "nums", cols=range(len(memory["nums"])), tones=memory.get("on")),
                 grid("s", [[0, a] if b else [None, None], [0, q * b] if q else [None, None], [q * b, a] if rest and b else [None, None]], "the larger number, how far the smaller one reaches, and the rest", look="spans", axis=[0, top], tones=tones or {(0, 0): "a", (1, 0): "now", (2, 0): "c"}), **values)


def gcd_open(e):
    v = e.a
    memory.clear()
    # The longest strip that will be drawn: only for the size of the picture.
    top, low, high = 1, v.nums[0], v.nums[0]
    for x in v.nums[1:]:
        top = max(top, low, x, high if high != low else 1)
        low, high = gcd(low, x), lcm(high, x)
    memory.update(nums=v.nums, top=top, i=0, on={}, task=None)
    return MERGE


def gcd_start(e):
    v = e.a
    if not hasattr(v, "multiple") or hasattr(e.b, "multiple"):
        return MERGE
    return f"Take the numbers one after the other. Begin with {v.nums[0]}: alone, it is its own greatest divisor and its own smallest multiple.", bars(v.nums[0], 0, divisor=v.divisor, multiple=v.multiple)


def gcd_task(name):
    def frame(e):
        v = e.a
        if name == "divisor":
            memory["on"] = {memory["i"]: "now", **{k: "out" for k in range(memory["i"])}}
        a = v.divisor if name == "divisor" else v.multiple
        memory["task"] = name, a, v.x
        memory["pairs"] = []
        return MERGE
    return frame


def gcd_divide(e):
    v, b = e.a, e.b
    if v.b == b.b and v.a == b.a:
        return MERGE
    q, rest = divmod(b.a, b.b)
    name, a, x = memory["task"]
    begin = not memory["pairs"]
    memory["pairs"].append((b.a, b.b))
    if memory["i"] == 0 or name == "multiple" and (a, x) == memory.get("known"):
        return MERGE
    if q == 0:
        return f"What is the greatest common divisor of {b.a} and {b.b}? {b.b} does not fit into {b.a}. So the first step only swaps them.", bars(b.b, b.a, {(0, 0): "a", (1, 0): "now", (2, 0): "c"})
    head = f"What is the greatest common divisor of {b.a} and {b.b}? " if begin else ""
    fits = f"{b.b} fits {'once' if q == 1 else 'twice' if q == 2 else f'{q} times'} into {b.a}, " + (f"and {rest} is left. " if rest else "and nothing is left. ")
    why = f"Whatever divides both, divides the rest, too. So go on with {b.b} and {rest}." if rest else f"So {b.b} is the answer."
    return (head + fits + why, bars(b.a, b.b),
            ask(f"{b.a} divided by {b.b} leaves {rest}. Which two numbers have the same greatest common divisor?", f"{b.b} and {rest}", (f"{b.a} and {rest}" if b.a != b.b else f"{q} and {rest}", "The larger number is replaced, not the smaller one."), (f"{q} and {rest}", "How often it fits does not matter.")) if rest and q != b.b else None)


def gcd_divisor(e):
    v = e.a
    memory["known"] = e.b.divisor, v.x
    if memory["i"] == 0:
        return MERGE
    return f"So the greatest common divisor so far is {v.divisor}.", bars(v.divisor, 0, divisor=v.divisor, multiple=v.multiple)


def gcd_multiple(e):
    v, b = e.a, e.b
    i = memory["i"]
    memory["i"] += 1
    if i == 0:
        return MERGE
    d = gcd(b.multiple, v.x)
    return (f"The smallest common multiple of {b.multiple} and {v.x}: multiply them, but count what they share only once. {b.multiple} / {d} · {v.x} = {v.multiple}.", bars(v.multiple, 0, divisor=v.divisor, multiple=v.multiple),
            ask(f"{b.multiple} and {v.x} share the factor {d}. What is their smallest common multiple?", v.multiple, (b.multiple * v.x, f"The factor {d} is counted twice there."), (d, "That is their greatest common divisor.")) if d > 1 and v.multiple != d else None)


def gcd_done(e):
    v = e.b
    memory["on"] = {k: "good" for k in range(len(v.nums))}
    return f"All numbers are included. The greatest common divisor is {e.result[0]}, the smallest common multiple is {e.result[1]}.", bars(v.multiple, 0, answer=" ".join(map(str, e.result)))


def tiles(a, b, tones=None, **values):
    q, rest = divmod(a, b)
    return board(grid("s", [[0, a], [0, q * b], [q * b, a] if rest else [None, None]], "a strip, the tiles that fit, and the rest", look="spans", axis=[0, 18], tones=tones or {(0, 0): "a", (1, 0): "now", (2, 0): "c"}), **values)


explain(
    "GCD and LCM of an Array", "board", ("gcd_and_lcm", "gcd"),
    plain="Which is the largest number that divides all numbers of the array? And which is the smallest that all of them divide?",
    slow="Trying all divisors: up to a billion divisions for a single number.",
    idea="For two numbers, Euclid's trick: replace the larger one by the rest that is left when dividing by the smaller one. The greatest common divisor stays the same, but the numbers shrink very fast. For many numbers: take them one after the other. And the smallest common multiple is a · b, divided by what both share.",
    recipe=dict(keep="The divisor and the multiple of all numbers so far.", start="The first number is both.", step="Take in the next number: gcd(divisor, x), and multiple / gcd(multiple, x) · x.",
                why="A number that divides a and b also divides the rest of a / b. So nothing gets lost when the larger one is replaced by the rest.", answer="Both numbers at the end."),
    time="O(n + log of the largest number) for the divisor, O(n log) for the multiple", space="O(1)", legend={"a": "the larger number", "now": "how far the smaller one reaches, or this number", "c": "the rest", "good": "included", "out": "done"},
    why=intro("Only the rest matters.",
              ("A strip 18 long, and tiles 12 long. Which is the longest tile that fits exactly into both 18 and 12?", tiles(18, 12)),
              ("The 12 fits once, and 6 is left. A tile that fits into 18 and into 12 must also fit into this rest. So the question becomes: 12 and 6. Much smaller!", tiles(18, 12, {(0, 0): "a", (1, 0): "now", (2, 0): "c"})),
              ("6 fits into 12 twice, and nothing is left. So 6 is the answer. For numbers up to a billion, that takes at most about 45 steps.", tiles(12, 6),
               ask("What is the greatest common divisor of 20 and 8?", 4, (2, "2 divides both, but 4 does as well."), (8, "20 / 8 leaves 4."))),
              label="The key insight"),
    notes={"cpp": "Divide first, then multiply: that way the numbers stay as small as possible. The largest result fits into 64 bits.", "java": "Divide first, then multiply: that way the numbers stay as small as possible. The largest result fits into 64 bits.", "python": "math.gcd and math.lcm do the same. Here you see how they work."},
    blocks={
        "start": text("Begin with the first number", "It divides itself, and it is a multiple of itself."),
        "divide": text("One step of Euclid", "The larger number is replaced by the rest."),
        "found": text("No rest", "Then the last divisor is the greatest one."),
        "divisor": text("The divisor of all so far", "Whatever divides all of them must divide the old divisor and the new number."),
        "multiple": text("The multiple of all so far", "What both share is counted only once."),
        "done": text("Both numbers", "All numbers are included."),
        "io": text("Read the input", "Reads the numbers."),
    },
    frames={"start>": lambda e: gcd_open(e) if not hasattr(e.b, "multiple") else MERGE, "start": gcd_start, "divide": gcd_divide, "found": lambda e: MERGE, "divisor>": gcd_task("divisor"), "divisor": gcd_divisor, "multiple>": gcd_task("multiple"), "multiple": gcd_multiple, "done": gcd_done},
    cases=[
        case("Example", "Three numbers, all of them even.", [4, 6, 8]),
        case("Several steps", "The rest gets smaller and smaller.", [21, 34]),
        case("Nothing in common", "The divisor is 1, and the multiple is the product.", [5, 9]),
        case("One number", "It is both answers.", [7]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Modular Exponentiation
# ═════════════════════════════════════════════════════════════════════════════

def powers(k, tones=None, fresh=None, **values):
    """k: the digit of exp that is looked at, counted from the right."""
    m = memory
    n = max(1, len(m["digits"]))
    colours = {(r, c): t for (r, c), t in (tones or {}).items()}
    return board(grid("p", [[*m["digits"], *[None] * (n - len(m["digits"]))], [*m["powers"], *[None] * (n - len(m["powers"]))], [*m["results"], *[None] * (n - len(m["results"]))]],
                      "one column for each binary digit of exp, the last digit first", cols=[2 ** c for c in range(n)], heads=["digit", "base^", "result"], tones=colours), **values)


def pow_start(e):
    v = e.a
    if hasattr(e.b, "result") or not hasattr(v, "result"):
        return MERGE
    memory.clear()
    digits = [int(c) for c in bin(v.exp)[2:][::-1]] if v.exp else []
    memory.update(digits=digits, powers=[v.base] if digits else [], results=[], k=0, exp=v.exp, first=e.b.base, mod=v.mod)
    if not v.exp:
        return f"{e.b.base} to the power of 0 is 1" + (f", and 1 modulo {v.mod} is 0." if v.mod == 1 else "."), powers(0, result=v.result)
    parts = [2 ** c for c, d in enumerate(digits) if d]
    return f"exp = {v.exp} is {bin(v.exp)[2:]} in binary, so {v.exp} = {' + '.join(map(str, parts[::-1]))}. We need base to the power of " + (f"{names(parts[::-1])}, all multiplied." if len(parts) > 1 else f"{parts[0]}, nothing else."), powers(0, {(0, c): "a" for c, d in enumerate(digits) if d}, result=v.result)


def pow_use(e):
    v, b = e.a, e.b
    k = memory["k"]
    memory["results"].append(v.result)
    if v.exp % 2 == 0:
        return f"The digit for {2 ** k} is a 0: this power is not needed. The result stays {v.result}.", powers(k, {(0, k): "out", (1, k): "out", (2, k): "now"}, result=v.result)
    return (f"The digit for {2 ** k} is a 1: multiply. {b.result} · {v.base} = {b.result * v.base}" + (f", modulo {v.mod} that is {v.result}." if b.result * v.base >= v.mod else "."), powers(k, {(0, k): "a", (1, k): "a", (2, k): "now"}, result=v.result),
            ask(f"The digit is a 1. The result so far is {b.result}, this power is {v.base}, and mod is {v.mod}. What is the new result?", v.result, ((b.result + v.base) % v.mod, "Powers are multiplied, not added."), (b.result, "The digit is a 1, so this power is needed.")) if k else None)


def pow_square(e):
    v, b = e.a, e.b
    if v.exp == 0 or v.exp == b.exp:
        if v.exp != b.exp:
            memory["k"] += 1
        return MERGE
    k = memory["k"] + 1
    memory["k"] = k
    memory["powers"].append(v.base)
    return f"The next power is the square of this one: {b.base} · {b.base} = {b.base * b.base}" + (f", modulo {v.mod} that is {v.base}" if b.base * b.base >= v.mod else "") + f". This is base to the power of {2 ** k}.", powers(k, {(1, k - 1): "a", (1, k): "now"}, result=v.result)


def pow_done(e):
    m = memory
    return f"All digits are used. {m['first']} to the power of {m['exp']}, modulo {m['mod']}, is {e.result}.", powers(0, {(2, len(m["results"]) - 1): "good"} if m["results"] else None, answer=e.result)


def ladder(shown, tones=None, **values):
    row = [3, 9, 81, 6561]
    return board(grid("p", row[:shown] + [None] * (4 - shown), "3 to the power of", cols=[1, 2, 4, 8], tones=tones), **values)


explain(
    "Modular Exponentiation", "board", "power",
    plain="What is the remainder when base^exp is divided by mod? exp can be as large as 10^18.",
    slow="Multiplying base exp times: 10^18 multiplications would take decades.",
    idea="Squaring doubles the exponent: base, base^2, base^4, base^8 … So 60 squarings lead to a power beyond 10^18. And any exponent is a sum of powers of two, its binary digits. Multiply exactly those powers whose digit is a 1.",
    recipe=dict(keep="The result so far, and the current power base^(2^k).", start="The result is 1, the power is base.", step="Last digit of exp a 1? Multiply. Then square the power and cut off the digit.",
                why="x^a · x^b = x^(a + b). So the exponents of the used powers add up to exp. And the remainder may be taken after every step, that does not change the result.", answer="The result when no digit is left."),
    time="O(log exp)", space="O(1)", legend={"now": "worked out now", "a": "read", "out": "not needed", "good": "the answer"},
    why=intro("Double instead of counting up.",
              ("3^8 step by step: 3 · 3 · 3 · 3 · 3 · 3 · 3 · 3, seven multiplications. But square 3 and you have 3^2. Square that, and you have 3^4.", ladder(2, {0: "a", 1: "now"})),
              ("Once more, and it is 3^8. Three squarings instead of seven multiplications. With 60 squarings you get beyond 3^(10^18).", ladder(4, {2: "a", 3: "now"})),
              ("And 3^13? 13 = 8 + 4 + 1, so 3^13 = 3^8 · 3^4 · 3^1. In binary, 13 is 1101: the 1s tell which powers to take.", ladder(4, {0: "a", 2: "a", 3: "a", 1: "out"}, exp="13 = 8 + 4 + 1"),
               ask("Which powers of 3 make up 3^10?", "3^8 and 3^2", ("3^8, 3^1 and 3^1", "Each power is used at most once."), ("3^5 and 3^5", "That is right, but there is no 3^5 in the list."))),
              label="The key insight"),
    notes={"cpp": "Both factors are below 10^9 + 7, so their product fits into 64 bits. That is why the remainder is taken after every multiplication.", "java": "Both factors are below 10^9 + 7, so their product fits into 64 bits. That is why the remainder is taken after every multiplication.", "python": "pow(base, exp, mod) does exactly this. Without the remainder in every step, the numbers would become gigantic."},
    blocks={
        "start": text("Result 1", "1 modulo mod, because for mod = 1 every remainder is 0."),
        "use": text("Is this power needed?", "Only if the last binary digit of exp is a 1."),
        "square": text("Square, next digit", "Squaring doubles the exponent. Dividing exp by 2 cuts off its last digit."),
        "done": text("No digit left", "All needed powers have been multiplied."),
        "io": text("Read the input", "Reads the three numbers."),
    },
    frames={"start": pow_start, "use": pow_use, "square": pow_square, "done": pow_done},
    cases=[
        case("Example", "2^10 is 1024, so 24 is left.", 2, 10, 1000),
        case("A larger exponent", "200 has eight binary digits.", 3, 200, 13),
        case("Exponent 0", "Anything to the power of 0 is 1. But modulo 1 everything is 0.", 5, 0, 1),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Fibonacci for Huge N
# ═════════════════════════════════════════════════════════════════════════════

def squares(left, right, tones=None, title="left: the result so far, right: the step matrix", **values):
    rows = [[*(left[r] if left else [None] * 2), NO, *(right[r] if right else [None] * 2)] for r in (0, 1)]
    return board(grid("m", rows, title, cols=["", "", "", "", ""], tones=tones), **values)


LEFT = {(r, c): "good" for r in (0, 1) for c in (0, 1)}
RIGHT = {(r, c + 3): "now" for r in (0, 1) for c in (0, 1)}


def fib_start(e):
    v = e.a
    if hasattr(e.b, "step") or not hasattr(v, "step"):
        return MERGE
    memory.clear()
    memory.update(k=0, done=0, n=v.n)
    if not v.n:
        return "No step is needed: F(0) = 0. It stands in the upper right corner of the result.", squares(v.result, v.step)
    parts = [2 ** k for k, d in enumerate(bin(v.n)[2:][::-1]) if d == "1"][::-1]
    return f"The step matrix leads from one Fibonacci number to the next. We need {plural(v.n, 'step')}, and {v.n} = {' + '.join(map(str, parts))}. So take the matrices for {names(parts)} steps, and multiply them." if len(parts) > 1 else f"The step matrix leads from one Fibonacci number to the next. We need {plural(v.n, 'step')}: that is a power of two, so one matrix is enough.", squares(v.result, v.step, steps_done=0)


def fib_use(e):
    v = e.a
    k = memory["k"]
    size = 2 ** k
    if v.n % 2 == 0:
        return f"The binary digit for {size} is a 0: the matrix for {plural(size, 'step')} is not needed.", squares(v.result, v.step, {(r, c + 3): "out" for r in (0, 1) for c in (0, 1)}, steps_done=memory["done"])
    memory["done"] += size
    d = memory["done"]
    x = v.result[0][1]
    return (f"The binary digit for {size} is a 1: multiply the result by this matrix. Now {plural(d, 'step')} {'is' if d == 1 else 'are'} done, and the upper right corner holds F({d}) = {x}.", squares(v.result, v.step, {**LEFT, (0, 1): "now"}, steps_done=d))


def fib_square(e):
    v, b = e.a, e.b
    if v.n == b.n:
        return MERGE
    memory["k"] += 1
    if v.n == 0:
        return MERGE
    size = 2 ** memory["k"]
    m = b.step
    x = m[0][0] * m[0][1] + m[0][1] * m[1][1]
    return (f"Multiply the step matrix by itself: {plural(size // 2, 'step')} and {size // 2} more are {size}. Upper right: {m[0][0]} · {m[0][1]} + {m[0][1]} · {m[1][1]} = {x}" + (f", modulo 1000000007 that is {v.step[0][1]}" if x >= MOD else "") + f", that is F({size}).", squares(v.result, v.step, RIGHT, steps_done=memory["done"]),
            ask(f"This matrix does {plural(size // 2, 'step')}. Multiplied by itself, how many does it do?", size, (size // 2 + 1, "It does all of its steps twice."), (size * size // 4, "The steps are added, not multiplied.")) if size not in (2, 4) else None)


def fib_done(e):
    n = memory["n"]
    return f"All binary digits of {n} are used: F({n}) = {e.result}.", squares(e.b.result, e.b.step, {(0, 1): "good"}, answer=e.result)


def pair(a, b, tones=None, **values):
    return board(grid("f", [0, 1, 1, 2, 3, 5, 8, 13], "the Fibonacci numbers", cols=range(8), tones=tones), grid("m", [[1, 1, NO, a[0], NO, b[0]], [1, 0, NO, a[1], NO, b[1]]], "the step matrix, a pair, and the next pair", cols=[""] * 6, tones={(0, 3): "a", (1, 3): "c", (0, 5): "now", (1, 5): "a"}), **values)


explain(
    "Fibonacci for Huge N", "board", "fibonacci",
    plain="0, 1, 1, 2, 3, 5, 8 … each number is the sum of the two before it. What is number n, if n can be 10^18?",
    slow="Adding step by step: 10^18 additions would take decades.",
    idea="One step from a pair of neighbours to the next can be written as a multiplication by a small table of four numbers, a matrix. And multiplications can be bundled: the matrix times itself does two steps at once, that one times itself does four, and so on. 60 of these are enough for 10^18.",
    recipe=dict(keep="The matrix for the steps done so far, and the matrix for 2^k steps.", start="No step done, and the matrix for one step.", step="Last binary digit of n a 1? Then use this matrix. Then multiply it by itself, for twice as many steps.",
                why="For matrices, too, the steps add up: the matrix for a steps times the matrix for b steps is the matrix for a + b steps.", answer="The upper right corner: F(n)."),
    time="O(log n)", space="O(1)", legend={"now": "worked out now", "good": "the result", "out": "not needed", "a": "F(n)", "c": "F(n - 1)"},
    why=intro("One step as a multiplication.",
              ("From the pair (3, 2) to the pair (5, 3): the new first number is 1 · 3 + 1 · 2 = 5, the new second one is 1 · 3 + 0 · 2 = 3. Both come from the table 1 1 / 1 0.", pair((3, 2), (5, 3), {3: "c", 4: "a", 5: "now"})),
              ("The same table leads from (5, 3) to (8, 5), and always on to the next pair. So n steps are n multiplications by the same table.", pair((5, 3), (8, 5), {4: "c", 5: "a", 6: "now"})),
              ("Now bundle them, as with powers: table · table does 2 steps, squared again 4, then 8 … After 60 squarings we are beyond 10^18 steps.", pair((8, 5), (13, 8), {5: "c", 6: "a", 7: "now"}),
               ask("How many squarings lead from 1 step to 1,000 steps or more?", 10, (500, "Each squaring doubles the number of steps."), (32, "2^10 is 1024 already."))),
              label="The key insight"),
    notes={"cpp": "Two products below 10^18 each, added: that still fits into 64 bits.", "java": "Two products below 10^18 each, added: that still fits into 64 bits.", "python": "Python's numbers may grow without limit, but the remainder keeps them small and fast."},
    blocks={
        "start": text("Nothing done yet", "The result is the matrix that changes nothing. step does one step."),
        "times": text("Multiply two matrices", "Row times column, four times, always with the remainder."),
        "use": text("Are these steps needed?", "Only if the last binary digit of n is a 1."),
        "square": text("Twice as many steps", "The matrix times itself. Then the next digit of n."),
        "done": text("Read off the answer", "After n steps, F(n) stands in the upper right corner."),
        "io": text("Read the input", "Reads n."),
    },
    frames={"start": fib_start, "times": lambda e: MERGE, "use": fib_use, "square": fib_square, "done": fib_done},
    cases=[
        case("Example", "10 = 8 + 2, so two of the four matrices are used.", 10),
        case("A larger one", "F(50) is beyond 10^9 + 7, so the remainder matters.", 50),
        case("The first one", "F(1) = 1.", 1),
        case("Zero", "F(0) = 0.", 0),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Binomial Coefficients Modulo a Prime
# ═════════════════════════════════════════════════════════════════════════════

FACT = [1, 1, 2, 6, 24, 120, 720, 5040]


def lists(v, done, undone, tones=None, **values):
    """done: how many factorials are there. undone: from which place on the inverses are there."""
    n = v.most + 1
    slots = memory["slots"]
    out = v.out
    return board(grid("f", [[FACT[i] if i < done else None for i in range(n)], [(f"1/{FACT[i]}" if FACT[i] > 1 else 1) if i >= undone else None for i in range(n)]], "fact: i! / undo: the number that takes it back, written as 1/i!", cols=range(n), heads=["fact", "undo"], tones=tones),
                 grid("out", [*out, *[None] * (slots - len(out))], "the answers"), **values)


def bin_start(e):
    v = e.a
    if hasattr(e.b, "out") or not hasattr(v, "out"):
        return MERGE
    memory.clear()
    memory["slots"] = len(v.queries)
    return f"The largest n is {v.most}. Prepare two lists up to there: the factorials 1 · 2 · 3 · … · i, and for each one the number that takes it back.", lists(v, 1, v.most + 1)


def bin_fact(e):
    v = e.a
    if not hasattr(v, "i") or memory.get("fact") == v.i:
        return MERGE
    memory["fact"] = v.i
    return f"{v.i}! = {v.i - 1}! · {v.i} = {FACT[v.i - 1]} · {v.i} = {FACT[v.i]}.", lists(v, v.i + 1, v.most + 1, {(0, v.i): "now", (0, v.i - 1): "a"})


def bin_inverse(e):
    v = e.a
    f = FACT[v.most]
    x = v.undo[v.most]
    if v.most < 2:
        return "The factorials are all 1, and so are the numbers that take them back.", lists(v, v.most + 1, 0, {(1, v.most): "now"})
    return (f"Modulo a prime there are no fractions. But there is a whole number that takes {f} back: {x}, for {f} · {x} leaves the remainder 1. It is {f} to the power of mod - 2, says Fermat's little theorem. We write 1/{f} for it.", lists(v, v.most + 1, v.most, {(0, v.most): "a", (1, v.most): "now"}),
            ask(f"Dividing by {f} is not possible with remainders. What do we do instead?", f"multiply by the number that takes {f} back", ("divide the remainder", "8 / 2 is 4, but modulo 5 the 8 has become a 3."), ("subtract " + str(f), "Subtracting does not take back a multiplication.")))


def bin_back(e):
    v = e.a
    if not hasattr(v, "i") or memory.get("back") == v.i or v.most == 0:
        return MERGE
    memory["back"] = v.i
    i = v.i
    a, b = FACT[i], FACT[i - 1]
    return f"1/{i - 1}! is {i} · 1/{i}!: {i} · {f'1/{a}' if a > 1 else 1} = {f'1/{b}' if b > 1 else 1}." + (" So one expensive power is enough for the whole list." if i == v.most else ""), lists(v, v.most + 1, i - 1, {(1, i): "a", (1, i - 1): "now"})


def bin_query(e):
    v = e.a
    if len(v.out) == len(e.b.out):
        return MERGE
    n, k, x = v.n, v.k, v.out[-1]
    if k > n:
        return f"{k} out of {n}? You cannot choose more than there are: 0.", lists(v, v.most + 1, 0)
    if k == 0:
        return f"0 out of {n}: there is exactly one way, taking nothing. The formula says the same: 1.", lists(v, v.most + 1, 0, {(0, n): "a", (1, 0): "c"})
    return (f"{k} out of {n}: n! / (k! · (n - k)!) = {FACT[n]} · 1/{FACT[k]} · {f'1/{FACT[n - k]}' if n - k > 1 else 1} = {x}. Three looks into the lists, two multiplications.", lists(v, v.most + 1, 0, {(0, n): "a", (1, k): "c", (1, n - k): "c"}),
            ask(f"{n}! = {FACT[n]}, {k}! = {FACT[k]}, {n - k}! = {FACT[n - k]}. In how many ways can {k} be chosen from {n}?", x, (FACT[n] // FACT[n - k], "The order in which they are chosen does not count."), (n * k, "Choosing is not multiplying n and k.")) if k < n and k > 1 else None)


def bin_done(e):
    v = e.b
    return "Every question took only a few steps, no matter how large n is.", lists(v, v.most + 1, 0, None, answer=" ".join(map(str, e.result)))


def pick(word, tones, **values):
    return board(grid("w", list(word), "five things, two of them chosen", tones=tones), **values)


explain(
    "Binomial Coefficients Modulo a Prime", "board", "choose",
    plain="In how many ways can you choose k things out of n? Very many questions, and the answers modulo 1,000,000,007.",
    slow="Multiplying up to a million numbers anew for each of 100,000 questions: 100 billion steps.",
    idea="The formula is n! / (k! · (n - k)!). Prepare all factorials once. Dividing is not possible with remainders, but every number has a partner that takes it back: x times its partner leaves the remainder 1. So multiply by the partner instead.",
    recipe=dict(keep="fact[i] = i!, and undo[i], which takes i! back.", start="fact[0] = 1.", step="fact forwards, one multiplication each. One power for the last undo, then backwards.",
                why="1/(i - 1)! = i · 1/i!. So each partner follows from the one after it with a single multiplication.", answer="fact[n] · undo[k] · undo[n - k]."),
    time="O(largest n) to prepare, O(1) for each question", space="O(largest n)", legend={"now": "worked out now", "a": "read", "c": "takes it back", "good": "chosen"},
    why=intro("Count the orders, then take them back.",
              ("Choose 2 out of 5. First count all orders of 5 things: 5! = 120. The first two in each order are the chosen ones.", pick("ABCDE", {0: "good", 1: "good"}, orders="5! = 120")),
              ("But BA CDE is the same choice as AB CDE, and AB EDC as well. Each choice was counted 2! · 3! = 12 times. So 120 / 12 = 10.", pick("BAEDC", {0: "good", 1: "good"}, choices="120 / (2 · 6) = 10"),
               ask("Choose 3 out of 4. 4! = 24, 3! = 6, 1! = 1. How many ways?", 4, (24, "The orders have to be taken back."), (18, "Divide by 6, do not subtract."))),
              ("The problem: the numbers become gigantic, so we keep only remainders modulo a prime. And remainders cannot be divided. Instead of dividing by 12, multiply by the number that takes 12 back.", pick("ABCDE", {}, taking_back="12 · x leaves the remainder 1")),
              label="The key insight"),
    notes={"cpp": "After each multiplication the remainder is taken, so everything fits into 64 bits.", "java": "After each multiplication the remainder is taken, so everything fits into 64 bits.", "python": "pow(x, MOD - 2, MOD) is fast: about 30 squarings."},
    blocks={
        "start": text("How far?", "Up to the largest n of all questions."),
        "factorials": text("All factorials", "Each one is the one before, times i."),
        "power": text("A fast power", "By squaring, in about 30 steps."),
        "inverse": text("The last partner", "x^(mod - 2) takes x back, if mod is prime (Fermat's little theorem)."),
        "backwards": text("All other partners", "From the last to the first, one multiplication each.", None, "A power for each of them would take 30 times as long."),
        "query": text("A question", "Three looks and two multiplications. More than n cannot be chosen from n."),
        "done": text("All answers", "One for each question."),
        "io": text("Read the input", "Reads the questions."),
    },
    frames={"start": bin_start, "factorials": bin_fact, "power": lambda e: MERGE, "inverse": bin_inverse, "backwards": bin_back, "query": bin_query, "done": bin_done},
    cases=[
        case("Example", "2 out of 5, nothing at all, and more than there are.", [(5, 2), (4, 0), (3, 4)]),
        case("The same from both sides", "Choosing 2 out of 6 is the same as leaving out 4.", [(6, 2), (6, 4), (6, 6)]),
        case("Nothing to choose from", "0 out of 0: one way.", [(0, 0)]),
    ])
