"""Arrays, two pointers, sliding window, stack, binary search, linked list."""
import bisect
import heapq
from collections import Counter, defaultdict, deque
from itertools import accumulate, combinations, permutations, product

from core import *

E, M, H = "EASY", "MEDIUM", "HARD"
N5 = "1 ≤ n ≤ 100000"


def subarrays(a):
    return (a[i:j] for i in range(len(a)) for j in range(i + 1, len(a) + 1))


# ═════════════════════════════════════════════════════════════════════════════
topic("Arrays & Hashing")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Hash Map & Set")

P("Contains Duplicate", E,
  "Decide whether any value occurs more than once in the array nums.",
  "nums:A", "true if some value repeats, otherwise false.", N5 + "\n|nums[i]| ≤ 10^9",
  lambda a: len(set(a)) < len(a),
  [(([1, 2, 3, 1],), "true"), (([1, 2, 3, 4],), "false")],
  lambda r, n: (arr(r, n, -n * n, n * n),), edge=[([5, 5],)],
  big=[(list(range(1, 20001)) + [20000],)])


def two_sum(a, t):
    seen = {}
    for i, x in enumerate(a):
        if t - x in seen:
            return [seen[t - x], i]
        seen.setdefault(x, i)


def gen_two_sum(r, n):
    a = dis(r, max(n, 2), -10 ** 6, 10 ** 6)
    while True:
        i, j = r.sample(range(len(a)), 2)
        t = a[i] + a[j]
        s = set(a)
        if sum(1 for x in a if t - x in s and t - x != x) == 2:
            return a, t


P("Two Sum", E,
  "Find the two different positions i < j for which nums[i] + nums[j] equals target. "
  "Exactly one such pair exists. Positions are counted from 0.",
  "nums:A target:i", "The two positions i and j, separated by a space.",
  "2 ≤ n ≤ 100000\n|nums[i]|, |target| ≤ 10^9", two_sum,
  [(([2, 7, 11, 15], 9), "0 1"), (([3, 2, 4], 6), "1 2"), (([3, 3], 6), "0 1")],
  gen_two_sum, big=[(Rep([], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 9999, [500, 700]), 1200)])


def longest_consecutive(a):
    s, best = set(a), 0
    for x in s:
        if x - 1 not in s:
            y = x
            while y in s:
                y += 1
            best = max(best, y - x)
    return best


P("Longest Consecutive Sequence", M,
  "Find the length of the longest run of consecutive integers (x, x+1, x+2, ...) whose members all "
  "appear in nums. The members may appear anywhere and in any order. Aim for O(n) time.",
  "nums:A", "The length of the longest run.", N5 + "\n|nums[i]| ≤ 10^9", longest_consecutive,
  [(([100, 4, 200, 1, 3, 2],), "4"), (([0, 3, 7, 2, 5, 8, 4, 6, 0, 1],), "9")],
  lambda r, n: (arr(r, n, -n, n),), edge=[([3, 0, 2],), ([1, 3, 5, 7],)],
  brute=lambda a: max(k for k in range(1, len(a) + 1) for x in a if all(x + d in a for d in range(k))))

pattern("Frequency Counting")

P("Valid Anagram", E,
  "Two strings are anagrams when one can be rearranged into the other using every letter exactly "
  "once. Decide whether s and t are anagrams.",
  "s:s t:s", "true or false.", "1 ≤ |s|, |t| ≤ 100000\nLowercase English letters only",
  lambda s, t: sorted(s) == sorted(t),
  [(("anagram", "nagaram"), "true"), (("rat", "car"), "false")],
  lambda r, n: (lambda s: (s, "".join(r.sample(s, n)) if r.random() < .6 else word(r, n)))(word(r, n)),
  edge=[("a", "ab"), ("aacc", "ccac")])

P("Group Anagrams", M,
  "Put the words that are anagrams of each other into the same group.\n\n"
  "To make the answer unique, sort the words inside each group alphabetically (keep duplicates), "
  "then order the groups by their first word.",
  "words:W", "One group per line, its words separated by spaces.",
  "1 ≤ number of words ≤ 10000\n1 ≤ length of a word ≤ 100, lowercase letters",
  lambda ws: sorted(sorted(g) for g in
                    (lambda d: [d["".join(sorted(w))].append(w) for w in ws] and d)(defaultdict(list)).values()),
  [((["eat", "tea", "tan", "ate", "nat", "bat"],), "ate eat tea\nbat\nnat tan"), ((["a"],), "a")],
  lambda r, n: ([word(r, r.randint(1, 4)) for _ in range(n)],))

P("Top K Frequent Elements", M,
  "Return the k values that occur most often in nums. When two values occur equally often, the "
  "smaller value ranks first.",
  "nums:A k:i", "The k values from most to least frequent, separated by spaces.",
  N5 + "\n1 ≤ k ≤ number of distinct values\n|nums[i]| ≤ 10^9",
  lambda a, k: [x for x, _ in sorted(Counter(a).items(), key=lambda p: (-p[1], p[0]))[:k]],
  [(([1, 1, 1, 2, 2, 3], 2), "1 2"), (([4, 4, 9, 9, 7], 2), "4 9")],
  lambda r, n: (lambda a: (a, r.randint(1, len(set(a)))))(arr(r, n, 0, max(2, n // 3))))

pattern("Boyer-Moore Voting")

P("Majority Element", E,
  "One value fills more than half of the array nums. Find it. Try to use O(1) extra memory.",
  "nums:A", "The majority value.", N5 + "\n|nums[i]| ≤ 10^9\nA majority value always exists",
  lambda a: Counter(a).most_common(1)[0][0],
  [(([3, 2, 3],), "3"), (([2, 2, 1, 1, 1, 2, 2],), "2")],
  lambda r, n: (lambda a: (r.shuffle(a) or a,))([7] * (n // 2 + 1) + arr(r, (n - 1) // 2, 0, 9)),
  big=[(Rep([], [1, 2], 49999, [2]),)])

pattern("Prefix Sum")


def subarray_sum(a, k):
    seen, s, total = Counter({0: 1}), 0, 0
    for x in a:
        s += x
        total += seen[s - k]
        seen[s] += 1
    return total


P("Subarray Sum Equals K", M,
  "Count the contiguous, non-empty subarrays of nums whose elements add up to exactly k. Elements "
  "may be negative.",
  "nums:A k:i", "The number of subarrays. It may need a 64-bit integer.",
  N5 + "\n|nums[i]| ≤ 1000\n|k| ≤ 10^9", subarray_sum,
  [(([1, 1, 1], 2), "2"), (([1, 2, 3], 3), "2")],
  lambda r, n: (arr(r, n, -3, 3), r.randint(-3, 3)), big=[(Rep([], [0], 100000), 0)],
  brute=lambda a, k: sum(sum(s) == k for s in subarrays(a)))


def product_except(a):
    out = [1] * len(a)
    p = 1
    for i, x in enumerate(a):
        out[i] = p
        p *= x
    p = 1
    for i in reversed(range(len(a))):
        out[i] *= p
        p *= a[i]
    return out


def prod(xs):
    p = 1
    for x in xs:
        p *= x
    return p


P("Product of Array Except Self", M,
  "For every position i, compute the product of all elements of nums except nums[i]. Do it without "
  "division, in O(n) time.",
  "nums:A", "n products, separated by spaces.",
  "2 ≤ n ≤ 100000\n|nums[i]| ≤ 30\nEvery prefix and suffix product fits in a 64-bit signed integer",
  product_except, [(([1, 2, 3, 4],), "24 12 8 6"), (([-1, 1, 0, -3, 3],), "0 0 9 0 0")],
  lambda r, n: ([r.choice([-1, 1, 1, 2, -2, 3]) if i % max(1, n // 12) == 0 else r.choice([1, -1])
                 for i in range(max(2, n))],),
  edge=[([0, 0],), ([0, 5, 2],)],
  brute=lambda a: [prod(a[:i] + a[i + 1:]) for i in range(len(a))])


def range_sum_2d(g, qs):
    R, C = len(g), len(g[0])
    p = [[0] * (C + 1) for _ in range(R + 1)]
    for i in range(R):
        for j in range(C):
            p[i + 1][j + 1] = g[i][j] + p[i][j + 1] + p[i + 1][j] - p[i][j]
    return lines([p[c + 1][d + 1] - p[a][d + 1] - p[c + 1][b] + p[a][b] for a, b, c, d in qs])


def gen_rs2d(r, n):
    R, C = side(n), side(n)
    qs = []
    for _ in range(min(n, 100)):
        a, c = sorted((r.randrange(R), r.randrange(R)))
        b, d = sorted((r.randrange(C), r.randrange(C)))
        qs.append((a, b, c, d))
    return grid(r, R, C, range(-20, 21)), qs


P("Range Sum Query 2D", M,
  "Given an integer matrix, answer many queries. A query names a rectangle by its top-left cell "
  "(r1, c1) and bottom-right cell (r2, c2), both included and counted from 0, and asks for the sum "
  "of the cells inside it.",
  "matrix:G queries:E", "One sum per line, in query order.",
  "1 ≤ rows, columns ≤ 300\n1 ≤ queries ≤ 100000\n|matrix[i][j]| ≤ 1000", range_sum_2d,
  [(([[3, 0, 1], [5, 6, 3], [1, 2, 0]], [(0, 0, 1, 1), (1, 1, 2, 2), (0, 0, 2, 2)]), "14\n11\n21")],
  gen_rs2d, hint="queries=r1 c1 r2 c2",
  brute=lambda g, qs: lines([sum(sum(row[b:d + 1]) for row in g[a:c + 1]) for a, b, c, d in qs]))

pattern("Difference Array")


def range_add(n, ups):
    d = [0] * (n + 1)
    for l, h, v in ups:
        d[l] += v
        d[h + 1] -= v
    return list(accumulate(d))[:n]


P("Range Addition", M,
  "An array of length n starts as all zeros. Each update (l, r, v) adds v to every element from "
  "position l to position r, both included and counted from 0. Print the final array.",
  "n:i updates:E", "The n final values, separated by spaces.",
  "1 ≤ n ≤ 100000\n1 ≤ updates ≤ 100000\n0 ≤ l ≤ r < n\n|v| ≤ 1000", range_add,
  [((5, [(1, 3, 2), (2, 4, 3), (0, 2, -2)]), "-2 0 3 5 3")],
  lambda r, n: (n, [(*sorted((r.randrange(n), r.randrange(n))), r.randint(-9, 9)) for _ in range(n)]),
  hint="updates=l r v")

pattern("Kadane's Algorithm")


def kadane(a):
    best = cur = a[0]
    for x in a[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best


P("Maximum Subarray", M,
  "Find the largest possible sum of a contiguous, non-empty subarray of nums.",
  "nums:A", "The largest sum.", N5 + "\n|nums[i]| ≤ 10000", kadane,
  [(([-2, 1, -3, 4, -1, 2, 1, -5, 4],), "6"), (([-3, -1, -2],), "-1")],
  lambda r, n: (arr(r, n, -20, 18),), big=[(Rep([], [3, -2, 5, -7, 2], 20000),)],
  brute=lambda a: max(map(sum, subarrays(a))))

P("Maximum Circular Subarray", M,
  "The array nums is circular: its last element is followed by its first. Find the largest sum of a "
  "non-empty contiguous block that uses each position at most once. The block may wrap around.",
  "nums:A", "The largest sum.", N5 + "\n|nums[i]| ≤ 10000",
  lambda a: kadane(a) if max(a) < 0 else max(kadane(a), sum(a) + kadane([-x for x in a])),
  [(([1, -2, 3, -2],), "3"), (([5, -3, 5],), "10"), (([-3, -2, -3],), "-2")],
  lambda r, n: (arr(r, n, -20, 18),), big=[(Rep([], [4, -5, 1, 2, -1], 20000),)],
  brute=lambda a: max(sum((a + a)[i:i + k]) for i in range(len(a)) for k in range(1, len(a) + 1)))

pattern("Cyclic Sort (Index as Hash)")


def first_missing(a):
    s, x = set(a), 1
    while x in s:
        x += 1
    return x


P("First Missing Positive", H,
  "Find the smallest positive integer that does not appear in nums. Aim for O(n) time and O(1) "
  "extra memory by using the array itself as the lookup table.",
  "nums:A", "The smallest missing positive integer.", N5 + "\n|nums[i]| ≤ 10^9", first_missing,
  [(([1, 2, 0],), "3"), (([3, 4, -1, 1],), "2"), (([7, 8, 9],), "1")],
  lambda r, n: (arr(r, n, -2, n) if n % 2 else r.sample(range(1, n + 1), n),),
  edge=[([1, 1],), ([2147483647 // 3, 1],)])

pattern("Matrix Traversal")


def spiral(g):
    g, out = [list(r) for r in g], []
    while g:
        out += g.pop(0)
        g = [list(c) for c in zip(*g)][::-1]
    return out


def gen_grid(r, n):
    return (grid(r, side(n), max(1, side(n) + r.randint(-1, 2)), range(-99, 100)),)


P("Spiral Matrix", M,
  "Walk the matrix in a clockwise spiral, starting at the top-left cell and moving right first, "
  "until every cell has been visited once.",
  "matrix:G", "The visited values in order, separated by spaces.",
  "1 ≤ rows, columns ≤ 100\n|matrix[i][j]| ≤ 1000", spiral,
  [(([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), "1 2 3 6 9 8 7 4 5"),
   (([[1, 2, 3, 4], [5, 6, 7, 8]],), "1 2 3 4 8 7 6 5")],
  gen_grid, edge=[([[1], [2], [3]],), ([[4, 5, 6]],)])

P("Rotate Image", M,
  "Rotate a square matrix by 90 degrees clockwise. Try to do it in place.",
  "matrix:G", "The rotated matrix, one row per line.", "1 ≤ side ≤ 100\n|matrix[i][j]| ≤ 1000",
  lambda g: [list(c) for c in zip(*g[::-1])],
  [(([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), "7 4 1\n8 5 2\n9 6 3")],
  lambda r, n: (grid(r, side(n), side(n), range(-99, 100)),))

pattern("Array Rearrangement")


def next_perm(a):
    a = a[:]
    i = len(a) - 2
    while i >= 0 and a[i] >= a[i + 1]:
        i -= 1
    if i >= 0:
        j = len(a) - 1
        while a[j] <= a[i]:
            j -= 1
        a[i], a[j] = a[j], a[i]
    a[i + 1:] = a[i + 1:][::-1]
    return a


def next_perm_brute(a):
    ps = sorted(set(permutations(a)))
    return list(ps[(ps.index(tuple(a)) + 1) % len(ps)])


P("Next Permutation", M,
  "List all arrangements of nums in lexicographic order. Print the arrangement that comes right "
  "after nums. If nums is the last one, print the first one (ascending order).",
  "nums:A", "The next arrangement, separated by spaces.", N5 + "\n0 ≤ nums[i] ≤ 1000", next_perm,
  [(([1, 2, 3],), "1 3 2"), (([3, 2, 1],), "1 2 3"), (([1, 1, 5],), "1 5 1")],
  lambda r, n: (arr(r, n, 0, 5),), sizes=(1, 3, 5, 6, 7, 60, 700), edge=[([1, 5, 8, 4, 7, 6, 5, 3, 1],)],
  brute=lambda a: next_perm_brute(a) if len(a) < 8 else next_perm(a))

# ═════════════════════════════════════════════════════════════════════════════
topic("Two Pointers")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Opposite Ends")


def clean_pal(s):
    t = [c.lower() for c in s if c.isalnum()]
    return t == t[::-1]


P("Valid Palindrome", E,
  "Ignore everything in the text except letters and digits, and treat uppercase and lowercase "
  "letters as equal. Decide whether what remains reads the same in both directions. An empty "
  "remainder counts as a palindrome.",
  "text:l", "true or false.", "1 ≤ |text| ≤ 100000\nPrintable ASCII characters", clean_pal,
  [(("Never odd or even",), "true"), (("race a car",), "false")],
  lambda r, n: ((lambda s: s + r.choice([",", "", " x"]) + s[::-1].upper())(word(r, n, "ab1") + "."),),
  edge=[(".,",), ("0P",)])

P("Two Sum in a Sorted Array", E,
  "The array nums is sorted in non-decreasing order. Find the only two positions i < j with "
  "nums[i] + nums[j] = target, counted from 1. Use O(1) extra memory.",
  "nums:A target:i", "The positions i and j, separated by a space.",
  "2 ≤ n ≤ 100000\n|nums[i]| ≤ 10^9\nExactly one pair is valid",
  lambda a, t: [x + 1 for x in two_sum(a, t)],
  [(([2, 7, 11, 15], 9), "1 2"), (([-1, 0], -1), "1 2")],
  lambda r, n: (lambda a, t: (sorted(a), t))(*gen_two_sum(r, n)))


def three_sum(a):
    a = sorted(a)
    out = []
    for i in range(len(a) - 2):
        if i and a[i] == a[i - 1]:
            continue
        l, h = i + 1, len(a) - 1
        while l < h:
            s = a[i] + a[l] + a[h]
            if s == 0:
                out.append([a[i], a[l], a[h]])
                l += 1
                while l < h and a[l] == a[l - 1]:
                    l += 1
            elif s < 0:
                l += 1
            else:
                h -= 1
    return out


P("3Sum", M,
  "Find every distinct triple of values taken from three different positions of nums that adds up "
  "to 0.\n\nPrint each triple in non-decreasing order, and the triples in lexicographic (numeric) "
  "order. If there are none, print EMPTY.",
  "nums:A", "One triple per line, or EMPTY.", "3 ≤ n ≤ 2000\n|nums[i]| ≤ 100000", three_sum,
  [(([-1, 0, 1, 2, -1, -4],), "-1 -1 2\n-1 0 1"), (([0, 1, 1],), "EMPTY"), (([0, 0, 0, 0],), "0 0 0")],
  lambda r, n: (arr(r, max(3, n), -8 - n, 8 + n),), sizes=(3, 5, 8, 12, 15, 60, 150),
  brute=lambda a: [list(t) for t in sorted({tuple(sorted(c)) for c in combinations(a, 3) if sum(c) == 0})])


def container(a):
    l, h, best = 0, len(a) - 1, 0
    while l < h:
        best = max(best, (h - l) * min(a[l], a[h]))
        if a[l] < a[h]:
            l += 1
        else:
            h -= 1
    return best


P("Container With Most Water", M,
  "Vertical walls stand at positions 0, 1, ..., n-1 with the given heights. Choose two walls; with "
  "the ground they hold water up to the lower wall, so the amount is their distance times the "
  "smaller height. Find the largest amount.",
  "height:A", "The largest amount of water.", "2 ≤ n ≤ 100000\n0 ≤ height[i] ≤ 10000", container,
  [(([1, 8, 6, 2, 5, 4, 8, 3, 7],), "49"), (([1, 1],), "1")],
  lambda r, n: (arr(r, max(2, n), 0, 100),), big=[(Rep([1], [5, 3, 9, 2, 7], 19999, [4]),)],
  brute=lambda a: max((j - i) * min(a[i], a[j]) for i, j in combinations(range(len(a)), 2)))


def trap(a):
    n = len(a)
    L = list(accumulate(a, max))
    R = list(accumulate(a[::-1], max))[::-1]
    return sum(min(L[i], R[i]) - a[i] for i in range(n))


P("Trapping Rain Water", H,
  "A terrain is made of bars of width 1 with the given heights. After heavy rain, water stays "
  "wherever higher bars exist on both sides. Find how many units of water are trapped.",
  "height:A", "The trapped amount. It may need a 64-bit integer.", N5 + "\n0 ≤ height[i] ≤ 100000", trap,
  [(([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],), "6"), (([4, 2, 0, 3, 2, 5],), "9")],
  lambda r, n: (arr(r, n, 0, 12),), big=[(Rep([100000], [0, 3, 1, 7], 24999, [90000]),)],
  brute=lambda a: sum(max(0, min(max(a[:i + 1]), max(a[i:])) - a[i]) for i in range(len(a))))

pattern("Same Direction (Read & Write)")

P("Move Zeroes", E,
  "Move every 0 in nums to the end and keep the other elements in their original order. Do it in "
  "place with one pass.",
  "nums:A", "The resulting array, separated by spaces.", N5 + "\n|nums[i]| ≤ 10^9",
  lambda a: [x for x in a if x] + [0] * a.count(0),
  [(([0, 1, 0, 3, 12],), "1 3 12 0 0"), (([0],), "0")],
  lambda r, n: (arr(r, n, -2, 2),))

pattern("Dutch National Flag")

P("Sort Colors", M,
  "The array nums holds only the values 0, 1 and 2. Sort it in one pass with O(1) extra memory and "
  "without calling a library sort.",
  "nums:A", "The sorted array, separated by spaces.", N5 + "\nnums[i] is 0, 1 or 2", sorted,
  [(([2, 0, 2, 1, 1, 0],), "0 0 1 1 2 2"), (([2, 0, 1],), "0 1 2")],
  lambda r, n: (arr(r, n, 0, 2),), edge=[([1, 1],), ([2, 2, 0],)])

# ═════════════════════════════════════════════════════════════════════════════
topic("Sliding Window")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Fixed Size")


def max_window(a, k):
    s = best = sum(a[:k])
    for i in range(k, len(a)):
        s += a[i] - a[i - k]
        best = max(best, s)
    return best


P("Maximum Sum of K Consecutive Elements", E,
  "Find the largest sum of k consecutive elements of nums.",
  "nums:A k:i", "The largest sum. It may need a 64-bit integer.",
  "1 ≤ k ≤ n ≤ 100000\n|nums[i]| ≤ 10^6", max_window,
  [(([1, 12, -5, -6, 50, 3], 4), "51"), (([5], 1), "5")],
  lambda r, n: (arr(r, n, -99, 99), r.randint(1, n)),
  big=[(Rep([], [7, -3, 10, -8, 4], 20000), 50000)],
  brute=lambda a, k: max(sum(a[i:i + k]) for i in range(len(a) - k + 1)))

P("Permutation in String", M,
  "Decide whether text contains a contiguous block that is a rearrangement of pattern.",
  "pattern:s text:s", "true or false.",
  "1 ≤ |pattern|, |text| ≤ 100000\nLowercase English letters",
  lambda p, s: any_window(p, s),
  [(("ab", "eidbaooo"), "true"), (("ab", "eidboaoo"), "false")],
  lambda r, n: (word(r, max(1, min(n // 3, 6)), "abcd"), word(r, n, "abcd")), edge=[("abc", "ab")],
  big=[(RepS("", "ab", 25000, "c"), RepS("", "ab", 50000))],
  brute=lambda p, s: any(sorted(s[i:i + len(p)]) == sorted(p) for i in range(len(s) - len(p) + 1)))


def any_window(p, s):
    k = len(p)
    if k > len(s):
        return False
    need = Counter(p)
    for c in s[:k]:
        need[c] -= 1
    bad = sum(1 for v in need.values() if v)
    if not bad:
        return True
    for i in range(k, len(s)):
        for c, d in ((s[i], -1), (s[i - k], 1)):
            bad -= need[c] != 0
            need[c] += d
            bad += need[c] != 0
        if not bad:
            return True
    return False


pattern("Variable Size: Longest")


def longest_unique(s):
    last, start, best = {}, 0, 0
    for i, c in enumerate(s):
        start = max(start, last.get(c, -1) + 1)
        last[c] = i
        best = max(best, i - start + 1)
    return best


P("Longest Substring Without Repeating Characters", M,
  "Find the length of the longest contiguous part of s in which no character appears twice.",
  "s:s", "The length.", "1 ≤ |s| ≤ 100000\nLetters, digits and symbols, no spaces", longest_unique,
  [(("abcabcbb",), "3"), (("bbbbb",), "1"), (("pwwkew",), "3")],
  lambda r, n: (word(r, n, "abcdefgh1#"),), big=[(RepS("", "abcdefghijklmnopqrstuvwxyz", 3800),)],
  brute=lambda s: max(len(t) for t in subarrays(s) if len(set(t)) == len(t)))


def char_replace(s, k):
    cnt, l, top = Counter(), 0, 0
    for i, c in enumerate(s):
        cnt[c] += 1
        top = max(top, cnt[c])
        if i - l + 1 - top > k:
            cnt[s[l]] -= 1
            l += 1
    return len(s) - l


P("Longest Repeating Character Replacement", M,
  "You may change at most k characters of s to any other uppercase letter. Find the length of the "
  "longest contiguous block of one single letter you can obtain.",
  "s:s k:i", "The length.", "1 ≤ |s| ≤ 100000\n0 ≤ k ≤ |s|\nUppercase English letters", char_replace,
  [(("ABAB", 2), "4"), (("AABABBA", 1), "4")],
  lambda r, n: (word(r, n, "ABC"), r.randint(0, max(1, n // 4))),
  big=[(RepS("", "ABCD", 25000), 30000)],
  brute=lambda s, k: max(len(t) for t in subarrays(s) if len(t) - max(Counter(t).values()) <= k))

pattern("Variable Size: Shortest")


def min_sub(a, t):
    l = s = 0
    best = len(a) + 1
    for i, x in enumerate(a):
        s += x
        while s >= t:
            best = min(best, i - l + 1)
            s -= a[l]
            l += 1
    return best if best <= len(a) else 0


P("Minimum Size Subarray Sum", M,
  "All elements of nums are positive. Find the length of the shortest contiguous subarray whose sum "
  "is at least target. Print 0 if no subarray qualifies.",
  "nums:A target:i", "The shortest length, or 0.",
  N5 + "\n1 ≤ nums[i] ≤ 10000\n1 ≤ target ≤ 10^9", min_sub,
  [(([2, 3, 1, 2, 4, 3], 7), "2"), (([1, 1, 1], 11), "0")],
  lambda r, n: (arr(r, n, 1, 20), r.randint(1, 5 * n + 5)),
  edge=[([14], 2), ([1, 2, 3], 6), ([1, 2, 3], 7)],
  big=[(Rep([], [1, 2, 3, 4], 25000), 200000)],
  brute=lambda a, t: min((len(s) for s in subarrays(a) if sum(s) >= t), default=0))


def min_window(s, t):
    need, missing, l, best = Counter(t), len(t), 0, None
    for i, c in enumerate(s):
        missing -= need[c] > 0
        need[c] -= 1
        while not missing:
            if best is None or i - l + 1 < best[1] - best[0]:
                best = (l, i + 1)
            need[s[l]] += 1
            missing += need[s[l]] > 0
            l += 1
    return s[best[0]:best[1]] if best else "-1"


P("Minimum Window Substring", H,
  "Find the shortest contiguous part of s that contains every character of t, counting repeated "
  "characters as many times as they occur in t. If several parts are equally short, print the "
  "leftmost. If none exists, print -1.",
  "s:s t:s", "The shortest part, or -1.", "1 ≤ |s|, |t| ≤ 100000\nEnglish letters", min_window,
  [(("ADOBECODEBANC", "ABC"), "BANC"), (("a", "aa"), "-1")],
  lambda r, n: (word(r, n, "abcd"), word(r, r.randint(1, max(1, min(n // 2, 5))), "abcd")),
  big=[(RepS("x", "ab", 49000, "yab"), "yb")],
  brute=lambda s, t: min((w for w in subarrays(s) if not Counter(t) - Counter(w)), key=len, default="-1"))

pattern("Counting with At Most K")


def at_most(a, k):
    cnt, l, total = Counter(), 0, 0
    for i, x in enumerate(a):
        cnt[x] += 1
        while len(cnt) > k:
            cnt[a[l]] -= 1
            if not cnt[a[l]]:
                del cnt[a[l]]
            l += 1
        total += i - l + 1
    return total


P("Subarrays with K Different Integers", H,
  "Count the contiguous subarrays of nums that contain exactly k different values.",
  "nums:A k:i", "The number of subarrays. It may need a 64-bit integer.",
  "1 ≤ k ≤ n ≤ 100000\n1 ≤ nums[i] ≤ n", lambda a, k: at_most(a, k) - at_most(a, k - 1),
  [(([1, 2, 1, 2, 3], 2), "7"), (([1, 2, 1, 3, 4], 3), "3")],
  lambda r, n: (arr(r, n, 1, min(n, 6)), r.randint(1, min(n, 5))),
  big=[(Rep([], [1, 2, 3], 33000), 3)],
  brute=lambda a, k: sum(len(set(s)) == k for s in subarrays(a)))

pattern("Monotonic Deque")


def sliding_max(a, k):
    q, out = deque(), []
    for i, x in enumerate(a):
        while q and a[q[-1]] <= x:
            q.pop()
        q.append(i)
        if q[0] == i - k:
            q.popleft()
        if i >= k - 1:
            out.append(a[q[0]])
    return out


P("Sliding Window Maximum", H,
  "A window of k consecutive elements slides over nums from left to right, one step at a time. "
  "Print the maximum inside the window at every step. Aim for O(n) time.",
  "nums:A k:i", "n - k + 1 maxima, separated by spaces.",
  "1 ≤ k ≤ n ≤ 100000\n|nums[i]| ≤ 10000", sliding_max,
  [(([1, 3, -1, -3, 5, 3, 6, 7], 3), "3 3 5 5 6 7"), (([1], 1), "1")],
  lambda r, n: (arr(r, n), r.randint(1, n)),
  big=[(Rep([9], [8, 7, 6, 5, 4, 3, 2, 1], 12499), 99000)],
  brute=lambda a, k: [max(a[i:i + k]) for i in range(len(a) - k + 1)])

# ═════════════════════════════════════════════════════════════════════════════
topic("Stack")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Matching Pairs")


def valid_brackets(s):
    st = []
    for c in s:
        if c in "([{":
            st.append(c)
        elif not st or st.pop() + c not in ("()", "[]", "{}"):
            return False
    return not st


def gen_brackets(r, n):
    out, st = [], []
    for _ in range(n):
        if st and r.random() < .5:
            out.append({"(": ")", "[": "]", "{": "}"}[st.pop()])
        else:
            st.append(r.choice("([{"))
            out.append(st[-1])
    out += [{"(": ")", "[": "]", "{": "}"}[c] for c in reversed(st)]
    if r.random() < .4:
        out[r.randrange(len(out))] = r.choice("()[]{}")
    return ("".join(out),)


P("Valid Parentheses", E,
  "The string s holds only the characters ( ) [ ] { }. Decide whether every bracket is closed by "
  "the same kind of bracket and in the correct order.",
  "s:s", "true or false.", "1 ≤ |s| ≤ 100000", valid_brackets,
  [(("()[]{}",), "true"), (("(]",), "false"), (("([)]",), "false")],
  gen_brackets, edge=[("(",), ("]",), ("((",)])

pattern("Stack Design")


def min_stack(ops):
    st, out = [], []
    for op in ops:
        if op.startswith("push"):
            x = int(op.split()[1])
            st.append((x, min(x, st[-1][1]) if st else x))
        elif op == "pop":
            st.pop()
        else:
            out.append(st[-1][0 if op == "top" else 1])
    return lines(out)


def gen_min_stack(r, n):
    ops, size = ["push 0"], 1
    for _ in range(n):
        op = r.choice(["push", "push", "pop", "top", "min"])
        if op == "push" or not size:
            ops.append(f"push {r.randint(-30, 30)}")
            size += 1
        else:
            ops.append(op)
            size -= op == "pop"
    return (ops + (["min"] if size else ["push 1", "min"]),)


P("Min Stack", M,
  "Build a stack that can report its minimum in O(1). Process these operations:\n"
  "  push x   put x on top\n  pop      remove the top element\n  top      print the top element\n"
  "  min      print the smallest element in the stack\n"
  "pop, top and min are never used on an empty stack.",
  "ops:O", "The result of every top and min, one per line.",
  "1 ≤ operations ≤ 100000\n|x| ≤ 10^9", min_stack,
  [((["push -2", "push 0", "push -3", "min", "pop", "top", "min"],), "-3\n0\n-2")], gen_min_stack)

pattern("Expression Evaluation")


def rpn(tokens):
    st = []
    for t in tokens.split():
        if t in "+-*/":
            b, a = st.pop(), st.pop()
            st.append(a + b if t == "+" else a - b if t == "-" else a * b if t == "*"
                      else (abs(a) // abs(b)) * (1 if (a < 0) == (b < 0) else -1))
        else:
            st.append(int(t))
    return st[0]


def gen_rpn(r, n):
    def make(k):
        if k <= 1:
            v = r.randint(-9, 9)
            return str(v), v
        a = r.randint(1, k - 1)
        (x, vx), (y, vy) = make(a), make(k - a)
        ops = ["+", "-"] + (["*"] if abs(vx * vy) < 10 ** 6 else []) + (["/"] if vy else [])
        e = f"{x} {y} {r.choice(ops)}"
        return e, rpn(e)
    return (make(n)[0],)


P("Evaluate Reverse Polish Notation", M,
  "Evaluate an arithmetic expression written in postfix form, where each operator follows its two "
  "operands. The operators are + - * /. Division drops the fractional part (rounds toward zero) and "
  "never divides by zero.",
  "expression:l", "The value of the expression.",
  "1 ≤ tokens ≤ 10000, separated by single spaces\nEvery intermediate value fits in 32 bits", rpn,
  [(("2 1 + 3 *",), "9"), (("4 13 5 / +",), "6"), (("7 -3 /",), "-2")],
  gen_rpn, sizes=(1, 3, 5, 8, 15, 60, 300))


def calc(s):
    st, num, op = [], 0, "+"
    for i, c in enumerate(s + "+"):
        if c.isdigit():
            num = num * 10 + int(c)
        elif c != " ":
            if op == "+":
                st.append(num)
            elif op == "-":
                st.append(-num)
            elif op == "*":
                st.append(st.pop() * num)
            else:
                a = st.pop()
                st.append(abs(a) // num * (1 if a >= 0 else -1))
            num, op = 0, c
    return sum(st)


def gen_calc(r, n):
    s, run = str(r.randint(0, 30)), 0
    for _ in range(n):
        op = r.choice("+-*/" if run < 3 else "+-")
        run = run + 1 if op in "*/" else 0
        s += r.choice(["", " "]) + op + r.choice(["", " "]) + str(r.randint(1, 30))
    return (s,)


P("Basic Calculator II", M,
  "Evaluate an expression of non-negative integers and the operators + - * /, without parentheses. "
  "Multiplication and division bind tighter than addition and subtraction. Division rounds toward "
  "zero. Spaces may appear anywhere between tokens.",
  "expression:l", "The value of the expression.",
  "1 ≤ length ≤ 100000\nEvery intermediate value fits in 32 bits", calc,
  [(("3+2*2",), "7"), ((" 3/2 ",), "1"), (("14-3/2",), "13")], gen_calc)


def decode(s):
    st, cur, k = [], "", 0
    for c in s:
        if c.isdigit():
            k = k * 10 + int(c)
        elif c == "[":
            st.append((cur, k))
            cur, k = "", 0
        elif c == "]":
            prev, times = st.pop()
            cur = prev + cur * times
        else:
            cur += c
    return cur


def gen_decode(r, n):
    def make(k, d):
        s = ""
        while k > 0:
            if d and r.random() < .4:
                part = r.randint(1, k)
                s += f"{r.randint(1, 4)}[{make(part, d - 1)}]"
                k -= part
            else:
                s += r.choice("abcd")
                k -= 1
        return s
    return (make(min(n, 60), 3),)


P("Decode String", M,
  "In an encoded string, k[part] stands for part written k times. Parts can be nested. Print the "
  "decoded string.",
  "s:s", "The decoded string.",
  "1 ≤ |s| ≤ 1000\n1 ≤ k ≤ 300\nLowercase letters, digits and brackets\nThe decoded length is at most 100000",
  decode, [(("3[a]2[bc]",), "aaabcbc"), (("3[a2[c]]",), "accaccacc")], gen_decode, edge=[("12[z]",)])

pattern("Monotonic Stack")


def daily(a):
    out, st = [0] * len(a), []
    for i, x in enumerate(a):
        while st and a[st[-1]] < x:
            j = st.pop()
            out[j] = i - j
        st.append(i)
    return out


P("Daily Temperatures", M,
  "For each day, find how many days you must wait for a strictly warmer day. Use 0 when no later day "
  "is warmer.",
  "temperatures:A", "n waiting times, separated by spaces.", N5 + "\n30 ≤ temperatures[i] ≤ 100", daily,
  [(([73, 74, 75, 71, 69, 72, 76, 73],), "1 1 4 2 1 1 0 0"), (([30, 30],), "0 0")],
  lambda r, n: (arr(r, n, 30, 100),),
  brute=lambda a: [next((j - i for j in range(i + 1, len(a)) if a[j] > a[i]), 0) for i in range(len(a))])


def next_circ(a):
    n, st = len(a), []
    out = [-1] * n
    for i in range(2 * n):
        while st and a[st[-1]] < a[i % n]:
            out[st.pop()] = a[i % n]
        if i < n:
            st.append(i)
    return out


P("Next Greater Element in a Circular Array", M,
  "The array nums is circular. For each element, find the first strictly larger value met when "
  "moving forward from it, wrapping around once if needed. Use -1 when none exists.",
  "nums:A", "n values, separated by spaces.", N5 + "\n0 ≤ nums[i] ≤ 10^9", next_circ,
  [(([1, 2, 1],), "2 -1 2"), (([1, 2, 3, 4, 3],), "2 3 4 -1 4")],
  lambda r, n: (arr(r, n, 0, 30),),
  brute=lambda a: [next((x for x in a[i + 1:] + a[:i] if x > a[i]), -1) for i in range(len(a))])


def largest_rect(h):
    st, best = [], 0
    for i, x in enumerate(h + [0]):
        while st and h[st[-1]] >= x:
            y = h[st.pop()]
            best = max(best, y * (i - (st[-1] + 1 if st else 0)))
        st.append(i)
    return best


P("Largest Rectangle in Histogram", H,
  "A histogram has bars of width 1 with the given heights. Find the area of the largest rectangle "
  "that fits completely inside it.",
  "heights:A", "The largest area. It may need a 64-bit integer.", N5 + "\n0 ≤ heights[i] ≤ 10^6", largest_rect,
  [(([2, 1, 5, 6, 2, 3],), "10"), (([2, 4],), "4")],
  lambda r, n: (arr(r, n, 0, 15),), edge=[([0],), ([0, 0, 0],)],
  big=[(Rep([], [1000000], 100000),), (Rep([], [3, 4, 5, 6, 5], 20000),)],
  brute=lambda h: max(len(s) * min(s) for s in subarrays(h)))


def remove_k(s, k):
    st = []
    for c in s:
        while k and st and st[-1] > c:
            st.pop()
            k -= 1
        st.append(c)
    return "".join(st[:len(st) - k]).lstrip("0") or "0"


P("Remove K Digits", M,
  "Delete exactly k digits from the number num so that the remaining digits, in their original "
  "order, form the smallest possible number. Print it without leading zeros. Print 0 if nothing "
  "remains.",
  "num:s k:i", "The smallest number.", "1 ≤ k ≤ |num| ≤ 100000\nnum has no leading zeros", remove_k,
  [(("1432219", 3), "1219"), (("10200", 1), "200"), (("10", 2), "0")],
  lambda r, n: (str(r.randint(1, 9)) + word(r, n - 1, "0123456789"), r.randint(1, n)),
  sizes=(1, 3, 5, 8, 11, 60, 700),
  brute=lambda s, k: str(min(int("".join(c) or "0") for c in combinations(s, len(s) - k))))

pattern("Stack Simulation")


def asteroids(a):
    st = []
    for x in a:
        alive = True
        while alive and x < 0 and st and st[-1] > 0:
            alive = st[-1] < -x
            if st[-1] <= -x:
                st.pop()
        if alive:
            st.append(x)
    return st


P("Asteroid Collision", M,
  "Asteroids move along a line at the same speed. The absolute value is the size; positive ones move "
  "right and negative ones move left. When two meet, the smaller explodes; if they are equal, both "
  "explode. Asteroids moving in the same direction never meet. Print what is left after all "
  "collisions, or EMPTY.",
  "asteroids:A", "The remaining asteroids from left to right, or EMPTY.",
  N5 + "\n1 ≤ |asteroids[i]| ≤ 1000", asteroids,
  [(([5, 10, -5],), "5 10"), (([8, -8],), "EMPTY"), (([10, 2, -5],), "10")],
  lambda r, n: ([r.choice([-1, 1]) * r.randint(1, 20) for _ in range(n)],))

# ═════════════════════════════════════════════════════════════════════════════
topic("Binary Search")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Classic & Bounds")

P("Binary Search", E,
  "The values in nums are distinct and sorted in ascending order. Find the position of target, "
  "counted from 0, or print -1 if it is absent. Use O(log n) comparisons.",
  "nums:A target:i", "The position, or -1.", N5 + "\n|nums[i]|, |target| ≤ 10^9",
  lambda a, t: a.index(t) if t in a else -1,
  [(([-1, 0, 3, 5, 9, 12], 9), "4"), (([-1, 0, 3, 5, 9, 12], 2), "-1")],
  lambda r, n: (lambda a: (a, r.choice(a) if r.random() < .7 else r.randint(-50, 50)))(sorted(dis(r, n))),
  edge=[([5], 5), ([1, 2], 2), ([1, 2], 3)])

P("First and Last Position in a Sorted Array", M,
  "The array nums is sorted in non-decreasing order. Find the first and the last position of target, "
  "counted from 0. Print -1 -1 if it does not occur. Use O(log n) time.",
  "nums:A target:i", "Two positions, separated by a space.", N5 + "\n|nums[i]|, |target| ≤ 10^9",
  lambda a, t: [bisect.bisect_left(a, t), bisect.bisect_right(a, t) - 1] if t in a else [-1, -1],
  [(([5, 7, 7, 8, 8, 10], 8), "3 4"), (([5, 7, 7, 8, 8, 10], 6), "-1 -1")],
  lambda r, n: (sorted(arr(r, n, 0, max(2, n // 3))), r.randint(0, max(2, n // 3))),
  big=[(Rep([1], [7], 99998, [9]), 7)])

pattern("Rotated Array")


def rotated(r, n):
    a = sorted(dis(r, n))
    k = r.randrange(n)
    return a[k:] + a[:k]


P("Search in Rotated Sorted Array", M,
  "An ascending array of distinct values was rotated: some prefix was moved to the end. Find the "
  "position of target in the rotated array, counted from 0, or -1. Use O(log n) time.",
  "nums:A target:i", "The position, or -1.", N5 + "\n|nums[i]|, |target| ≤ 10^9",
  lambda a, t: a.index(t) if t in a else -1,
  [(([4, 5, 6, 7, 0, 1, 2], 0), "4"), (([4, 5, 6, 7, 0, 1, 2], 3), "-1")],
  lambda r, n: (lambda a: (a, r.choice(a) if r.random() < .75 else r.randint(-50, 50)))(rotated(r, n)),
  edge=[([3, 1], 1), ([1], 0)])

P("Find Minimum in Rotated Sorted Array", M,
  "An ascending array of distinct values was rotated by an unknown amount (possibly zero). Find its "
  "smallest value in O(log n) time.",
  "nums:A", "The smallest value.", N5 + "\n|nums[i]| ≤ 10^9", min,
  [(([3, 4, 5, 1, 2],), "1"), (([11, 13, 15, 17],), "11")], lambda r, n: (rotated(r, n),), edge=[([2, 1],)])

pattern("Peak Finding")


def mountain(r, n):
    a = sorted(dis(r, max(n, 1)))
    k = r.randint(0, len(a) - 1)
    top = a.pop()
    r.shuffle(a)
    return (sorted(a[:k]) + [top] + sorted(a[k:], reverse=True),)


P("Peak of a Mountain Array", M,
  "The array nums strictly increases up to one peak and then strictly decreases. The peak may also "
  "be the first or the last element. Find its position, counted from 0, in O(log n) time.",
  "nums:A", "The position of the peak.", N5 + "\n|nums[i]| ≤ 10^9", lambda a: a.index(max(a)),
  [(([0, 2, 5, 3, 1],), "2"), (([1, 2, 3],), "2"), (([9, 4],), "0")], mountain)

pattern("Matrix Search")


def gen_sorted_matrix(r, n):
    R, C = side(n), side(n) + r.randint(0, 2)
    v = sorted(dis(r, R * C, 0, 3000))
    g = [v[i * C:(i + 1) * C] for i in range(R)]
    return g, r.choice(v) if r.random() < .6 else r.randint(0, 3000)


P("Search a 2D Matrix", M,
  "Every row of the matrix is sorted in ascending order, and the first value of a row is larger than "
  "the last value of the row above. Decide whether target occurs, in O(log(rows · columns)) time.",
  "matrix:G target:i", "true or false.", "1 ≤ rows, columns ≤ 300\n|matrix[i][j]|, |target| ≤ 10^9",
  lambda g, t: any(t in row for row in g),
  [(([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 3), "true"),
   (([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 13), "false")], gen_sorted_matrix)

pattern("Binary Search on the Answer")


def least(lo, hi, ok):
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


P("Koko Eating Bananas", M,
  "There are n piles of bananas and h hours. Each hour, Koko picks one pile and eats up to k bananas "
  "from it; if the pile is smaller she stops for that hour. Find the smallest speed k that lets her "
  "finish every pile within h hours.",
  "piles:A h:i", "The smallest speed k.", "1 ≤ n ≤ h ≤ 10^9, n ≤ 100000\n1 ≤ piles[i] ≤ 10^9",
  lambda a, h: least(1, max(a), lambda k: sum((x + k - 1) // k for x in a) <= h),
  [(([3, 6, 7, 11], 8), "4"), (([30, 11, 23, 4, 20], 5), "30")],
  lambda r, n: (arr(r, n, 1, 60), r.randint(n, 4 * n)), edge=[([1000000000], 2), ([1000000000, 1000000000], 3)],
  brute=lambda a, h: next(k for k in range(1, 10 ** 10) if sum((x + k - 1) // k for x in a) <= h)
  if max(a) < 1000 else least(1, max(a), lambda k: sum((x + k - 1) // k for x in a) <= h))


def cows(a, c):
    a = sorted(a)

    def fits(d):
        last, used = a[0], 1
        for x in a:
            if x - last >= d:
                last, used = x, used + 1
        return used >= c
    return least(1, a[-1] - a[0] + 1, lambda d: not fits(d)) - 1


P("Aggressive Cows", M,
  "Stalls stand at the given positions on a line. Place c cows in different stalls so that the "
  "smallest distance between any two cows is as large as possible.",
  "stalls:A c:i", "The largest possible smallest distance.",
  "2 ≤ c ≤ n ≤ 100000\n0 ≤ stalls[i] ≤ 10^9, all different", cows,
  [(([1, 2, 8, 4, 9], 3), "3"), (([10, 1], 2), "9")],
  lambda r, n: (dis(r, max(2, n), 0, 5 * n + 9), r.randint(2, max(2, n))), sizes=(2, 3, 5, 8, 11, 60, 700),
  brute=lambda a, c: max(min(q - p for p, q in zip(s, s[1:])) for s in combinations(sorted(a), c)))


def split_sum(a, k):
    def ok(cap):
        parts, s = 1, 0
        for x in a:
            if s + x > cap:
                parts, s = parts + 1, 0
            s += x
        return parts <= k
    return least(max(a), sum(a), ok)


P("Split Array Largest Sum", H,
  "Cut nums into exactly k contiguous, non-empty parts so that the largest part sum is as small as "
  "possible.",
  "nums:A k:i", "The smallest possible largest sum. It may need a 64-bit integer.",
  "1 ≤ k ≤ n ≤ 100000\n0 ≤ nums[i] ≤ 10^6", split_sum,
  [(([7, 2, 5, 10, 8], 2), "18"), (([1, 2, 3, 4, 5], 2), "9")],
  lambda r, n: (arr(r, n, 0, 30), r.randint(1, n)), sizes=(1, 3, 5, 8, 11, 60, 700),
  big=[(Rep([], [1000000, 5, 77], 33333), 7)],
  brute=lambda a, k: min(max(sum(a[i:j]) for i, j in zip((0,) + c, c + (len(a),)))
                         for c in combinations(range(1, len(a)), k - 1)))

pattern("Partition of Two Arrays")


def median2(a, b):
    m = sorted(a + b)
    n = len(m)
    return f"{(m[(n - 1) // 2] + m[n // 2]) / 2:.1f}"


P("Median of Two Sorted Arrays", H,
  "Both arrays are sorted in non-decreasing order. Find the median of all their values together. If "
  "the total count is even, the median is the mean of the two middle values. Aim for "
  "O(log(min(n, m))) time.",
  "a:A b:A", "The median with exactly one digit after the decimal point.",
  "1 ≤ n, m ≤ 100000\n|values| ≤ 10^6", median2,
  [(([1, 3], [2]), "2.0"), (([1, 2], [3, 4]), "2.5")],
  lambda r, n: (sorted(arr(r, n)), sorted(arr(r, r.randint(1, n)))), edge=[([1], [2, 3, 4, 5]), ([-1, 0], [0, 0])])

pattern("Binary Search on Values")

P("Kth Smallest Element in a Sorted Matrix", M,
  "Every row and every column of a square matrix is sorted in non-decreasing order. Find the k-th "
  "smallest value, counting duplicates.",
  "matrix:G k:i", "The k-th smallest value.", "1 ≤ side ≤ 300\n1 ≤ k ≤ side²\n|matrix[i][j]| ≤ 10^9",
  lambda g, k: sorted(x for row in g for x in row)[k - 1],
  [(([[1, 5, 9], [10, 11, 13], [12, 13, 15]], 8), "13"), (([[-5]], 1), "-5")],
  lambda r, n: (lambda s: ([list(c) for c in zip(*[sorted(c) for c in
                zip(*[sorted(row) for row in grid(r, s, s, range(-40, 80))])])], r.randint(1, s * s)))(side(n)))

# ═════════════════════════════════════════════════════════════════════════════
topic("Linked List")
# ═════════════════════════════════════════════════════════════════════════════
NL = "1 ≤ nodes ≤ 100000\n|values| ≤ 10^9"
pattern("In-place Reversal")

P("Reverse Linked List", E,
  "Build a singly linked list from the input, reverse it by changing its links, and print it.",
  "list:L", "The values from the new head to the tail.", NL, lambda a: a[::-1],
  [(([1, 2, 3, 4, 5],), "5 4 3 2 1"), (([7],), "7")], lambda r, n: (arr(r, n),))

P("Reverse a Sublist", M,
  "Reverse only the nodes from position left to position right (counted from 1, both included) and "
  "leave the others where they are. Do it in one pass.",
  "list:L left:i right:i", "The values of the resulting list.", NL + "\n1 ≤ left ≤ right ≤ nodes",
  lambda a, l, r: a[:l - 1] + a[l - 1:r][::-1] + a[r:],
  [(([1, 2, 3, 4, 5], 2, 4), "1 4 3 2 5"), (([5], 1, 1), "5")],
  lambda r, n: (arr(r, n), *sorted((r.randint(1, n), r.randint(1, n)))), edge=[([3, 5], 1, 2)])

P("Reverse Nodes in K-Group", H,
  "Take the list k nodes at a time and reverse each full group. If fewer than k nodes remain at the "
  "end, leave them in their original order. Use O(1) extra memory.",
  "list:L k:i", "The values of the resulting list.", NL + "\n1 ≤ k ≤ nodes",
  lambda a, k: sum((a[i:i + k][::-1] if i + k <= len(a) else a[i:] for i in range(0, len(a), k)), []),
  [(([1, 2, 3, 4, 5], 2), "2 1 4 3 5"), (([1, 2, 3, 4, 5], 3), "3 2 1 4 5")],
  lambda r, n: (arr(r, n), r.randint(1, min(n, 9))))

pattern("Fast & Slow Pointers")

P("Middle of the Linked List", E,
  "Print the list starting from its middle node. If there are two middle nodes, start from the "
  "second. Find it in one pass.",
  "list:L", "The values from the middle node to the tail.", NL, lambda a: a[len(a) // 2:],
  [(([1, 2, 3, 4, 5],), "3 4 5"), (([1, 2, 3, 4, 5, 6],), "4 5 6")], lambda r, n: (arr(r, n),))

P("Linked List Cycle Start", M,
  "The tail of the list may link back to an earlier node. The input gives the 0-based position pos "
  "of that node, or -1 when the tail links to nothing. Build the list, then find the value of the "
  "node where the cycle begins by following links only, with O(1) extra memory.",
  "list:L pos:i", "The value of the first node of the cycle, or NONE.", NL + "\n-1 ≤ pos < nodes",
  lambda a, p: a[p] if p >= 0 else "NONE",
  [(([3, 2, 0, -4], 1), "2"), (([1, 2], -1), "NONE")],
  lambda r, n: (arr(r, n), r.randint(-1, n - 1)), edge=[([1], 0)])


def gen_dup(r, n):
    n = max(n, 1)
    x = r.randint(1, n)
    a = r.sample(range(1, n + 1), n) + [x]
    if n > 3 and r.random() < .5:
        i = r.randrange(n)
        a[i] = x
    r.shuffle(a)
    return (a,)


P("Find the Duplicate Number", M,
  "The array nums has n + 1 elements, each between 1 and n. Exactly one value occurs more than once "
  "(it may occur several times). Find it without changing the array and with O(1) extra memory. "
  "Hint: read i → nums[i] as links of a list.",
  "nums:A", "The repeated value.", "2 ≤ length ≤ 100001", lambda a: Counter(a).most_common(1)[0][0],
  [(([1, 3, 4, 2, 2],), "2"), (([3, 1, 3, 4, 2],), "3"), (([3, 3, 3, 3, 3],), "3")], gen_dup)

pattern("Merging")

P("Merge Two Sorted Lists", E,
  "Both lists are sorted in non-decreasing order. Join their nodes into one sorted list.",
  "a:L b:L", "The merged list.", NL, lambda a, b: sorted(a + b),
  [(([1, 2, 4], [1, 3, 4]), "1 1 2 3 4 4"), (([5], [1]), "1 5")],
  lambda r, n: (sorted(arr(r, n)), sorted(arr(r, r.randint(1, n)))))

P("Sort List", M,
  "Sort a linked list in ascending order in O(n log n) time, by relinking nodes (merge sort).",
  "list:L", "The sorted list.", NL, sorted,
  [(([4, 2, 1, 3],), "1 2 3 4"), (([-1, 5, 3, 4, 0],), "-1 0 3 4 5")], lambda r, n: (arr(r, n),))

pattern("Dummy Node & Gap Pointers")

P("Remove Nth Node From End of List", M,
  "Remove the k-th node counted from the end of the list, in one pass. Print EMPTY if the list "
  "becomes empty.",
  "list:L k:i", "The remaining values, or EMPTY.", NL + "\n1 ≤ k ≤ nodes",
  lambda a, k: a[:len(a) - k] + a[len(a) - k + 1:],
  [(([1, 2, 3, 4, 5], 2), "1 2 3 5"), (([1], 1), "EMPTY")],
  lambda r, n: (arr(r, n), r.randint(1, n)), edge=[([1, 2], 2)])


def add_lists(a, b):
    s = str(int("".join(map(str, a[::-1]))) + int("".join(map(str, b[::-1]))))
    return [int(c) for c in s[::-1]]


def digits(r, n):
    return arr(r, n - 1, 0, 9) + [r.randint(1, 9)]


P("Add Two Numbers as Lists", M,
  "Two positive integers are stored as linked lists of digits, least significant digit first. Add "
  "them and print the sum in the same form.",
  "a:L b:L", "The digits of the sum, least significant first.",
  "1 ≤ nodes ≤ 1000\nEach value is a digit; the last digit of a list is not 0", add_lists,
  [(([2, 4, 3], [5, 6, 4]), "7 0 8"), (([9, 9, 9], [1]), "0 0 0 1")],
  lambda r, n: (digits(r, n), digits(r, r.randint(1, n))))


def reorder(a):
    q, out = deque(a), []
    while q:
        out.append(q.popleft())
        if q:
            out.append(q.pop())
    return out


P("Reorder List", M,
  "Reorder a list v1, v2, ..., vn into v1, vn, v2, v(n-1), v3, ... by relinking nodes: find the "
  "middle, reverse the second half, then merge.",
  "list:L", "The reordered list.", NL, reorder,
  [(([1, 2, 3, 4],), "1 4 2 3"), (([1, 2, 3, 4, 5],), "1 5 2 4 3")], lambda r, n: (arr(r, n),))
