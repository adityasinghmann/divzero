"""Dynamic programming, greedy, intervals, bits, maths, strings, range queries, sorting, design."""
import bisect
import heapq
import math
from collections import Counter, OrderedDict, defaultdict, deque
from functools import cmp_to_key, lru_cache
from itertools import accumulate, combinations, permutations, product
import re

from core import *

E, M, H = "EASY", "MEDIUM", "HARD"
N5 = "1 ≤ n ≤ 100000"
INF = float("inf")
MOD = 10 ** 9 + 7


def subseqs(s):
    return (c for k in range(len(s) + 1) for c in combinations(s, k))


# ═════════════════════════════════════════════════════════════════════════════
topic("Dynamic Programming")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Linear DP (Fibonacci Style)")


def fib_like(n):
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


P("Climbing Stairs", E,
  "A staircase has n steps and you climb 1 or 2 steps at a time. Count the different ways to reach the "
  "top.",
  "n:i", "The number of ways.", "1 ≤ n ≤ 80 (the answer fits in a 64-bit integer)", fib_like,
  [((2,), "2"), ((3,), "3")], edge=[(1,), (4,), (10,), (45,), (80,)])


def rob(a):
    x = y = 0
    for v in a:
        x, y = y, max(y, x + v)
    return y


P("House Robber", M,
  "The houses on a street hold the given amounts of money. Taking money from two neighbouring houses "
  "sets off an alarm. Find the largest total you can take without an alarm.",
  "money:A", "The largest total.", N5 + "\n0 ≤ money[i] ≤ 10000", rob,
  [(([1, 2, 3, 1],), "4"), (([2, 7, 9, 3, 1],), "12")], lambda r, n: (arr(r, n, 0, 40),),
  sizes=(1, 3, 5, 8, 12, 60, 700),
  brute=lambda a: max(sum(a[i] for i in c) for c in subseqs(range(len(a))) if all(q - p > 1 for p, q in zip(c, c[1:]))))


def decode_ways(s):
    a, b = 0, 1
    for i, c in enumerate(s):
        a, b = b, (b if c != "0" else 0) + (a if i and "10" <= s[i - 1:i + 1] <= "26" else 0)
    return b


P("Decode Ways", M,
  "A message was encoded with A = 1, B = 2, ..., Z = 26 and written without separators. Count the ways "
  "to read the digits back into letters. A code never starts with 0, so 06 is not valid.",
  "digits:s", "The number of ways (0 if there is none).",
  "1 ≤ |digits| ≤ 80 (the answer fits in a 64-bit integer)", decode_ways,
  [(("12",), "2"), (("226",), "3"), (("06",), "0")], lambda r, n: (word(r, n, "11223056"),),
  sizes=(1, 2, 3, 5, 8, 12, 30, 80), edge=[("10",), ("2101",), ("1" * 80,), ("30",)],
  brute=lambda s: sum(all(p and p[0] != "0" and int(p) < 27 for p in cut(s, c))
                      for c in subseqs(range(1, len(s)))) if len(s) < 13 else decode_ways(s))


def cut(s, at):
    return [s[i:j] for i, j in zip((0,) + tuple(at), tuple(at) + (len(s),))]


def word_break(s, ws):
    ok = [True] + [False] * len(s)
    for i in range(1, len(s) + 1):
        ok[i] = any(ok[i - len(w)] and s.startswith(w, i - len(w)) for w in ws if len(w) <= i)
    return ok[-1]


P("Word Break", M,
  "Decide whether s can be cut into pieces that all appear in the dictionary. A dictionary word may be "
  "used any number of times.",
  "s:s dictionary:W", "true or false.",
  "1 ≤ |s| ≤ 1000\n1 ≤ words ≤ 1000, all different\n1 ≤ word length ≤ 20\nLowercase letters", word_break,
  [(("leetcode", ["leet", "code"]), "true"), (("catsandog", ["cats", "dog", "sand", "and", "cat"]), "false")],
  lambda r, n: (lambda ws: ("".join(r.choice(ws) for _ in range(max(1, n // 3))) + r.choice(["", "", "c"]), ws))(
      sorted({word(r, r.randint(1, 4), "abc") for _ in range(4)} - {"c"}) or ["a"]),
  edge=[("a" * 200 + "b", ["a", "aa", "aaa", "aaaa"])],
  brute=lambda s, ws: bool(re.fullmatch("(?:" + "|".join(ws) + ")+", s)) if len(s) < 20 else word_break(s, ws))


def max_prod(a):
    best = lo = hi = a[0]
    for x in a[1:]:
        c = (x, lo * x, hi * x)
        lo, hi = min(c), max(c)
        best = max(best, hi)
    return best


P("Maximum Product Subarray", M,
  "Find the largest product of a contiguous, non-empty subarray of nums.",
  "nums:A", "The largest product.", N5 + "\n|nums[i]| ≤ 10\nThe product of any subarray fits in a 32-bit integer",
  max_prod, [(([2, 3, -2, 4],), "6"), (([-2, 0, -1],), "0"), (([-2, 3, -4],), "24")],
  lambda r, n: ([r.choice([2, -2, 3, 0, -1]) if i % max(1, n // 12) == 0 else r.choice([1, -1, 1]) for i in range(n)],),
  brute=lambda a: max(math.prod(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1)))

pattern("0/1 Knapsack")


def knap(cap, items):
    d = [0] * (cap + 1)
    for w, v in items:
        for c in range(cap, w - 1, -1):
            d[c] = max(d[c], d[c - w] + v)
    return d[cap]


P("0/1 Knapsack", M,
  "Each item has a weight and a value and can be taken at most once. Find the largest total value whose "
  "total weight does not exceed the capacity.",
  "capacity:i items:E", "The largest total value.",
  "1 ≤ capacity ≤ 10000\n1 ≤ items ≤ 200\n1 ≤ weight ≤ 10000\n1 ≤ value ≤ 10^6", knap,
  [((4, [(4, 1), (5, 2), (1, 3)]), "3"), ((50, [(10, 60), (20, 100), (30, 120)]), "220")],
  lambda r, n: (r.randint(1, 8 * n + 5), [(r.randint(1, 20), r.randint(1, 60)) for _ in range(n)]),
  sizes=(1, 3, 5, 8, 12, 60, 150), hint="items=weight value",
  brute=lambda cap, it: max(sum(v for _, v in c) for c in subseqs(it) if sum(w for w, _ in c) <= cap))


def can_split(a):
    bits = 1
    for x in a:
        bits |= bits << x
    return sum(a) % 2 == 0 and bool(bits >> sum(a) // 2 & 1)


P("Partition Equal Subset Sum", M,
  "Decide whether nums can be divided into two groups with equal sums, using every element.",
  "nums:A", "true or false.", "1 ≤ n ≤ 200\n1 ≤ nums[i] ≤ 100", can_split,
  [(([1, 5, 11, 5],), "true"), (([1, 2, 3, 5],), "false")], lambda r, n: (arr(r, n, 1, r.choice([9, 40])),),
  sizes=(1, 2, 3, 4, 5, 8, 12, 60, 200), edge=[([100] * 3 + [99] * 2,), ([2] * 5,)],
  brute=lambda a: any(2 * sum(c) == sum(a) for c in subseqs(a)))


def target_ways(a, t):
    d = Counter({0: 1})
    for x in a:
        e = Counter()
        for s, c in d.items():
            e[s + x] += c
            e[s - x] += c
        d = e
    return d[t]


P("Target Sum", M,
  "Put a plus or a minus sign in front of every element of nums. Count the sign choices for which the "
  "result equals target.",
  "nums:A target:i", "The number of choices.",
  "1 ≤ n ≤ 30\n0 ≤ nums[i] ≤ 100\n|target| ≤ 3000", target_ways,
  [(([1, 1, 1, 1, 1], 3), "5"), (([1], 1), "1")],
  lambda r, n: (arr(r, n, 0, 6), r.randint(-6, 6)), sizes=(1, 3, 5, 8, 12, 24, 30), edge=[([0, 0, 1], 1), ([5], 9)],
  brute=lambda a, t: sum(sum(x * s for x, s in zip(a, ss)) == t for ss in product((1, -1), repeat=len(a)))
  if len(a) < 13 else target_ways(a, t))

pattern("Unbounded Knapsack")


def coins_min(c, t):
    d = [0] + [INF] * t
    for i in range(1, t + 1):
        d[i] = min((d[i - x] + 1 for x in c if x <= i), default=INF)
    return d[t] if d[t] < INF else -1


P("Coin Change", M,
  "Pay exactly amount with coins of the given values, using as few coins as possible. Every value is "
  "available without limit.",
  "coins:A amount:i", "The smallest number of coins, or -1 if it is impossible.",
  "1 ≤ n ≤ 12\n1 ≤ coins[i] ≤ 10^6, all different\n0 ≤ amount ≤ 10000", coins_min,
  [(([1, 2, 5], 11), "3"), (([2], 3), "-1"), (([1], 0), "0")],
  lambda r, n: (dis(r, min(n, 12), 2, 30), r.randint(1, 30 + 12 * n)), edge=[([186, 419, 83, 408], 6249)])


def coins_ways(t, c):
    d = [1] + [0] * t
    for x in c:
        for i in range(x, t + 1):
            d[i] += d[i - x]
    return d[t]


P("Coin Change II", M,
  "Count the different combinations of coins that add up to amount. Every value is available without "
  "limit, and the order of the coins does not matter.",
  "amount:i coins:A", "The number of combinations.",
  "0 ≤ amount ≤ 5000\n1 ≤ n ≤ 50\n1 ≤ coins[i] ≤ 5000, all different\nThe answer fits in a 32-bit integer", coins_ways,
  [((5, [1, 2, 5]), "4"), ((3, [2]), "0")],
  lambda r, n: (r.randint(1, 60), dis(r, min(n, 9), 1, 25)), edge=[(0, [7]), (500, [1, 2, 5])])

pattern("Longest Increasing Subsequence")


def lis(a):
    t = []
    for x in a:
        i = bisect.bisect_left(t, x)
        t[i:i + 1] = [x]
    return len(t)


P("Longest Increasing Subsequence", M,
  "Find the length of the longest strictly increasing subsequence of nums (elements kept in order, not "
  "necessarily adjacent). Aim for O(n log n) time.",
  "nums:A", "The length.", N5 + "\n|nums[i]| ≤ 10^9", lis,
  [(([10, 9, 2, 5, 3, 7, 101, 18],), "4"), (([7, 7, 7],), "1")], lambda r, n: (arr(r, n, 0, 2 * n),),
  sizes=(1, 3, 5, 8, 11, 60, 700), big=[(Rep([], list(range(300, 0, -1)), 333),)],
  brute=lambda a: max(len(c) for c in subseqs(a) if all(p < q for p, q in zip(c, c[1:]))))


def dolls(es):
    return lis([h for _, h in sorted(es, key=lambda e: (e[0], -e[1]))])


P("Russian Doll Envelopes", H,
  "An envelope fits into another when both its width and its height are strictly smaller. Envelopes "
  "cannot be turned. Find how many can be placed one inside another.",
  "envelopes:E", "The largest number of nested envelopes.", "1 ≤ envelopes ≤ 100000\n1 ≤ width, height ≤ 100000", dolls,
  [(([(5, 4), (6, 4), (6, 7), (2, 3)],), "3"), (([(1, 1), (1, 1)],), "1")],
  lambda r, n: ([(r.randint(1, n + 2), r.randint(1, n + 2)) for _ in range(n)],), sizes=(1, 3, 5, 8, 11, 60, 700),
  hint="envelopes=width height",
  brute=lambda es: max(len(c) for c in subseqs(sorted(es)) if all(p[0] < q[0] and p[1] < q[1] for p, q in zip(c, c[1:]))))

pattern("Grid DP")


def paths(g):
    d = [0] * len(g[0])
    d[0] = 1
    for row in g:
        for j, x in enumerate(row):
            d[j] = 0 if x else d[j] + (d[j - 1] if j else 0)
    return d[-1]


P("Unique Paths with Obstacles", M,
  "A robot moves from the top-left to the bottom-right cell, going only right or down. Cells with value "
  "1 are blocked. Count its possible paths.",
  "grid:G", "The number of paths.", "1 ≤ rows, columns ≤ 30\nThe answer fits in a 64-bit integer", paths,
  [(([[0, 0, 0], [0, 1, 0], [0, 0, 0]],), "2"), (([[0, 1], [1, 0]],), "0")],
  lambda r, n: (grid(r, side(n, 20), side(n, 20), [0] * 7 + [1]),), edge=[([[1]],), ([[0]],)])


def min_path(g):
    d = [0] + [INF] * (len(g[0]) - 1)
    for row in g:
        for j, x in enumerate(row):
            d[j] = x + (min(d[j], d[j - 1]) if j else d[j])
    return d[-1]


P("Minimum Path Sum", M,
  "Move from the top-left to the bottom-right cell, going only right or down. Find the smallest possible "
  "sum of the visited cells.",
  "grid:G", "The smallest sum.", "1 ≤ rows, columns ≤ 300\n0 ≤ grid[i][j] ≤ 1000", min_path,
  [(([[1, 3, 1], [1, 5, 1], [4, 2, 1]],), "7"), (([[1, 2, 3], [4, 5, 6]],), "12")],
  lambda r, n: (grid(r, side(n), side(n) + 1, range(30)),))


def max_square(g):
    best, prev = 0, [0] * (len(g[0]) + 1)
    for row in g:
        cur = [0]
        for j, c in enumerate(row):
            cur.append(1 + min(prev[j], prev[j + 1], cur[j]) if c == "1" else 0)
        best, prev = max(best, *cur), cur
    return best * best


P("Maximal Square", M,
  "Find the area of the largest square made only of 1s.",
  "matrix:C", "The area (0 if there is no 1).", "1 ≤ rows, columns ≤ 300", max_square,
  [((["10100", "10111", "11111", "10010"],), "4"), ((["0"],), "0")],
  lambda r, n: (["".join(x) for x in grid(r, side(n), side(n), "01111")],),
  brute=lambda g: max(k * k for k in range(len(g) + 1) for i in range(len(g) - k + 1) for j in range(len(g[0]) - k + 1)
                      if all(g[i + a][j + b] == "1" for a in range(k) for b in range(k))))

pattern("Two-String DP")


def lcs(a, b):
    d = [0] * (len(b) + 1)
    for x in a:
        prev = 0
        for j, y in enumerate(b):
            prev, d[j + 1] = d[j + 1], prev + 1 if x == y else max(d[j + 1], d[j])
    return d[-1]


P("Longest Common Subsequence", M,
  "Find the length of the longest string that can be obtained from both a and b by deleting characters.",
  "a:s b:s", "The length (0 if they share no character).", "1 ≤ |a|, |b| ≤ 1000\nLowercase letters", lcs,
  [(("abcde", "ace"), "3"), (("abc", "def"), "0")], lambda r, n: (word(r, n, "abcd"), word(r, r.randint(1, n), "abcd")),
  sizes=(1, 3, 5, 8, 11, 60, 700), brute=lambda a, b: max(map(len, set(subseqs(a)) & set(subseqs(b)))))


def edit(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return d[-1]


P("Edit Distance", M,
  "Turn a into b using as few operations as possible. One operation inserts, deletes or replaces a "
  "single character.",
  "a:s b:s", "The smallest number of operations.", "1 ≤ |a|, |b| ≤ 1000\nLowercase letters", edit,
  [(("horse", "ros"), "3"), (("intention", "execution"), "5")],
  lambda r, n: (word(r, n), word(r, r.randint(1, n))),
  brute=lambda a, b: edit_rec(a, b))


@lru_cache(None)
def edit_rec(a, b):
    if not a or not b:
        return len(a) + len(b)
    if a[0] == b[0]:
        return edit_rec(a[1:], b[1:])
    return 1 + min(edit_rec(a[1:], b), edit_rec(a, b[1:]), edit_rec(a[1:], b[1:]))


def distinct_sub(s, t):
    d = [1] + [0] * len(t)
    for c in s:
        for j in range(len(t), 0, -1):
            if t[j - 1] == c:
                d[j] += d[j - 1]
    return d[-1]


P("Distinct Subsequences", H,
  "Count the ways to choose positions of s, in increasing order, whose characters spell t.",
  "s:s t:s", "The number of ways modulo 1000000007.", "1 ≤ |s|, |t| ≤ 1000\nEnglish letters",
  lambda s, t: distinct_sub(s, t) % MOD,
  [(("rabbbit", "rabbit"), "3"), (("babgbag", "bag"), "5")],
  lambda r, n: (word(r, n), word(r, r.randint(1, max(1, n // 3)))), sizes=(1, 3, 5, 8, 12, 60, 500),
  brute=lambda s, t: sum("".join(c) == t for c in combinations(s, len(t))) if len(s) < 13 else distinct_sub(s, t) % MOD)


def regex(s, p):
    @lru_cache(None)
    def go(i, j):
        if j == len(p):
            return i == len(s)
        hit = i < len(s) and p[j] in (s[i], ".")
        if p[j + 1:j + 2] == "*":
            return go(i, j + 2) or hit and go(i + 1, j)
        return hit and go(i + 1, j + 1)
    return go(0, 0)


def gen_regex(r, n):
    p, s = "", ""
    for _ in range(max(1, n // 2)):
        c = r.choice("ab.")
        if r.random() < .5:
            p += c + "*"
            s += "".join(r.choice("ab") if c == "." else c for _ in range(r.randint(0, 3)))
        else:
            p += c
            s += r.choice("ab") if c == "." else c
    return (s or "a") + (r.choice("ab") if r.random() < .3 else ""), p


P("Regular Expression Matching", H,
  "Decide whether pattern matches the whole of s. In the pattern, a dot matches any one character, and a "
  "star means zero or more copies of the element right before it.",
  "s:s pattern:s", "true or false.",
  "1 ≤ |s| ≤ 100\n1 ≤ |pattern| ≤ 100\nLowercase letters in s; a star always follows a letter or a dot", regex,
  [(("aa", "a"), "false"), (("aa", "a*"), "true"), (("aab", "c*a*b"), "true")], gen_regex,
  sizes=(1, 3, 5, 8, 15, 30, 40), brute=lambda s, p: bool(re.fullmatch(p, s)) if len(s) < 20 else regex(s, p))

pattern("Palindrome DP & Expand Around Center")


def longest_pal(s):
    best = ""
    for c in range(2 * len(s) - 1):
        i, j = c // 2, (c + 1) // 2
        while i >= 0 and j < len(s) and s[i] == s[j]:
            i -= 1
            j += 1
        if j - i - 1 > len(best):
            best = s[i + 1:j]
    return best


P("Longest Palindromic Substring", M,
  "Find the longest contiguous part of s that reads the same in both directions. If several are equally "
  "long, print the leftmost.",
  "s:s", "The palindrome.", "1 ≤ |s| ≤ 1000\nLetters and digits", longest_pal,
  [(("babad",), "bab"), (("cbbd",), "bb")], lambda r, n: (word(r, n, "ab" if n % 2 else "abc"),),
  edge=[("a" * 1000,)], sizes=(1, 3, 5, 8, 15, 40, 700),
  brute=lambda s: max((s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s[i:j] == s[i:j][::-1]), key=len))

P("Longest Palindromic Subsequence", M,
  "Delete any characters of s so that what remains is a palindrome. Find the largest possible remaining "
  "length.",
  "s:s", "The length.", "1 ≤ |s| ≤ 1000\nLowercase letters", lambda s: lcs(s, s[::-1]),
  [(("bbbab",), "4"), (("cbbd",), "2")], lambda r, n: (word(r, n, "abcd"),), sizes=(1, 3, 5, 8, 12, 60, 700),
  brute=lambda s: max(len(c) for c in subseqs(s) if c == c[::-1]))

pattern("Interval DP")


def balloons(a):
    a = [1] + a + [1]
    n = len(a)
    d = [[0] * n for _ in range(n)]
    for w in range(2, n):
        for i in range(n - w):
            j = i + w
            d[i][j] = max(d[i][k] + d[k][j] + a[i] * a[k] * a[j] for k in range(i + 1, j))
    return d[0][-1]


def burst(a):
    return max((a[i] * (a[i - 1] if i else 1) * (a[i + 1] if i + 1 < len(a) else 1) + burst(a[:i] + a[i + 1:])
                for i in range(len(a))), default=0)


P("Burst Balloons", H,
  "Balloons in a row carry numbers. Bursting one earns its number times the numbers of its current left "
  "and right neighbours (a missing neighbour counts as 1), and then the neighbours become adjacent. Find "
  "the most you can earn by bursting all of them.",
  "nums:A", "The largest total.", "1 ≤ n ≤ 200\n0 ≤ nums[i] ≤ 100", balloons,
  [(([3, 1, 5, 8],), "167"), (([1, 5],), "10")], lambda r, n: (arr(r, n, 0, 20),), sizes=(1, 3, 5, 6, 7, 40, 100),
  brute=burst)


def mcm(p):
    n = len(p)
    d = [[0] * n for _ in range(n)]
    for w in range(2, n):
        for i in range(n - w):
            j = i + w
            d[i][j] = min(d[i][k] + d[k][j] + p[i] * p[k] * p[j] for k in range(i + 1, j))
    return d[0][-1]


def mcm_brute(p):
    if len(p) <= 2:
        return 0
    return min(p[i - 1] * p[i] * p[i + 1] + mcm_brute(p[:i] + p[i + 1:]) for i in range(1, len(p) - 1))


P("Matrix Chain Multiplication", H,
  "Matrix i has size dims[i] × dims[i+1]. Multiplying an a × b matrix by a b × c matrix costs a·b·c. Choose "
  "the order of multiplications so that the total cost of multiplying the whole chain is smallest.",
  "dims:A", "The smallest cost.", "2 ≤ length of dims ≤ 200\n1 ≤ dims[i] ≤ 200", mcm,
  [(([40, 20, 30, 10, 30],), "26000"), (([10, 20],), "0")], lambda r, n: (arr(r, n + 1, 1, 50),),
  sizes=(1, 3, 5, 6, 7, 40, 100), brute=mcm_brute)

pattern("State Machine DP")


def cooldown(p):
    hold, sold, rest = -INF, -INF, 0
    for x in p:
        hold, sold, rest = max(hold, rest - x), hold + x, max(rest, sold)
    return max(sold, rest)


def trades_brute(p, k=99, gap=0):
    def go(i, k):
        if i >= len(p) or not k:
            return 0
        return max([go(i + 1, k)] + [p[j] - p[i] + go(j + 1 + gap, k - 1) for j in range(i + 1, len(p)) if p[j] > p[i]])
    return go(0, k)


P("Stock Trading with Cooldown", M,
  "Prices are given for consecutive days. You may trade as often as you like but hold at most one share, "
  "and after selling you cannot buy on the next day. Find the largest total profit.",
  "prices:A", "The largest profit (0 if no trade pays off).", N5 + "\n0 ≤ prices[i] ≤ 1000", cooldown,
  [(([1, 2, 3, 0, 2],), "3"), (([1],), "0")], lambda r, n: (arr(r, n, 0, 30),), sizes=(1, 3, 5, 8, 11, 60, 700),
  brute=lambda p: trades_brute(p, gap=1))


def stock_k(k, p):
    buy, sell = [-INF] * (k + 1), [0] * (k + 1)
    for x in p:
        for i in range(1, k + 1):
            buy[i] = max(buy[i], sell[i - 1] - x)
            sell[i] = max(sell[i], buy[i] + x)
    return sell[k]


P("Stock Trading with K Transactions", H,
  "Prices are given for consecutive days. You may complete at most k transactions (a buy followed by a "
  "sell) and hold at most one share. Find the largest total profit.",
  "k:i prices:A", "The largest profit.", "1 ≤ k ≤ 100\n1 ≤ n ≤ 1000\n0 ≤ prices[i] ≤ 1000", stock_k,
  [((2, [2, 4, 1]), "2"), ((2, [3, 2, 6, 5, 0, 3]), "7")], lambda r, n: (r.randint(1, 5), arr(r, n, 0, 30)),
  sizes=(1, 3, 5, 8, 10, 60, 700), brute=lambda k, p: trades_brute(p, k))

pattern("Bitmask DP")


def tsp(g):
    n = len(g)
    d = {(1, 0): 0}
    for mask in range(1, 1 << n, 2):
        for i in range(n):
            c = d.get((mask, i))
            if c is not None:
                for j in range(n):
                    if not mask >> j & 1:
                        k = (mask | 1 << j, j)
                        d[k] = min(d.get(k, INF), c + g[i][j])
    return min(d.get(((1 << n) - 1, i), INF) + g[i][0] for i in range(n))


P("Travelling Salesman", H,
  "The matrix gives the cost of travelling from city i to city j (it may differ from j to i). Start at "
  "the first city, visit every other city exactly once and return. Find the smallest total cost.",
  "cost:G", "The smallest total cost.", "2 ≤ cities ≤ 15\n1 ≤ cost[i][j] ≤ 10^6 for i ≠ j; cost[i][i] = 0", tsp,
  [(([[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]],), "80")],
  lambda r, n: ([[0 if i == j else r.randint(1, 60) for j in range(n)] for i in range(n)],), sizes=(2, 3, 4, 5, 7, 11, 13),
  brute=lambda g: min(sum(g[a][b] for a, b in zip((0,) + p, p + (0,))) for p in permutations(range(1, len(g)))) if len(g) < 9 else tsp(g))

pattern("Tree DP")


def rob3(tokens):
    def go(x):
        if not x:
            return 0, 0
        a, b = go(x.l), go(x.r)
        return x.v + a[1] + b[1], max(a) + max(b)
    return max(go(build(tokens)))


def rob3_brute(tokens):
    ns = list(nodes(build(tokens)))
    return max(sum(x.v for x in c) for c in subseqs(ns) if not any(y in c for x in c for y in (x.l, x.r) if y))


P("House Robber III", M,
  "Each node of a binary tree is a house with an amount of money. Taking money from two directly linked "
  "houses sets off an alarm. Find the largest total you can take without an alarm.",
  "root:T", "The largest total.", "1 ≤ nodes ≤ 10000\n0 ≤ values ≤ 10000", rob3,
  [(([3, 2, 3, None, 3, None, 1],), "7"), (([3, 4, 5, 1, 3, None, 1],), "9")],
  lambda r, n: (tree(r, n, 0, 20),), sizes=(1, 3, 5, 8, 11, 60, 700), brute=rob3_brute)

pattern("Digit DP")


def digit_sum_count(n, s):
    @lru_cache(None)
    def go(i, left, tight):
        if left < 0:
            return 0
        if i == len(ds):
            return left == 0
        top = ds[i] if tight else 9
        return sum(go(i + 1, left - d, tight and d == top) for d in range(top + 1))
    ds = list(map(int, str(n)))
    return go(0, s, True) - (s == 0)


P("Count Numbers with a Given Digit Sum", H,
  "Count the integers from 1 to n whose decimal digits add up to exactly s.",
  "n:i s:i", "The count.", "1 ≤ n ≤ 10^18\n1 ≤ s ≤ 162", digit_sum_count,
  [((20, 2), "3"), ((100, 1), "3")],
  lambda r, n: (r.randint(1, 10 ** n), r.randint(1, 5 * n)), sizes=(1, 2, 3, 4, 9, 14, 18), edge=[(10 ** 18, 81), (9, 10)],
  brute=lambda n, s: sum(sum(map(int, str(x))) == s for x in range(1, n + 1)) if n < 20000 else digit_sum_count(n, s))

pattern("Game Theory (Minimax)")


def predict(a):
    d = a[:]
    for w in range(1, len(a)):
        d = [max(a[i] - d[i + 1], a[i + w] - d[i]) for i in range(len(a) - w)]
    return d[0] >= 0


def predict_brute(a):
    def go(b):
        return max(b[0] - go(b[1:]), b[-1] - go(b[:-1])) if b else 0
    return go(a) >= 0


P("Predict the Winner", M,
  "Two players take turns removing a number from either end of nums and adding it to their own score. "
  "Both play perfectly. Decide whether the first player can finish with a score at least as high as the "
  "second.",
  "nums:A", "true or false.", "1 ≤ n ≤ 500\n0 ≤ nums[i] ≤ 10^6", predict,
  [(([1, 5, 2],), "false"), (([1, 5, 233, 7],), "true")], lambda r, n: (arr(r, n, 0, 20),),
  sizes=(1, 3, 5, 7, 9, 11, 61, 399), brute=predict_brute)

# ═════════════════════════════════════════════════════════════════════════════
topic("Greedy")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Running Best")


def stock1(p):
    lo, best = INF, 0
    for x in p:
        lo = min(lo, x)
        best = max(best, x - lo)
    return best


P("Best Time to Buy and Sell Stock", E,
  "Prices are given for consecutive days. Buy one share on one day and sell it on a later day. Find the "
  "largest profit, or 0 if no trade pays off.",
  "prices:A", "The largest profit.", N5 + "\n0 ≤ prices[i] ≤ 10^6", stock1,
  [(([7, 1, 5, 3, 6, 4],), "5"), (([7, 6, 4, 3, 1],), "0")], lambda r, n: (arr(r, n, 0, 99),),
  big=[(Rep([50], [40, 45, 41, 44], 24999, [39, 60]),)],
  brute=lambda p: max([0] + [b - a for a, b in combinations(p, 2)]))

pattern("Reachability")


def can_jump(a):
    far = 0
    for i, x in enumerate(a):
        if i > far:
            return False
        far = max(far, i + x)
    return True


P("Jump Game", M,
  "You stand at position 0. From position i you may move forward by at most nums[i] positions. Decide "
  "whether you can reach the last position.",
  "nums:A", "true or false.", N5 + "\n0 ≤ nums[i] ≤ 100000", can_jump,
  [(([2, 3, 1, 1, 4],), "true"), (([3, 2, 1, 0, 4],), "false")], lambda r, n: (arr(r, n, 0, 3 if n < 20 else 9),),
  sizes=(1, 3, 5, 6, 8, 12, 60, 700), brute=lambda a: jumps(a) >= 0)


def jumps(a):
    d = [0] + [INF] * (len(a) - 1)
    for i, x in enumerate(a):
        for j in range(i + 1, min(len(a), i + x + 1)):
            d[j] = min(d[j], d[i] + 1)
    return d[-1] if d[-1] < INF else -1


def jump2(a):
    n = end = far = 0
    for i in range(len(a) - 1):
        far = max(far, i + a[i])
        if i == end:
            n, end = n + 1, far
    return n


P("Jump Game II", M,
  "You stand at position 0. From position i you may move forward by at most nums[i] positions. Find the "
  "smallest number of jumps needed to reach the last position. It can always be reached.",
  "nums:A", "The smallest number of jumps.", N5 + "\n1 ≤ nums[i] ≤ 100000 except possibly the last value", jump2,
  [(([2, 3, 1, 1, 4],), "2"), (([5],), "0")], lambda r, n: (arr(r, n, 1, 5),), brute=jumps,
  big=[(Rep([], [50000], 99999, [1]),)])


def gas(g, c):
    if sum(g) < sum(c):
        return -1
    s = start = 0
    for i, (a, b) in enumerate(zip(g, c)):
        s += a - b
        if s < 0:
            s, start = 0, i + 1
    return start


def gas_brute(g, c):
    n = len(g)
    return next((i for i in range(n) if min(accumulate(g[(i + k) % n] - c[(i + k) % n] for k in range(n))) >= 0), -1)


P("Gas Station", M,
  "Stations stand on a circular road. Station i offers gas[i] units of fuel, and driving on to the next "
  "one uses cost[i] units. You start with an empty tank. Find the station from which you can drive one "
  "full circle. If several work, print the smallest index.",
  "gas:A cost:A", "The index, counted from 0, or -1.", N5 + ", the same for both arrays\n0 ≤ gas[i], cost[i] ≤ 10000",
  gas, [(([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]), "3"), (([2, 3, 4], [3, 4, 3]), "-1")],
  lambda r, n: (arr(r, n, 0, 12), arr(r, n, 0, 11)), brute=gas_brute,
  edge=[([7, 11, 7], [7, 2, 6]), ([5], [5]), ([5], [6])])

pattern("Two-pass Greedy")


def candy(a):
    n = len(a)
    c = [1] * n
    for i in range(1, n):
        if a[i] > a[i - 1]:
            c[i] = c[i - 1] + 1
    for i in range(n - 2, -1, -1):
        if a[i] > a[i + 1]:
            c[i] = max(c[i], c[i + 1] + 1)
    return sum(c)


def candy_brute(a):
    c = [1] * len(a)
    while True:
        again = False
        for i in range(len(a)):
            for j in (i - 1, i + 1):
                if 0 <= j < len(a) and a[i] > a[j] and c[i] <= c[j]:
                    c[i], again = c[j] + 1, True
        if not again:
            return sum(c)


P("Candy", H,
  "Children stand in a line, each with a rating. Every child gets at least one candy, and a child with a "
  "higher rating than a direct neighbour gets more candies than that neighbour. Find the smallest number "
  "of candies.",
  "ratings:A", "The smallest total. It may need a 64-bit integer.", N5 + "\n0 ≤ ratings[i] ≤ 100000", candy,
  [(([1, 0, 2],), "5"), (([1, 2, 2],), "4")], lambda r, n: (arr(r, n, 0, 9),), brute=candy_brute,
  big=[(Rep([], list(range(500, 0, -1)), 200),)])

pattern("Last Occurrence")


def labels(s):
    last = {c: i for i, c in enumerate(s)}
    out, start, end = [], 0, 0
    for i, c in enumerate(s):
        end = max(end, last[c])
        if i == end:
            out.append(i - start + 1)
            start = i + 1
    return out


P("Partition Labels", M,
  "Cut s into as many contiguous pieces as possible so that every letter occurs in only one piece. Print "
  "the lengths of the pieces in order.",
  "s:s", "The lengths, separated by spaces.", "1 ≤ |s| ≤ 100000\nLowercase letters", labels,
  [(("ababcbacadefegdehijhklij",), "9 7 8"), (("eccbbbbdec",), "10")],
  lambda r, n: ("".join(word(r, max(1, n // 4), g) for g in ("abc", "def", "gh", "xyz")),),
  brute=lambda s: max(([len(p) for p in cut(s, c)] for c in subseqs(range(1, len(s)))
                       if all(not set(p) & set(q) for p, q in combinations(cut(s, c), 2))), key=len)
  if len(s) < 11 else labels(s))

# ═════════════════════════════════════════════════════════════════════════════
topic("Intervals")
# ═════════════════════════════════════════════════════════════════════════════


def ivs(r, n, hi=None):
    hi = hi or 5 * n + 5
    return [(lambda s: (s, s + r.randint(1, 12)))(r.randint(0, hi)) for _ in range(n)]


def merge_iv(a):
    out = []
    for s, e in sorted(map(tuple, a)):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out


pattern("Merge Intervals")

P("Merge Intervals", M,
  "Join all intervals that overlap or touch at an endpoint, until the remaining ones are separate.",
  "intervals:E", "The merged intervals, one \"start end\" per line, ordered by start.",
  "1 ≤ intervals ≤ 100000\n0 ≤ start ≤ end ≤ 10^9", merge_iv,
  [(([(1, 3), (2, 6), (8, 10), (15, 18)],), "1 6\n8 10\n15 18"), (([(1, 4), (4, 5)],), "1 5")],
  lambda r, n: (ivs(r, n),), hint="intervals=start end")

P("Insert Interval", M,
  "The intervals are separate (they do not even touch) and ordered by start. Add the interval (s, e) and "
  "merge where needed so that the result is again separate and ordered. Use one O(n) pass.",
  "intervals:E s:i e:i", "The resulting intervals, one \"start end\" per line.",
  "1 ≤ intervals ≤ 100000\n0 ≤ start ≤ end ≤ 10^9", lambda a, s, e: merge_iv(list(a) + [(s, e)]),
  [(([(1, 3), (6, 9)], 2, 5), "1 5\n6 9"), (([(1, 2), (3, 5), (6, 7), (8, 10), (12, 16)], 4, 8), "1 2\n3 10\n12 16")],
  lambda r, n: (merge_iv(ivs(r, n, 20 * n)), *sorted((r.randint(0, 20 * n), r.randint(0, 20 * n)))),
  hint="intervals=start end", edge=[([(5, 6)], 1, 2), ([(5, 6)], 8, 9)])

pattern("Interval Scheduling (Sort by End)")


def overlap(a):
    end, keep = -INF, 0
    for s, e in sorted(a, key=lambda t: t[1]):
        if s >= end:
            end, keep = e, keep + 1
    return len(a) - keep


P("Non-overlapping Intervals", M,
  "Find the smallest number of intervals to remove so that the rest do not overlap. Intervals that only "
  "touch at an endpoint do not overlap.",
  "intervals:E", "The smallest number of removals.", "1 ≤ intervals ≤ 100000\n0 ≤ start < end ≤ 10^9", overlap,
  [(([(1, 2), (2, 3), (3, 4), (1, 3)],), "1"), (([(1, 2), (1, 2), (1, 2)],), "2")], lambda r, n: (ivs(r, n, 3 * n),),
  sizes=(1, 3, 5, 8, 11, 60, 700), hint="intervals=start end",
  brute=lambda a: len(a) - max(len(c) for c in subseqs(sorted(a)) if all(p[1] <= q[0] for p, q in zip(c, c[1:]))))

pattern("Sweep Line")


def rooms(a):
    cur = best = 0
    for _, d in sorted([(s, 1) for s, _ in a] + [(e, -1) for _, e in a]):
        cur += d
        best = max(best, cur)
    return best


P("Meeting Rooms II", M,
  "Each meeting occupies a room from its start up to, but not including, its end. Find the smallest "
  "number of rooms that lets all meetings take place.",
  "meetings:E", "The smallest number of rooms.", "1 ≤ meetings ≤ 100000\n0 ≤ start < end ≤ 10^9", rooms,
  [(([(0, 30), (5, 10), (15, 20)],), "2"), (([(7, 10), (2, 4), (4, 7)],), "1")], lambda r, n: (ivs(r, n, 2 * n),),
  hint="meetings=start end", brute=lambda a: max(sum(s <= t < e for s, e in a) for t, _ in a))


def skyline(bs):
    out, xs = [], sorted({x for l, r, _ in bs for x in (l, r)})
    bs, heap, i = sorted(bs), [], 0
    for x in xs:
        while i < len(bs) and bs[i][0] <= x:
            heapq.heappush(heap, (-bs[i][2], bs[i][1]))
            i += 1
        while heap and heap[0][1] <= x:
            heapq.heappop(heap)
        h = -heap[0][0] if heap else 0
        if not out or out[-1][1] != h:
            out.append((x, h))
    return out


def skyline_brute(bs):
    out = []
    for x in sorted({x for l, r, _ in bs for x in (l, r)}):
        h = max((h for l, r, h in bs if l <= x < r), default=0)
        if not out or out[-1][1] != h:
            out.append((x, h))
    return out


P("The Skyline Problem", H,
  "Each building is a rectangle (left, right, height) standing on flat ground. Seen from far away, they "
  "form an outline. Describe it by its key points: every x where the height of the outline changes, "
  "together with the new height. The last point has height 0.",
  "buildings:E", "One \"x height\" per line, ordered by x.",
  "1 ≤ buildings ≤ 10000\n0 ≤ left < right ≤ 10^9\n1 ≤ height ≤ 10^9", skyline,
  [(([(2, 9, 10), (3, 7, 15), (5, 12, 12), (15, 20, 10), (19, 24, 8)],), "2 10\n3 15\n7 12\n12 0\n15 10\n20 8\n24 0")],
  lambda r, n: ([(s, e, r.randint(1, 20)) for s, e in ivs(r, n)],), hint="buildings=left right height", brute=skyline_brute)

# ═════════════════════════════════════════════════════════════════════════════
topic("Bit Manipulation")
# ═════════════════════════════════════════════════════════════════════════════
pattern("XOR Tricks")


def once(r, n, k):
    v = dis(r, n, -999, 999)
    a = v[k:] * 2 + v[:k]
    r.shuffle(a)
    return (a,)


P("Single Number", E,
  "Every value in nums occurs exactly twice, except one that occurs once. Find it in O(n) time with O(1) "
  "extra memory.",
  "nums:A", "The value that occurs once.", N5 + "\n|nums[i]| ≤ 10^9",
  lambda a: next(x for x, c in Counter(a).items() if c == 1),
  [(([2, 2, 1],), "1"), (([4, 1, 2, 1, 2],), "4")], lambda r, n: once(r, max(1, (n + 1) // 2), 1))

P("Single Number III", M,
  "Every value in nums occurs exactly twice, except two different values that occur once each. Find both "
  "in O(n) time with O(1) extra memory.",
  "nums:A", "The two values in ascending order, separated by a space.", "2 ≤ n ≤ 100000\n|nums[i]| ≤ 10^9",
  lambda a: sorted(x for x, c in Counter(a).items() if c == 1),
  [(([1, 2, 1, 3, 2, 5],), "3 5"), (([-1, 0],), "-1 0")], lambda r, n: once(r, max(2, n // 2 + 1), 2))

pattern("Bit Counting")

P("Counting Bits", E,
  "For every integer from 0 to n, find how many 1 bits its binary form has. Aim for O(n) time by reusing "
  "earlier results.",
  "n:i", "n + 1 counts, separated by spaces.", "0 ≤ n ≤ 100000", lambda n: [bin(i).count("1") for i in range(n + 1)],
  [((5,), "0 1 1 2 1 2"), ((0,), "0")], edge=[(1,), (2,), (16,), (255,), (1000,), (5000,)])

pattern("Bitwise Arithmetic")

P("Sum of Two Integers Without Plus", M,
  "Add a and b using only bitwise operators, without + or -.",
  "a:i b:i", "The sum.", "|a|, |b| ≤ 10^9\n(The judge checks only the result.)", lambda a, b: a + b,
  [((1, 2), "3"), ((-2, 3), "1")], lambda r, n: tuple(arr(r, 2, -10 ** 9, 10 ** 9)),
  edge=[(0, 0), (-1, 1), (-10 ** 9, -10 ** 9)])

pattern("Bitmask Enumeration")


def subset_xor(a):
    o = 0
    for x in a:
        o |= x
    return o << (len(a) - 1)


def xor_all(c):
    t = 0
    for x in c:
        t ^= x
    return t


P("Sum of All Subset XOR Totals", E,
  "The XOR total of a set is the XOR of all its elements (0 for the empty set). Add up the XOR totals of "
  "all subsets of nums. Equal elements at different positions count as different.",
  "nums:A", "The sum of all totals.", "1 ≤ n ≤ 20\n0 ≤ nums[i] ≤ 1000", subset_xor,
  [(([1, 3],), "6"), (([5, 1, 6],), "28")], lambda r, n: (arr(r, n, 0, 1000),), sizes=(1, 2, 4, 6, 10, 15, 20),
  brute=lambda a: sum(map(xor_all, subseqs(a))) if len(a) < 13 else subset_xor(a))

# ═════════════════════════════════════════════════════════════════════════════
topic("Math & Number Theory")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Sieve of Eratosthenes")


def primes_below(n):
    s = bytearray([1]) * max(n, 2)
    s[0] = s[1] = 0
    for i in range(2, int(n ** .5) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, len(s), i)))
    return sum(s[:n])


P("Count Primes", M,
  "Count the prime numbers that are strictly smaller than n.",
  "n:i", "The count.", "0 ≤ n ≤ 5000000", primes_below, [((10,), "4"), ((0,), "0"), ((2,), "0")],
  edge=[(3,), (100,), (7919,), (7920,), (1000000,), (5000000,)],
  brute=lambda n: sum(all(x % d for d in range(2, int(x ** .5) + 1)) for x in range(2, n)) if n < 9000 else primes_below(n))

pattern("Euclidean Algorithm")

P("GCD and LCM of an Array", E,
  "Find the greatest common divisor and the least common multiple of all numbers in nums.",
  "nums:A", "The GCD and the LCM, separated by a space.",
  N5 + "\n1 ≤ nums[i] ≤ 10^9\nThe LCM fits in a 64-bit signed integer",
  lambda a: [math.gcd(*a), math.lcm(*a)], [(([4, 6, 8],), "2 24"), (([7],), "7 7")],
  lambda r, n: ([r.choice([12, 18, 30, 60, 90, 36]) * r.choice([1, 1, 7, 11]) for _ in range(n)],),
  edge=[([999999937, 999999929],)])

pattern("Fast Exponentiation")

P("Modular Exponentiation", M,
  "Compute base raised to the power exp, modulo mod, in O(log exp) multiplications.",
  "base:i exp:i mod:i", "The remainder.", "0 ≤ base ≤ 10^9\n0 ≤ exp ≤ 10^18\n1 ≤ mod ≤ 10^9 + 7", pow,
  [((2, 10, 1000), "24"), ((3, 200, 13), "9"), ((5, 0, 1), "0")],
  lambda r, n: (r.randint(0, 10 ** 9), r.randint(0, 10 ** 18), r.randint(1, MOD)))

pattern("Matrix Exponentiation")


def fib(n):
    def go(k):
        if not k:
            return 0, 1
        a, b = go(k // 2)
        c, d = a * (2 * b - a) % MOD, (a * a + b * b) % MOD
        return (d, (c + d) % MOD) if k & 1 else (c, d)
    return go(n)[0]


def fib_slow(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, (a + b) % MOD
    return a


P("Fibonacci for Huge N", H,
  "The Fibonacci numbers are F(0) = 0, F(1) = 1 and F(n) = F(n-1) + F(n-2). Compute F(n) modulo "
  "1000000007.",
  "n:i", "The remainder.", "0 ≤ n ≤ 10^18", fib, [((10,), "55"), ((0,), "0")],
  lambda r, n: (r.randint(0, 10 ** 18),), edge=[(1,), (2,), (100,), (5000,), (10 ** 18,)],
  brute=lambda n: fib_slow(n) if n < 10000 else fib(n))

pattern("Combinatorics with Modular Inverse")

P("Binomial Coefficients Modulo a Prime", H,
  "Answer many queries (n, k): in how many ways can k elements be chosen from n? Precompute factorials "
  "and inverse factorials.",
  "queries:E", "One answer per line, modulo 1000000007.", "1 ≤ queries ≤ 100000\n0 ≤ k, n ≤ 10^6\nThe answer is 0 if k > n",
  lambda qs: lines([binom(n, k) for n, k in qs]), [(([(5, 2), (10, 0), (3, 4)],), "10\n1\n0")],
  lambda r, n: ([(r.randint(0, 40), r.randint(0, 40)) for _ in range(n)],), edge=[([(1000000, 500000), (999999, 3)],)],
  hint="queries=n k", brute=lambda qs: lines([math.comb(n, k) % MOD if n < 2000 else binom(n, k) for n, k in qs]))

FACT = [1]


def binom(n, k):
    while len(FACT) <= n:
        FACT.append(FACT[-1] * len(FACT) % MOD)
    return 0 if k > n else FACT[n] * pow(FACT[k] * FACT[n - k], MOD - 2, MOD) % MOD


# ═════════════════════════════════════════════════════════════════════════════
topic("String Algorithms")
# ═════════════════════════════════════════════════════════════════════════════
pattern("KMP (Prefix Function)")


def prefix_fn(s):
    p = [0] * len(s)
    for i in range(1, len(s)):
        k = p[i - 1]
        while k and s[i] != s[k]:
            k = p[k - 1]
        p[i] = k + (s[i] == s[k])
    return p


def kmp(t, p):
    m = len(p)
    return [i - 2 * m for i, k in enumerate(prefix_fn(p + "#" + t)) if k == m and i > m]


P("Find All Occurrences of a Pattern", M,
  "Find every position, counted from 0, at which pattern starts inside text. Occurrences may overlap. "
  "Aim for O(|text| + |pattern|) time.",
  "text:s pattern:s", "The positions in ascending order, separated by spaces, or EMPTY.",
  "1 ≤ |pattern|, |text| ≤ 100000\nLowercase letters", kmp,
  [(("abababa", "aba"), "0 2 4"), (("abc", "d"), "EMPTY")],
  lambda r, n: (word(r, n, "ab"), word(r, r.randint(1, max(1, min(n // 3, 4))), "ab")), edge=[("ab", "abab")],
  big=[(RepS("", "a", 100000), RepS("", "a", 49999, "b"))],
  brute=lambda t, p: [i for i in range(len(t)) if t.startswith(p, i)])

pattern("Rolling Hash (Rabin-Karp)")


def longest_dup(s):
    def dup(k):
        seen = set()
        for i in range(len(s) - k + 1):
            if s[i:i + k] in seen:
                return True
            seen.add(s[i:i + k])
        return False
    lo, hi = 0, len(s)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if dup(mid):
            lo = mid
        else:
            hi = mid
    return lo


P("Longest Duplicate Substring", H,
  "Find the length of the longest string that occurs at least twice as a contiguous part of s. The "
  "occurrences may overlap. Combine binary search on the length with a rolling hash.",
  "s:s", "The length (0 if no character repeats).", "1 ≤ |s| ≤ 30000\nLowercase letters", longest_dup,
  [(("banana",), "3"), (("abcd",), "0")], lambda r, n: (word(r, n, "abc"),), edge=[("a" * 2000,)],
  brute=lambda s: max(k for k in range(len(s)) if len({s[i:i + k] for i in range(len(s) - k + 1)}) < len(s) - k + 1 or not k))

pattern("Z-Function / Prefix Matching")

P("Shortest Palindrome by Prepending", H,
  "Add characters only in front of s so that it becomes a palindrome. Print the shortest result.",
  "s:s", "The shortest palindrome.", "1 ≤ |s| ≤ 50000\nLowercase letters",
  lambda s: s[prefix_fn(s + "#" + s[::-1])[-1]:][::-1] + s,
  [(("aacecaaa",), "aaacecaaa"), (("abcd",), "dcbabcd")], lambda r, n: (word(r, n, "ab"),),
  brute=lambda s: next(s[k:][::-1] + s for k in range(len(s), 0, -1) if s[:k] == s[:k][::-1]))

# ═════════════════════════════════════════════════════════════════════════════
topic("Range Queries")
# ═════════════════════════════════════════════════════════════════════════════


def gen_ops(kinds, lo=-50, hi=50):
    """kinds: {operation: 'p' for (position, value), 'r' for (l, r), 'v' for (l, r, value)}"""
    def gen(r, n):
        ops = []
        names = list(kinds)
        for i in range(n + 1):
            k = names[-1] if i == n else r.choice(names)
            l, h = sorted((r.randrange(n), r.randrange(n)))
            v = r.randint(lo, hi)
            ops.append(f"{k} " + {"p": f"{l} {v}", "r": f"{l} {h}", "v": f"{l} {h} {v}"}[kinds[k]])
        return arr(r, n, lo, hi), ops
    return gen


def run_ops(a, ops):
    a, out = a[:], []
    for op in ops:
        k, *v = op.split()
        v = list(map(int, v))
        if k == "set":
            a[v[0]] = v[1]
        elif k == "add":
            for i in range(v[0], v[1] + 1):
                a[i] += v[2]
        else:
            out.append({"sum": sum, "min": min, "max": max}[k](a[v[0]:v[1] + 1]))
    return lines(out)


pattern("Fenwick Tree (BIT)")

P("Range Sum Query Mutable", M,
  "Process operations on an array, with positions counted from 0:\n  set i v   change nums[i] to v\n"
  "  sum l r   print nums[l] + ... + nums[r]\nEach operation should take O(log n) time.",
  "nums:A ops:O", "The result of every sum, one per line. It may need a 64-bit integer.",
  "1 ≤ n, operations ≤ 100000\n|values| ≤ 10^9\n0 ≤ l ≤ r < n", run_ops,
  [(([1, 3, 5], ["sum 0 2", "set 1 2", "sum 0 2"]), "9\n8")], gen_ops({"set": "p", "sum": "r"}))


def smaller_after(a):
    seen, out = [], []
    for x in reversed(a):
        i = bisect.bisect_left(seen, x)
        out.append(i)
        seen.insert(i, x)
    return out[::-1]


P("Count of Smaller Numbers After Self", H,
  "For each element of nums, count the elements to its right that are strictly smaller.",
  "nums:A", "n counts, separated by spaces.", N5 + "\n|nums[i]| ≤ 10^9", smaller_after,
  [(([5, 2, 6, 1],), "2 1 1 0"), (([-1, -1],), "0 0")], lambda r, n: (arr(r, n),),
  brute=lambda a: [sum(y < x for y in a[i + 1:]) for i, x in enumerate(a)])

pattern("Segment Tree")

P("Range Minimum with Updates", H,
  "Process operations on an array, with positions counted from 0:\n  set i v   change nums[i] to v\n"
  "  min l r   print the smallest of nums[l], ..., nums[r]\nEach operation should take O(log n) time.",
  "nums:A ops:O", "The result of every min, one per line.",
  "1 ≤ n, operations ≤ 100000\n|values| ≤ 10^9\n0 ≤ l ≤ r < n", run_ops,
  [(([4, 2, 7, 1], ["min 0 2", "set 1 9", "min 0 2", "min 0 3"]), "2\n4\n1")], gen_ops({"set": "p", "min": "r"}))

pattern("Lazy Propagation")

P("Range Add and Range Maximum", H,
  "Process operations on an array, with positions counted from 0:\n"
  "  add l r v   add v to each of nums[l], ..., nums[r]\n"
  "  max l r     print the largest of nums[l], ..., nums[r]\nEach operation should take O(log n) time.",
  "nums:A ops:O", "The result of every max, one per line. It may need a 64-bit integer.",
  "1 ≤ n, operations ≤ 100000\n|values| ≤ 10^9\n0 ≤ l ≤ r < n", run_ops,
  [(([1, 2, 3, 4], ["max 0 3", "add 0 1 5", "max 0 3", "max 2 3"]), "4\n7\n4")], gen_ops({"add": "v", "max": "r"}))

pattern("Sparse Table")

P("Static Range Minimum Query", M,
  "The array never changes. Answer many queries (l, r), counted from 0, for the smallest value among "
  "nums[l], ..., nums[r]. After preprocessing, answer each in O(1).",
  "nums:A queries:E", "One answer per line.", "1 ≤ n, queries ≤ 100000\n|nums[i]| ≤ 10^9\n0 ≤ l ≤ r < n",
  lambda a, qs: lines([min(a[l:r + 1]) for l, r in qs]), [(([5, 2, 4, 7, 1], [(0, 2), (2, 3), (0, 4)]), "2\n4\n1")],
  lambda r, n: (arr(r, n), [tuple(sorted((r.randrange(n), r.randrange(n)))) for _ in range(n)]), hint="queries=l r")

pattern("Binary Lifting")


def tree_lca(parent, qs):
    def chain(x):
        out = [x]
        while x:
            x = parent[x - 1]
            out.append(x)
        return out
    res = []
    for a, b in qs:
        up = set(chain(a))
        res.append(next(x for x in chain(b) if x in up))
    return lines(res)


P("LCA Queries on a Rooted Tree", H,
  "The nodes of a rooted tree are numbered 0 to n, and node 0 is the root. The i-th value of parent "
  "(i = 1 ... n) is the parent of node i. Answer many queries (a, b) for the lowest common ancestor of a "
  "and b. A node is an ancestor of itself. Each query should take O(log n) time.",
  "parent:A queries:E", "One node per line.", "1 ≤ n, queries ≤ 100000\n0 ≤ parent[i] < i", tree_lca,
  [(([0, 0, 1, 1, 2], [(3, 4), (3, 5), (1, 3)]), "1\n0\n1")],
  lambda r, n: ([r.randint(max(0, i - 6), i - 1) for i in range(1, n + 1)],
                [(r.randint(0, n), r.randint(0, n)) for _ in range(n)]), hint="queries=a b")

# ═════════════════════════════════════════════════════════════════════════════
topic("Sorting & Divide and Conquer")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Merge Sort")

P("Count Inversions", M,
  "An inversion is a pair of positions i < j with nums[i] > nums[j]. Count them by extending merge sort.",
  "nums:A", "The number of inversions. It may need a 64-bit integer.", N5 + "\n|nums[i]| ≤ 10^9",
  lambda a: sum(smaller_after(a)) if len(a) < 5000 else inv_periodic(a),
  [(([2, 4, 1, 3, 5],), "3"), (([5, 4, 3, 2, 1],), "10")], lambda r, n: (arr(r, n),),
  big=[(Rep([], list(range(200, 0, -1)), 500),)], brute=lambda a: sum(x > y for x, y in combinations(a, 2)))


def inv_periodic(a):
    vals = sorted(set(a))
    cnt, total = Counter(), 0
    for i, x in enumerate(a):
        total += sum(c for v, c in cnt.items() if v > x)
        cnt[x] += 1
    return total


pattern("Custom Comparator")

P("Largest Number", M,
  "Arrange the numbers in nums so that writing them one after another gives the largest possible number.",
  "nums:A", "The number, without leading zeros (print 0 if all values are 0).", "1 ≤ n ≤ 10000\n0 ≤ nums[i] ≤ 10^9",
  lambda a: "".join(sorted(map(str, a), key=cmp_to_key(lambda x, y: -1 if x + y > y + x else 1))).lstrip("0") or "0",
  [(([10, 2],), "210"), (([3, 30, 34, 5, 9],), "9534330")], lambda r, n: (arr(r, n, 0, r.choice([12, 130])),),
  edge=[([0, 0],)], sizes=(1, 3, 5, 6, 7, 60, 700),
  brute=lambda a: str(max(int("".join(p)) for p in permutations(map(str, a)))))

pattern("Bucket Sort")


def max_gap(a):
    a = sorted(a)
    return max((q - p for p, q in zip(a, a[1:])), default=0)


P("Maximum Gap", M,
  "Imagine nums sorted. Find the largest difference between two neighbouring values, or 0 if there are "
  "fewer than two. Aim for O(n) time with buckets instead of a comparison sort.",
  "nums:A", "The largest difference.", N5 + "\n0 ≤ nums[i] ≤ 10^9", max_gap,
  [(([3, 6, 9, 1],), "3"), (([10],), "0")], lambda r, n: (arr(r, n, 0, 10 ** 9 if n % 2 else 99),),
  edge=[([11, 12],), ([5, 5],), ([0, 10 ** 9],)])

# ═════════════════════════════════════════════════════════════════════════════
topic("Data Structure Design")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Hash Map + Linked List")


def lru(cap, ops):
    d, out = OrderedDict(), []
    for op in ops:
        k, *v = op.split()
        if k == "get":
            if v[0] in d:
                d.move_to_end(v[0])
            out.append(d.get(v[0], -1))
        else:
            d[v[0]] = v[1]
            d.move_to_end(v[0])
            if len(d) > cap:
                d.popitem(last=False)
    return lines(out)


def gen_cache(r, n):
    c = r.randint(1, max(1, min(n // 2, 20)))
    return c, [f"get {r.randint(1, 2 * c + 1)}" if r.random() < .5 else f"put {r.randint(1, 2 * c + 1)} {r.randint(0, 99)}"
               for _ in range(n)] + ["get 1"]


P("LRU Cache", M,
  "Build a cache that holds at most capacity keys. Process these operations:\n"
  "  get k     print the value of k, or -1 if it is absent\n  put k v   store the value v for the key k\n"
  "Both count as a use of k. When a put would exceed the capacity, first remove the key whose last use is "
  "the oldest. Each operation should take O(1) time.",
  "capacity:i ops:O", "The result of every get, one per line.",
  "1 ≤ capacity ≤ 3000\n1 ≤ operations ≤ 100000\n0 ≤ k, v ≤ 10^9", lru,
  [((2, ["put 1 1", "put 2 2", "get 1", "put 3 3", "get 2", "put 4 4", "get 1", "get 3", "get 4"]), "1\n-1\n-1\n3\n4")],
  gen_cache)


def lfu(cap, ops):
    val, freq, last, out = {}, Counter(), {}, []
    for t, op in enumerate(ops):
        k, *v = op.split()
        x = v[0]
        if k == "get" and x not in val:
            out.append(-1)
            continue
        if k == "get":
            out.append(val[x])
        else:
            if x not in val and len(val) == cap:
                y = min(val, key=lambda z: (freq[z], last[z]))
                del val[y], freq[y], last[y]
            val[x] = v[1]
        freq[x] += 1
        last[x] = t
    return lines(out)


P("LFU Cache", H,
  "Build a cache that holds at most capacity keys. Process these operations:\n"
  "  get k     print the value of k, or -1 if it is absent\n  put k v   store the value v for the key k\n"
  "Each successful get and each put raises the use count of k by 1. When a new key would exceed the "
  "capacity, first remove the key with the smallest use count; among equals, the one used least recently. "
  "A removed key loses its count. Each operation should take O(1) time.",
  "capacity:i ops:O", "The result of every get, one per line.",
  "1 ≤ capacity ≤ 10000\n1 ≤ operations ≤ 100000\n0 ≤ k, v ≤ 10^9", lfu,
  [((2, ["put 1 1", "put 2 2", "get 1", "put 3 3", "get 2", "get 3", "put 4 4", "get 1", "get 3", "get 4"]),
    "1\n-1\n3\n-1\n3\n4")], gen_cache)

pattern("Hash Map + Binary Search")


def time_map(ops):
    d, out = defaultdict(list), []
    for op in ops:
        k, *v = op.split()
        if k == "set":
            d[v[0]].append((int(v[2]), v[1]))
        else:
            got = [x for t, x in d[v[0]] if t <= int(v[1])]
            out.append(got[-1] if got else "NONE")
    return lines(out)


def gen_time(r, n):
    t, ops = 0, []
    for _ in range(n):
        t += r.randint(1, 4)
        ops.append(f"set {r.choice('abc')} {word(r, 3, 'xyz')} {t}" if r.random() < .5 else
                   f"get {r.choice('abc')} {r.randint(1, t + 3)}")
    return (ops + ["get a 3"],)


P("Time Based Key-Value Store", M,
  "Build a store that keeps every version of a value. Process these operations:\n"
  "  set k v t   store the value v for the key k at time t\n"
  "  get k t     print the value of k with the largest time not later than t, or NONE\n"
  "The times of the set operations strictly increase.",
  "ops:O", "The result of every get, one per line.",
  "1 ≤ operations ≤ 100000\nKeys and values have 1 to 20 lowercase letters\n1 ≤ t ≤ 10^9", time_map,
  [((["set foo bar 1", "get foo 1", "get foo 3", "set foo baz 4", "get foo 4", "get foo 5", "get qux 9"],),
    "bar\nbar\nbaz\nbaz\nNONE")], gen_time)
