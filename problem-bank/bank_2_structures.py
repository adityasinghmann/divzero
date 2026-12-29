"""Binary trees, BST, tries, heaps, backtracking, graphs."""
import heapq
import sys
from collections import Counter, defaultdict, deque
from itertools import combinations, permutations, product

from core import *

sys.setrecursionlimit(20000)
E, M, H = "EASY", "MEDIUM", "HARD"
NT = "1 ≤ nodes ≤ 10000\n|values| ≤ 10^6"
ND = "1 ≤ nodes ≤ 10000\n0 ≤ values ≤ 10^6, all different"
INF = float("inf")


def on(f):
    """Lets a solution take the parsed tree instead of the tokens."""
    return lambda t, *rest: f(build(t), *rest)


def one_tree(r, n):
    return (tree(r, n),)


# ═════════════════════════════════════════════════════════════════════════════
topic("Binary Trees")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Depth-First: Bottom-up")


def depth(x):
    return 1 + max(depth(x.l), depth(x.r)) if x else 0


P("Maximum Depth of Binary Tree", E,
  "Find how many nodes lie on the longest path from the root down to a leaf.",
  "root:T", "The depth.", NT, on(depth),
  [(([3, 9, 20, None, None, 15, 7],), "3"), (([1, None, 2],), "2")], one_tree)


def diameter(root):
    best = 0

    def go(x):
        nonlocal best
        if not x:
            return 0
        a, b = go(x.l), go(x.r)
        best = max(best, a + b)
        return 1 + max(a, b)
    go(root)
    return best


P("Diameter of Binary Tree", E,
  "The diameter is the number of edges on the longest path between any two nodes. The path does not "
  "have to pass through the root. Find it.",
  "root:T", "The diameter.", NT, on(diameter),
  [(([1, 2, 3, 4, 5],), "3"), (([1],), "0")], one_tree,
  brute=on(lambda root: max(depth(x.l) + depth(x.r) for x in nodes(root))))

P("Balanced Binary Tree", E,
  "A tree is height-balanced when, at every node, the depths of the left and right subtrees differ by "
  "at most 1. Decide whether the tree is height-balanced.",
  "root:T", "true or false.", NT, on(lambda root: all(abs(depth(x.l) - depth(x.r)) < 2 for x in nodes(root))),
  [(([3, 9, 20, None, None, 15, 7],), "true"), (([1, 2, 2, 3, 3, None, None, 4, 4],), "false")],
  lambda r, n: (tree(r, n) if n % 2 else list(range(1, n + 1)),), sizes=(1, 3, 4, 5, 6, 8, 60, 700),
  edge=[([1, 2, None, 3],), ([1, None, 2, None, 3],), ([-7, -17, None, -18, None, -7, 2],),
        ([11, None, 15, None, 3, None, -6, None, 9],), ([10, 6, 5, None, None, None, 14, None, 16],)])


def max_path(root):
    best = -INF

    def go(x):
        nonlocal best
        if not x:
            return 0
        a, b = max(0, go(x.l)), max(0, go(x.r))
        best = max(best, x.v + a + b)
        return x.v + max(a, b)
    go(root)
    return best


def all_path_sums(root):
    """Every path, found from each start node in the undirected tree."""
    adj = defaultdict(list)
    for x in nodes(root):
        for c in (x.l, x.r):
            if c:
                adj[x].append(c)
                adj[c].append(x)

    def go(x, parent, s):
        yield s + x.v
        for y in adj[x]:
            if y is not parent:
                yield from go(y, x, s + x.v)
    return max(s for x in nodes(root) for s in go(x, None, 0))


P("Binary Tree Maximum Path Sum", H,
  "A path is a chain of connected nodes that uses each node at most once; it may start and end "
  "anywhere. Find the largest sum of values on a non-empty path.",
  "root:T", "The largest sum.", NT, on(max_path),
  [(([1, 2, 3],), "6"), (([-10, 9, 20, None, None, 15, 7],), "42"), (([-3],), "-3")], one_tree,
  brute=on(all_path_sums))


def lca(root, p, q):
    def go(x):
        if not x or x.v in (p, q):
            return x
        a, b = go(x.l), go(x.r)
        return x if a and b else a or b
    return go(root).v


def pick_two(make):
    def gen(r, n):
        t = make(r, max(n, 2))
        return (t, *r.sample([x for x in t if x is not None], 2))
    return gen


P("Lowest Common Ancestor", M,
  "All values in the tree are different. Find the deepest node that has both the node p and the node "
  "q in its subtree. A node belongs to its own subtree.",
  "root:T p:i q:i", "The value of that node.", "2 ≤ nodes ≤ 10000\nAll values differ\np ≠ q, both present",
  on(lca), [(([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1), "3"),
            (([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4), "5")], pick_two(tree_distinct))

pattern("Depth-First: Compare & Transform")


def invert(x):
    return Node(x.v, invert(x.r), invert(x.l)) if x else None


P("Invert Binary Tree", E,
  "Mirror the tree: swap the left and right child of every node.",
  "root:T", "The mirrored tree in level order, in the input format but without the count. Do not print "
  "null tokens after the last node.", NT, on(lambda root: level(invert(root))),
  [(([4, 2, 7, 1, 3, 6, 9],), "4 7 2 9 6 3 1"), (([1, 2],), "1 null 2")], one_tree)


def mirror(a, b):
    return a is b if not (a and b) else a.v == b.v and mirror(a.l, b.r) and mirror(a.r, b.l)


def gen_sym(r, n):
    half = shape(r, arr(r, max(1, n // 2), 0, 3))
    root = Node(1, half, invert(half))
    if r.random() < .5:
        r.choice(list(nodes(root.r))).v += 1
    return (level(root),)


P("Symmetric Tree", E,
  "Decide whether the tree is its own mirror image around the vertical line through the root.",
  "root:T", "true or false.", NT, on(lambda root: mirror(root.l, root.r)),
  [(([1, 2, 2, 3, 4, 4, 3],), "true"), (([1, 2, 2, None, 3, None, 3],), "false")], gen_sym, edge=[([1],)])


def same(a, b):
    return a is b if not (a and b) else a.v == b.v and same(a.l, b.l) and same(a.r, b.r)


def gen_sub(r, n):
    root = shape(r, arr(r, n, 0, 2))
    sub = build(level(r.choice(list(nodes(root)))))
    if r.random() < .4:
        r.choice(list(nodes(sub))).v = 3
    return level(root), level(sub)


P("Subtree of Another Tree", E,
  "Decide whether some node of root, together with all of its descendants, forms a tree identical to "
  "sub in both shape and values.",
  "root:T sub:T", "true or false.", "1 ≤ nodes of each tree ≤ 2000\n|values| ≤ 10000",
  lambda a, b: (lambda s: any(same(x, s) for x in nodes(build(a))))(build(b)),
  [(([3, 4, 5, 1, 2], [4, 1, 2]), "true"), (([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]), "false")],
  gen_sub)

pattern("Path Sum with Prefix Map")


def path_sum3(root, k):
    seen = Counter({0: 1})

    def go(x, s):
        if not x:
            return 0
        s += x.v
        total = seen[s - k]
        seen[s] += 1
        total += go(x.l, s) + go(x.r, s)
        seen[s] -= 1
        return total
    return go(root, 0)


def path_sum3_brute(root, k):
    def down(x, s):
        return 0 if not x else (s + x.v == k) + down(x.l, s + x.v) + down(x.r, s + x.v)
    return sum(down(x, 0) for x in nodes(root))


P("Path Sum III", M,
  "Count the downward paths whose values add up to target. A path may start and end at any node but "
  "may only go from parent to child.",
  "root:T target:i", "The number of paths.", NT, on(path_sum3),
  [(([10, 5, -3, 3, 2, None, 11, 3, -2, None, 1], 8), "3"), (([1, 1, 1], 2), "2")],
  lambda r, n: (tree(r, n, -4, 4), r.randint(-4, 4)), brute=on(path_sum3_brute))

pattern("Breadth-First (Level Order)")


def levels(root):
    out, row = [], [root]
    while row:
        out.append([x.v for x in row])
        row = [c for x in row for c in (x.l, x.r) if c]
    return out


P("Binary Tree Level Order Traversal", M,
  "Print the tree level by level, from the root down, each level from left to right.",
  "root:T", "One level per line, values separated by spaces.", NT, on(levels),
  [(([3, 9, 20, None, None, 15, 7],), "3\n9 20\n15 7"), (([1],), "1")], one_tree)

P("Binary Tree Zigzag Level Order Traversal", M,
  "Print the tree level by level. Print the root's level from left to right, the next one from right "
  "to left, and keep alternating.",
  "root:T", "One level per line.", NT, on(lambda t: [v[::-1] if i % 2 else v for i, v in enumerate(levels(t))]),
  [(([3, 9, 20, None, None, 15, 7],), "3\n20 9\n15 7")], one_tree)

P("Binary Tree Right Side View", M,
  "Imagine standing to the right of the tree. Print the values you can see: the last node of each "
  "level, from top to bottom.",
  "root:T", "The visible values, separated by spaces.", NT, on(lambda t: [v[-1] for v in levels(t)]),
  [(([1, 2, 3, None, 5, None, 4],), "1 3 4"), (([1, 2],), "1 2")], one_tree)


def vertical(root):
    cols, q = defaultdict(list), deque([(root, 0)])
    while q:
        x, c = q.popleft()
        cols[c].append(x.v)
        if x.l:
            q.append((x.l, c - 1))
        if x.r:
            q.append((x.r, c + 1))
    return [cols[c] for c in sorted(cols)]


P("Binary Tree Vertical Order Traversal", M,
  "The root is in column 0. A left child is one column to the left of its parent and a right child one "
  "column to the right. Print the columns from left to right. Within a column, go from top to bottom, "
  "and list nodes of the same level from left to right.",
  "root:T", "One column per line.", NT, on(vertical),
  [(([3, 9, 8, 4, 0, 1, 7],), "4\n9\n3 0 1\n8\n7")], one_tree)

pattern("Traversal & Construction")


def inorder(x):
    return inorder(x.l) + [x.v] + inorder(x.r) if x else []


P("Binary Tree Inorder Traversal", E,
  "Print the values in inorder: left subtree, node, right subtree. Try it with an explicit stack "
  "instead of recursion.",
  "root:T", "The values, separated by spaces.", NT, on(inorder),
  [(([1, None, 2, 3],), "1 3 2"), (([2, 1, 3],), "1 2 3")], one_tree)


def preorder(x):
    return [x.v] + preorder(x.l) + preorder(x.r) if x else []


def from_pre_in(pre, ino):
    if not pre:
        return None
    k = ino.index(pre[0])
    return Node(pre[0], from_pre_in(pre[1:k + 1], ino[:k]), from_pre_in(pre[k + 1:], ino[k + 1:]))


P("Build Tree from Preorder and Inorder", M,
  "You are given the preorder and the inorder traversal of a binary tree whose values are all "
  "different. Rebuild the tree.",
  "preorder:A inorder:A", "The tree in level order, with null for a missing child and no null tokens "
  "after the last node.", ND, lambda a, b: level(from_pre_in(a, b)),
  [(([3, 9, 20, 15, 7], [9, 3, 15, 20, 7]), "3 9 20 null null 15 7")],
  lambda r, n: (lambda t: (preorder(t), inorder(t)))(build(tree_distinct(r, n))))

# ═════════════════════════════════════════════════════════════════════════════
topic("Binary Search Trees")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Ordering Property")


def is_bst(t):
    v = inorder(t)
    return all(a < b for a, b in zip(v, v[1:]))


def gen_maybe_bst(r, n):
    t = build(bst(r, n))
    if r.random() < .5:
        r.choice(list(nodes(t))).v = r.randint(0, 1000)
    return (level(t),)


P("Validate Binary Search Tree", M,
  "In a valid binary search tree, every value in a node's left subtree is strictly smaller than the "
  "node and every value in its right subtree is strictly larger. Decide whether the tree is valid.",
  "root:T", "true or false.", "1 ≤ nodes ≤ 10000\nValues fit in a 32-bit signed integer", on(is_bst),
  [(([2, 1, 3],), "true"), (([5, 1, 4, None, None, 3, 6],), "false"), (([5, 4, 6, None, None, 3, 7],), "false")],
  gen_maybe_bst, edge=[([1, 1],), ([2147483647],), ([-2147483648, None, 2147483647],)])

P("Kth Smallest Element in a BST", M,
  "Find the k-th smallest value of a binary search tree.",
  "root:T k:i", "The k-th smallest value.", ND + "\n1 ≤ k ≤ nodes", on(lambda t, k: inorder(t)[k - 1]),
  [(([3, 1, 4, None, 2], 1), "1"), (([5, 3, 6, 2, 4, None, None, 1], 3), "3")],
  lambda r, n: (bst(r, n), r.randint(1, n)))

P("Lowest Common Ancestor of a BST", M,
  "Find the deepest node of a binary search tree that has both p and q in its subtree (a node belongs "
  "to its own subtree). Use the ordering so that only one root-to-node path is visited.",
  "root:T p:i q:i", "The value of that node.", "2 ≤ nodes ≤ 10000\nAll values differ\np ≠ q, both present",
  on(lca), [(([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8), "6"),
            (([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4), "2")], pick_two(bst))

pattern("Construction & Update")


def to_bst(a):
    if not a:
        return None
    m = (len(a) - 1) // 2
    return Node(a[m], to_bst(a[:m]), to_bst(a[m + 1:]))


P("Sorted Array to Height-Balanced BST", E,
  "Build a height-balanced binary search tree from a strictly increasing array. To make the answer "
  "unique, always take the middle element as the root; when there are two middle elements take the "
  "left one. Apply the same rule to both halves.",
  "nums:A", "The tree in level order, with null for a missing child and no null tokens after the last "
  "node.", "1 ≤ n ≤ 10000\n|nums[i]| ≤ 10^6", lambda a: level(to_bst(a)),
  [(([-10, -3, 0, 5, 9],), "0 -10 5 null -3 null 9"), (([1, 3],), "1 null 3")],
  lambda r, n: (sorted(dis(r, n)),))


def bst_delete(x, k):
    if not x:
        return None
    if k < x.v:
        x.l = bst_delete(x.l, k)
    elif k > x.v:
        x.r = bst_delete(x.r, k)
    elif not x.l or not x.r:
        return x.l or x.r
    else:
        s = x.r
        while s.l:
            s = s.l
        x.v = s.v
        x.r = bst_delete(x.r, s.v)
    return x


P("Delete Node in a BST", M,
  "Delete the value key from a binary search tree, if present. To make the answer unique: a node with "
  "at most one child is replaced by that child; a node with two children takes the value of its inorder "
  "successor (the smallest value in its right subtree), and the successor is then deleted from there.",
  "root:T key:i", "The tree in level order, with null for a missing child and no null tokens after the "
  "last node. Print EMPTY for an empty tree.", ND, on(lambda t, k: (lambda x: level(x) if x else [])(bst_delete(t, k))),
  [(([5, 3, 6, 2, 4, None, 7], 3), "5 4 6 2 null null 7"), (([5, 3, 6], 9), "5 3 6")],
  lambda r, n: (lambda t: (t, r.choice([x for x in t if x is not None])))(bst(r, n)), edge=[([1], 1)])

# ═════════════════════════════════════════════════════════════════════════════
topic("Tries")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Prefix Tree")


def trie_ops(ops):
    words, out = set(), []
    for op in ops:
        kind, w = op.split()
        if kind == "insert":
            words.add(w)
        elif kind == "search":
            out.append(w in words)
        else:
            out.append(any(x.startswith(w) for x in words))
    return lines(out)


def gen_trie(r, n):
    return ([f"insert {word(r, 3)}"] + [f"{r.choice(['insert', 'search', 'prefix'])} {word(r, r.randint(1, 5))}"
                                       for _ in range(n)] + ["search abc"],)


P("Implement Trie", M,
  "Build a prefix tree and process these operations:\n  insert w   store the word w\n"
  "  search w   print true if exactly w was stored\n"
  "  prefix w   print true if some stored word starts with w\nPrint false otherwise.",
  "ops:O", "The result of every search and prefix, one per line.",
  "1 ≤ operations ≤ 30000\n1 ≤ |w| ≤ 200, lowercase letters", trie_ops,
  [((["insert apple", "search apple", "search app", "prefix app", "insert app", "search app"],),
    "true\nfalse\ntrue\ntrue")], gen_trie)


def wild_ops(ops):
    words, out = set(), []
    for op in ops:
        kind, w = op.split()
        if kind == "add":
            words.add(w)
        else:
            out.append(any(len(x) == len(w) and all(b in (".", a) for a, b in zip(x, w)) for x in words))
    return lines(out)


P("Word Dictionary with Wildcards", M,
  "Process these operations:\n  add w      store the word w\n"
  "  search p   print true if a stored word matches p, otherwise false\n"
  "In a pattern p, a dot matches any single letter.",
  "ops:O", "The result of every search, one per line.",
  "1 ≤ operations ≤ 10000\n1 ≤ length ≤ 25\nLowercase letters; at most 2 dots per pattern", wild_ops,
  [((["add bad", "add dad", "add mad", "search pad", "search bad", "search .ad", "search b.."],),
    "false\ntrue\ntrue\ntrue")],
  lambda r, n: ([f"add {word(r, 3)}"] + [
      f"add {word(r, r.randint(1, 5))}" if r.random() < .5 else
      "search " + "".join("." if i in (1, 3) and r.random() < .5 else c
                          for i, c in enumerate(word(r, r.randint(1, 5)))) for _ in range(n)] + ["search a.c"],))

pattern("Trie with Grid Search")


def word_exists(b, w):
    R, C = len(b), len(b[0])

    def go(i, j, k, used):
        if b[i][j] != w[k]:
            return False
        if k == len(w) - 1:
            return True
        used = used | {(i, j)}
        return any(0 <= x < R and 0 <= y < C and (x, y) not in used and go(x, y, k + 1, used)
                   for x, y in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)))
    return any(go(i, j, 0, frozenset()) for i in range(R) for j in range(C))


def grid_word(r, b, n):
    """Follows a random path through the board, so that many words really occur."""
    R, C = len(b), len(b[0])
    x, y = r.randrange(R), r.randrange(C)
    seen, w = {(x, y)}, b[x][y]
    for _ in range(n - 1):
        opts = [(x + d, y + e) for d, e in ((0, 1), (1, 0), (0, -1), (-1, 0))
                if 0 <= x + d < R and 0 <= y + e < C and (x + d, y + e) not in seen]
        if not opts:
            break
        x, y = r.choice(opts)
        seen.add((x, y))
        w += b[x][y]
    return w


def gen_ws2(r, n):
    s = side(n, 12)
    b = grid(r, s, s, "abcd")
    ws = {grid_word(r, b, r.randint(1, 6)) for _ in range(min(n, 40))} | {word(r, 4, "abcd") for _ in range(min(n, 40))}
    ws = sorted(ws)
    r.shuffle(ws)
    return b, ws


P("Word Search II", H,
  "A word can be spelled on the board if its letters lie on a path of side-by-side cells (up, down, "
  "left, right) that uses no cell twice. Find every listed word that can be spelled.",
  "board:C words:W", "The words found, in alphabetical order, one per line. Print EMPTY if there are none.",
  "1 ≤ rows, columns ≤ 12\n1 ≤ words ≤ 30000, all different\n1 ≤ length ≤ 10, lowercase letters",
  lambda b, ws: lines(sorted(w for w in ws if word_exists(b, w))),
  [((["oaan", "etae", "ihkr", "iflv"], ["oath", "pea", "eat", "rain"]), "eat\noath"),
   ((["ab", "cd"], ["abcb"]), "EMPTY")], gen_ws2, sizes=(1, 3, 5, 8, 15, 60, 140))

pattern("Bitwise Trie")


def max_xor(a):
    best = 0
    for b in reversed(range(31)):
        seen = {x >> b for x in a}
        want = best * 2 + 1
        best = want if any(want ^ x in seen for x in seen) else best * 2
    return best


P("Maximum XOR of Two Numbers", M,
  "Find the largest value of nums[i] XOR nums[j] over all pairs (i may equal j).",
  "nums:A", "The largest XOR.", "1 ≤ n ≤ 100000\n0 ≤ nums[i] < 2^31", max_xor,
  [(([3, 10, 5, 25, 2, 8],), "28"), (([0],), "0")],
  lambda r, n: (arr(r, n, 0, r.choice([20, 1000, 2 ** 31 - 1])),), brute=lambda a: max(x ^ y for x in a for y in a),
  big=[(Rep([2147483647], [1023, 512, 7, 90], 24999),)])

# ═════════════════════════════════════════════════════════════════════════════
topic("Heap & Priority Queue")
# ═════════════════════════════════════════════════════════════════════════════
pattern("Top K Elements")

P("Kth Largest Element in an Array", M,
  "Find the k-th largest element of nums, counting duplicates. Solve it without fully sorting: use a "
  "heap of size k, or quickselect.",
  "nums:A k:i", "The k-th largest element.", "1 ≤ k ≤ n ≤ 100000\n|nums[i]| ≤ 10^9",
  lambda a, k: sorted(a)[-k],
  [(([3, 2, 1, 5, 6, 4], 2), "5"), (([3, 2, 3, 1, 2, 4, 5, 5, 6], 4), "4")],
  lambda r, n: (arr(r, n), r.randint(1, n)), big=[(Rep([], [5, 1, 4, 2, 3], 20000), 50000)])

P("K Closest Points to Origin", M,
  "Find the k points nearest to (0, 0) by straight-line distance. When distances are equal, prefer the "
  "smaller x, then the smaller y.",
  "points:E k:i", "The k points, nearest first, one \"x y\" per line.",
  "1 ≤ k ≤ points ≤ 100000\n|x|, |y| ≤ 10000",
  lambda p, k: sorted(p, key=lambda t: (t[0] ** 2 + t[1] ** 2, t))[:k],
  [(([(1, 3), (-2, 2)], 1), "-2 2"), (([(3, 3), (5, -1), (-2, 4)], 2), "3 3\n-2 4")],
  lambda r, n: ([tuple(arr(r, 2, -20, 20)) for _ in range(n)], r.randint(1, n)), hint="points=x y")

pattern("K-way Merge")

P("Merge K Sorted Lists", H,
  "Merge k sorted lists into one sorted list, using a heap that holds the current head of each list.\n\n"
  "Each input line describes one list: its length followed by its values.",
  "lists:E", "All values in non-decreasing order, separated by spaces. Print EMPTY if every list is empty.",
  "1 ≤ k ≤ 10000\n0 ≤ total number of values ≤ 100000\n|values| ≤ 10^9",
  lambda ls: sorted(x for l in ls for x in l[1:]),
  [(([[3, 1, 4, 5], [3, 1, 3, 4], [2, 2, 6]],), "1 1 2 3 4 4 5 6"), (([[0]],), "EMPTY")],
  lambda r, n: ([(lambda k: [k] + sorted(arr(r, k)))(r.randint(0, 6)) for _ in range(n)],),
  hint="lists=length, then that many values")

pattern("Two Heaps")


def medians(a):
    lo, hi, out = [], [], []
    for x in a:
        heapq.heappush(hi, -heapq.heappushpop(lo, -x))
        if len(hi) > len(lo):
            heapq.heappush(lo, -heapq.heappop(hi))
        out.append(f"{-lo[0] if len(lo) > len(hi) else (hi[0] - lo[0]) / 2:.1f}")
    return lines(out)


def medians_brute(a):
    out = []
    for i in range(1, len(a) + 1):
        s = sorted(a[:i])
        out.append(f"{(s[(i - 1) // 2] + s[i // 2]) / 2:.1f}")
    return "\n".join(out)


P("Median of a Data Stream", H,
  "Numbers arrive one at a time. After each arrival, print the median of everything seen so far. For "
  "an even count, the median is the mean of the two middle values.",
  "nums:A", "n medians, one per line, each with exactly one digit after the decimal point.",
  "1 ≤ n ≤ 50000\n|nums[i]| ≤ 100000", medians, [(([1, 2, 3],), "1.0\n1.5\n2.0")],
  lambda r, n: (arr(r, n, 0, 60),), brute=medians_brute)

pattern("Greedy with a Heap")


def scheduler(s, n):
    c = Counter(s).values()
    top = max(c)
    return max(len(s), (top - 1) * (n + 1) + sum(v == top for v in c))


def scheduler_sim(s, n):
    left, ready, t = Counter(s), defaultdict(int), 0
    while left:
        ok = [c for c in left if ready[c] <= t]
        if ok:
            c = max(ok, key=lambda x: left[x])
            left[c] -= 1
            ready[c] = t + n + 1
            if not left[c]:
                del left[c]
        t += 1
    return t


P("Task Scheduler", M,
  "Each letter of tasks is a job that takes one unit of time. Jobs may run in any order, but two jobs "
  "with the same letter need at least n units between them. In each unit the processor runs one job "
  "or idles. Find the shortest total time.",
  "tasks:s n:i", "The shortest total time.", "1 ≤ |tasks| ≤ 100000\nUppercase letters\n0 ≤ n ≤ 100", scheduler,
  [(("AAABBB", 2), "8"), (("AAABBB", 0), "6"), (("ACABDB", 1), "6")],
  lambda r, n: (word(r, n, "AAABBCD"), r.randint(0, 5)), brute=scheduler_sim)


def ipo(k, w, ps):
    todo, heap = sorted(ps), []
    i = 0
    for _ in range(k):
        while i < len(todo) and todo[i][0] <= w:
            heapq.heappush(heap, -todo[i][1])
            i += 1
        if not heap:
            break
        w -= heapq.heappop(heap)
    return w


P("Maximize Capital", H,
  "You start with capital w and may finish at most k different projects, one after another. A project "
  "needs a minimum capital to start (it is not spent) and adds its profit to your capital when done. "
  "Find the largest capital you can end with.",
  "k:i w:i projects:E", "The largest final capital. It may need a 64-bit integer.",
  "1 ≤ k, projects ≤ 100000\n0 ≤ w, needed, profit ≤ 10^9", ipo,
  [((2, 0, [(0, 1), (1, 2), (1, 3)]), "4"), ((1, 0, [(1, 5)]), "0")],
  lambda r, n: (r.randint(1, n), r.randint(0, 5), [(r.randint(0, 20), r.randint(0, 9)) for _ in range(n)]),
  sizes=(1, 3, 5, 6, 7, 60, 700), hint="projects=needed profit",
  brute=lambda k, w, ps: max(_run(w, c) for c in permutations(ps, min(k, len(ps)))))


def _run(w, order):
    for need, gain in order:
        if need > w:
            break
        w += gain
    return w


# ═════════════════════════════════════════════════════════════════════════════
topic("Backtracking")
# ═════════════════════════════════════════════════════════════════════════════
LEX = "Print one per line, values separated by spaces, in lexicographic (numeric) order"
pattern("Subsets")


def powerset(a):
    a = sorted(a)
    return lines(sorted({c for k in range(1, len(a) + 1) for c in combinations(a, k)}))


P("Subsets", M,
  "All values in nums are different. Generate every non-empty subset, with its values in ascending "
  "order. A subset that is a prefix of another comes before it.",
  "nums:A", LEX + ".", "1 ≤ n ≤ 12\n|nums[i]| ≤ 100", powerset,
  [(([1, 2, 3],), "1\n1 2\n1 2 3\n1 3\n2\n2 3\n3")],
  lambda r, n: (dis(r, n, -100, 100),), sizes=(1, 2, 3, 4, 6, 8, 10))

P("Subsets II", M,
  "The array nums may contain equal values. Generate every different non-empty subset (as a multiset) "
  "exactly once, with its values in ascending order.",
  "nums:A", LEX + ".", "1 ≤ n ≤ 12\n|nums[i]| ≤ 100", powerset,
  [(([1, 2, 2],), "1\n1 2\n1 2 2\n2\n2 2")],
  lambda r, n: (arr(r, n, 0, 3),), sizes=(1, 2, 3, 4, 6, 8, 12))

pattern("Permutations")

P("Permutations", M,
  "All values in nums are different. Generate every ordering of them.",
  "nums:A", LEX + ".", "1 ≤ n ≤ 7\n|nums[i]| ≤ 100", lambda a: lines(sorted(permutations(a))),
  [(([3, 1, 2],), "1 2 3\n1 3 2\n2 1 3\n2 3 1\n3 1 2\n3 2 1")],
  lambda r, n: (dis(r, n, -100, 100),), sizes=(1, 2, 3, 4, 5, 6, 7))

pattern("Combinations")


def comb_sum(a, t):
    a, out = sorted(a), []

    def go(i, left, cur):
        if not left:
            out.append(cur)
        for j in range(i, len(a)):
            if a[j] <= left:
                go(j, left - a[j], cur + [a[j]])
    go(0, t, [])
    return out


P("Combination Sum", M,
  "The candidates are different positive integers, and each may be used any number of times. Find every "
  "combination that adds up to target, with its values in non-decreasing order.",
  "candidates:A target:i", LEX + ". Print EMPTY if there are none.",
  "1 ≤ n ≤ 15\n2 ≤ candidates[i] ≤ 40\n1 ≤ target ≤ 40\nAt most 5000 combinations", comb_sum,
  [(([2, 3, 6, 7], 7), "2 2 3\n7"), (([2], 1), "EMPTY")],
  lambda r, n: (dis(r, n, 2, 20), r.randint(4, 24)), sizes=(1, 2, 3, 4, 5, 6, 9))

PHONE = dict(zip("23456789", ["abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"]))
P("Letter Combinations of a Phone Number", M,
  "On a phone keypad, 2 = abc, 3 = def, 4 = ghi, 5 = jkl, 6 = mno, 7 = pqrs, 8 = tuv, 9 = wxyz. Generate "
  "every string that the given digits can stand for.",
  "digits:s", "The strings in alphabetical order, one per line.", "1 ≤ |digits| ≤ 6\nDigits 2 to 9",
  lambda d: lines("".join(c) for c in product(*[PHONE[x] for x in d])) if d else "",
  [(("23",), "ad\nae\naf\nbd\nbe\nbf\ncd\nce\ncf")],
  lambda r, n: (word(r, n, "23456789"),), sizes=(1, 2, 3, 4, 5, 6))


def gen_parens(n):
    out = []

    def go(s, o, c):
        if len(s) == 2 * n:
            out.append(s)
        if o < n:
            go(s + "(", o + 1, c)
        if c < o:
            go(s + ")", o, c + 1)
    go("", 0, 0)
    return lines(out)


P("Generate Parentheses", M,
  "Generate every correctly nested string made of n pairs of round brackets.",
  "n:i", "The strings in lexicographic order, where ( comes before ). One per line.", "1 ≤ n ≤ 10", gen_parens,
  [((3,), "((()))\n(()())\n(())()\n()(())\n()()()"), ((1,), "()")], edge=[(2,), (4,), (5,), (6,), (8,)])

pattern("Partitioning")


def pal_parts(s):
    if not s:
        return [[]]
    return [[s[:i]] + rest for i in range(1, len(s) + 1) if s[:i] == s[:i][::-1] for rest in pal_parts(s[i:])]


P("Palindrome Partitioning", M,
  "Cut s into pieces so that every piece is a palindrome. Generate every way to do it. Order the ways "
  "by the length of their first piece, then of the second, and so on, shortest first.",
  "s:s", "One way per line, pieces separated by spaces.", "1 ≤ |s| ≤ 14\nLowercase letters", pal_parts,
  [(("aab",), "a a b\naa b"), (("a",), "a")], lambda r, n: (word(r, n, "ab"),), sizes=(1, 3, 5, 6, 8, 10, 12))

pattern("Grid Backtracking")


def gen_ws(r, n):
    s = side(n, 6)
    b = grid(r, s, s, "ABC")
    return b, grid_word(r, b, min(n, 10)) if r.random() < .6 else word(r, min(s * s, 6), "ABC")


P("Word Search", M,
  "Decide whether the word can be spelled on the board by moving between side-by-side cells (up, down, "
  "left, right) without using a cell twice.",
  "board:C word:s", "true or false.", "1 ≤ rows, columns ≤ 6\n1 ≤ |word| ≤ 15\nEnglish letters", word_exists,
  [((["ABCE", "SFCS", "ADEE"], "ABCCED"), "true"), ((["ABCE", "SFCS", "ADEE"], "ABCB"), "false")], gen_ws,
  sizes=(1, 3, 5, 8, 15, 30, 40), edge=[(["BB", "AB"], "B"), (["AB"], "C")])

pattern("Constraint Placement")


def queens(n):
    def go(r, c, d, a):
        return 1 if r == n else sum(go(r + 1, c | {x}, d | {r - x}, a | {r + x}) for x in range(n)
                                    if x not in c and r - x not in d and r + x not in a)
    return go(0, frozenset(), frozenset(), frozenset())


P("N-Queens Count", H,
  "Count the ways to place n queens on an n × n chessboard so that no two share a row, a column or a "
  "diagonal.",
  "n:i", "The number of placements.", "1 ≤ n ≤ 10", queens, [((4,), "2"), ((1,), "1")],
  edge=[(2,), (3,), (5,), (6,), (8,), (9,)])

SUDOKU = """53..7.... 6..195... .98....6. 8...6...3 4..8.3..1 7...2...6 .6....28. ...419..5 ....8..79"""


def sudoku(b):
    g = [list(r) for r in b]
    rows, cols, boxes = ([set() for _ in range(9)] for _ in range(3))
    empty = []
    for i in range(9):
        for j in range(9):
            if g[i][j] == ".":
                empty.append((i, j))
            else:
                for s in (rows[i], cols[j], boxes[i // 3 * 3 + j // 3]):
                    s.add(g[i][j])
    found = []

    def options(p):
        i, j = p
        return set("123456789") - rows[i] - cols[j] - boxes[i // 3 * 3 + j // 3]

    def go():
        if not empty:
            found.append("\n".join("".join(r) for r in g))
            return
        p = min(empty, key=lambda q: len(options(q)))
        empty.remove(p)
        i, j = p
        for c in options(p):
            sets = (rows[i], cols[j], boxes[i // 3 * 3 + j // 3])
            for s in sets:
                s.add(c)
            g[i][j] = c
            go()
            g[i][j] = "."
            for s in sets:
                s.remove(c)
            if len(found) > 1:
                break
        empty.append(p)
    go()
    return found


def gen_sudoku(r, blanks):
    base = [[(i * 3 + i // 3 + j) % 9 for j in range(9)] for i in range(9)]
    digits_ = r.sample("123456789", 9)
    order = lambda: [3 * b + x for b in r.sample(range(3), 3) for x in r.sample(range(3), 3)]
    ro, co = order(), order()
    g = [[digits_[base[i][j]] for j in co] for i in ro]
    cells = [(i, j) for i in range(9) for j in range(9)]
    r.shuffle(cells)
    for i, j in cells:
        if blanks == 0:
            break
        keep, g[i][j] = g[i][j], "."
        if len(sudoku(g)) == 1:
            blanks -= 1
        else:
            g[i][j] = keep
    return (["".join(row) for row in g],)


P("Sudoku Solver", H,
  "Fill the empty cells (dots) of a 9 × 9 Sudoku so that each row, each column and each of the nine "
  "3 × 3 boxes contains the digits 1 to 9 exactly once. The puzzle has exactly one solution.",
  "board:C", "The solved board, 9 lines of 9 digits.", "The board is always 9 × 9", lambda b: sudoku(b)[0],
  [((SUDOKU.split(),), "534678912\n672195348\n198342567\n859761423\n426853791\n713924856\n961537284\n287419635\n345286179")],
  gen_sudoku, sizes=(5, 20, 35, 45, 50))

# ═════════════════════════════════════════════════════════════════════════════
topic("Graphs")
# ═════════════════════════════════════════════════════════════════════════════
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def around(g, i, j, dirs=D4):
    for a, b in dirs:
        if 0 <= i + a < len(g) and 0 <= j + b < len(g[0]):
            yield i + a, j + b


def bfs(g, sources, ok, dirs=D4):
    dist, q = {s: 0 for s in sources}, deque(sources)
    while q:
        p = q.popleft()
        for t in around(g, *p, dirs):
            if t not in dist and ok(*t):
                dist[t] = dist[p] + 1
                q.append(t)
    return dist


def cells(g):
    return [(i, j) for i in range(len(g)) for j in range(len(g[0]))]


pattern("Flood Fill (DFS/BFS on a Grid)")


def islands(g):
    seen, count = set(), 0
    for p in cells(g):
        if g[p[0]][p[1]] == "1" and p not in seen:
            count += 1
            seen |= set(bfs(g, [p], lambda i, j: g[i][j] == "1"))
    return count


P("Number of Islands", M,
  "On the map, 1 is land and 0 is water. Land cells that touch along a side belong to the same island. "
  "Count the islands.",
  "map:C", "The number of islands.", "1 ≤ rows, columns ≤ 300", islands,
  [((["11000", "11000", "00100", "00011"],), "3"), ((["0"],), "0")],
  lambda r, n: (["".join(x) for x in grid(r, side(n, 40), side(n, 40), "01")],))


def surrounded(g):
    border = [(i, j) for i, j in cells(g) if g[i][j] == "O" and (i in (0, len(g) - 1) or j in (0, len(g[0]) - 1))]
    safe = bfs(g, border, lambda i, j: g[i][j] == "O")
    return "\n".join("".join("O" if (i, j) in safe else "X" for j in range(len(g[0]))) for i in range(len(g)))


P("Surrounded Regions", M,
  "The board holds X and O. A group of side-connected O cells is captured when none of its cells lies on "
  "the border of the board. Turn every captured O into X.",
  "board:C", "The final board, one row per line.", "1 ≤ rows, columns ≤ 200", surrounded,
  [((["XXXX", "XOOX", "XXOX", "XOXX"],), "XXXX\nXXXX\nXXXX\nXOXX")],
  lambda r, n: (["".join(x) for x in grid(r, side(n), side(n), "XXO")],))


def pacific(h):
    R, C = len(h), len(h[0])

    def climb(src):
        seen, q = set(src), deque(src)
        while q:
            i, j = q.popleft()
            for a, b in around(h, i, j):
                if (a, b) not in seen and h[a][b] >= h[i][j]:
                    seen.add((a, b))
                    q.append((a, b))
        return seen
    a = climb([(i, j) for i, j in cells(h) if i == 0 or j == 0])
    b = climb([(i, j) for i, j in cells(h) if i == R - 1 or j == C - 1])
    return sorted(a & b)


P("Pacific Atlantic Water Flow", M,
  "Each cell of an island has a height. The Pacific touches the top and left edges, the Atlantic the "
  "bottom and right edges. Water flows from a cell to a side neighbour of equal or lower height, and "
  "from an edge cell into the ocean next to it. Find the cells from which water can reach both oceans.",
  "heights:G", "One \"row column\" per line, counted from 0, ordered by row and then by column.",
  "1 ≤ rows, columns ≤ 200\n0 ≤ heights[i][j] ≤ 100000", pacific,
  [(([[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]],),
    "0 4\n1 3\n1 4\n2 2\n3 0\n3 1\n4 0")],
  lambda r, n: (grid(r, side(n), side(n), range(6)),))

pattern("Multi-source BFS")


def oranges(g):
    d = bfs(g, [(i, j) for i, j in cells(g) if g[i][j] == 2], lambda i, j: g[i][j] == 1)
    return -1 if any(g[i][j] == 1 and (i, j) not in d for i, j in cells(g)) else max(d.values(), default=0)


P("Rotting Oranges", M,
  "In the grid, 0 is an empty cell, 1 a fresh orange and 2 a rotten orange. Every minute, each fresh "
  "orange next to a rotten one (sharing a side) becomes rotten. Find how many minutes pass until none is "
  "fresh, or -1 if that never happens.",
  "grid:G", "The number of minutes, or -1.", "1 ≤ rows, columns ≤ 300", oranges,
  [(([[2, 1, 1], [1, 1, 0], [0, 1, 1]],), "4"), (([[2, 1, 1], [0, 1, 1], [1, 0, 1]],), "-1"), (([[0, 2]],), "0")],
  lambda r, n: (grid(r, side(n), side(n), [1, 1, 1, 1, 1, 1, 2, 0]),))


def dist01(g):
    d = bfs(g, [(i, j) for i, j in cells(g) if g[i][j] == 0], lambda i, j: True)
    return [[d[i, j] for j in range(len(g[0]))] for i in range(len(g))]


P("Distance to the Nearest Zero", M,
  "The matrix holds 0 and 1, with at least one 0. For each cell, find the distance to the nearest 0, "
  "where one step moves to a side neighbour.",
  "matrix:G", "A matrix of distances, one row per line.", "1 ≤ rows, columns ≤ 300", dist01,
  [(([[0, 0, 0], [0, 1, 0], [1, 1, 1]],), "0 0 0\n0 1 0\n1 2 1")],
  lambda r, n: ([[0] + x[1:] if i == 0 else x for i, x in enumerate(grid(r, side(n), side(n), [1] * 9 + [0]))],))

pattern("BFS Shortest Path")
D8 = D4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def path_matrix(g):
    if g[0][0]:
        return -1
    return bfs(g, [(0, 0)], lambda i, j: g[i][j] == 0, D8).get((len(g) - 1, len(g[0]) - 1), -2) + 1


P("Shortest Path in Binary Matrix", M,
  "Move through a square grid from the top-left to the bottom-right cell, using only cells with value 0. "
  "A step may go to any of the 8 surrounding cells. Find how many cells the shortest path visits, "
  "including both ends, or -1 if there is none.",
  "grid:G", "The number of cells on the shortest path, or -1.", "1 ≤ side ≤ 300", path_matrix,
  [(([[0, 1], [1, 0]],), "2"), (([[0, 0, 0], [1, 1, 0], [1, 1, 0]],), "4"), (([[1, 0], [0, 0]],), "-1")],
  lambda r, n: ([[0 if (i, j) in ((0, 0), (side(n) - 1,) * 2) else v for j, v in enumerate(x)]
                 for i, x in enumerate(grid(r, side(n), side(n), [0, 0, 0, 1, 1]))],))


def ladder(a, b, ws):
    left, q = set(ws), deque([(a, 1)])
    left.discard(a)
    while q:
        w, d = q.popleft()
        if w == b:
            return d
        nxt = [x for x in left if sum(p != c for p, c in zip(w, x)) == 1]
        left.difference_update(nxt)
        q += [(x, d + 1) for x in nxt]
    return 0


def gen_ladder(r, n):
    ws = sorted({word(r, 4, "abc") for _ in range(n)} | {"abca"})
    r.shuffle(ws)
    b = r.choice(ws)
    return next(x for x in ("aaaa", "bbbb") if x != b), b, ws


P("Word Ladder", H,
  "Change the word begin into the word end, one letter at a time, so that every word after begin is in "
  "the dictionary. Find the number of words in the shortest such sequence, including both ends, or 0 if "
  "it cannot be done.",
  "begin:s end:s dictionary:W", "The number of words, or 0.",
  "1 ≤ word length ≤ 10, all equal\n1 ≤ dictionary words ≤ 5000, all different\nLowercase letters\nbegin ≠ end",
  ladder, [(("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]), "5"),
           (("hit", "cog", ["hot", "dot", "dog", "lot", "log"]), "0")],
  gen_ladder, sizes=(1, 3, 5, 15, 25, 50, 80))

pattern("0-1 BFS")


def obstacles(g):
    R, C = len(g), len(g[0])
    d, q = {(0, 0): g[0][0]}, deque([(0, 0)])
    while q:
        p = q.popleft()
        for t in around(g, *p):
            c = d[p] + g[t[0]][t[1]]
            if c < d.get(t, INF):
                d[t] = c
                q.append(t) if g[t[0]][t[1]] else q.appendleft(t)
    return d[R - 1, C - 1]


P("Minimum Obstacle Removal", H,
  "In the grid, 0 is a free cell and 1 an obstacle that can be removed. Move from the top-left to the "
  "bottom-right cell in steps to side neighbours. Find the smallest number of obstacles to remove.",
  "grid:G", "The smallest number of removals.", "1 ≤ rows, columns ≤ 300\nThe start and end cells are free",
  obstacles, [(([[0, 1, 1], [1, 1, 0], [1, 1, 0]],), "2"), (([[0, 1, 0, 0, 0], [0, 1, 0, 1, 0], [0, 0, 0, 1, 0]],), "0")],
  lambda r, n: ([[0 if (i, j) in ((0, 0), (side(n) - 1,) * 2) else v for j, v in enumerate(x)]
                 for i, x in enumerate(grid(r, side(n), side(n), [0, 1, 1]))],))

pattern("Topological Sort")


def topo(n, es):
    """Lexicographically smallest order of 0..n-1 for edges (course, prerequisite)."""
    adj, deg = defaultdict(list), [0] * n
    for a, b in es:
        adj[b].append(a)
        deg[a] += 1
    h, out = [i for i in range(n) if not deg[i]], []
    while h:
        x = heapq.heappop(h)
        out.append(x)
        for y in adj[x]:
            deg[y] -= 1
            if not deg[y]:
                heapq.heappush(h, y)
    return out if len(out) == n else []


def gen_courses(r, n):
    n = max(n, 2)
    p = r.sample(range(n), n)
    es = {(p[max(a, b)], p[min(a, b)]) for a, b in ((r.randrange(n), r.randrange(n)) for _ in range(n + n // 2)) if a != b}
    es = sorted(es) or [(0, 1)]
    if r.random() < .35:
        a, b = r.choice(es)
        if (b, a) not in es:
            es.append((b, a))
    r.shuffle(es)
    return n, es


HC = "prerequisites=a b, meaning that course b must be finished before course a"
P("Course Schedule", M,
  "There are n courses numbered 0 to n-1, and some need another course first. Decide whether all of "
  "them can be finished.",
  "n:i prerequisites:E", "true or false.", "1 ≤ n ≤ 5000\n1 ≤ prerequisites ≤ 10000, all different",
  lambda n, es: bool(topo(n, es)), [((2, [(1, 0)]), "true"), ((2, [(1, 0), (0, 1)]), "false")], gen_courses, hint=HC)

P("Course Schedule II", M,
  "There are n courses numbered 0 to n-1, and some need another course first. Find an order in which all "
  "can be finished. If several orders work, print the lexicographically smallest one: at every step take "
  "the smallest-numbered course that is available.",
  "n:i prerequisites:E", "The order, separated by spaces, or EMPTY if it is impossible.",
  "1 ≤ n ≤ 5000\n1 ≤ prerequisites ≤ 10000, all different", topo,
  [((4, [(1, 0), (2, 0), (3, 1), (3, 2)]), "0 1 2 3"), ((2, [(1, 0), (0, 1)]), "EMPTY")], gen_courses, hint=HC)


def alien(ws):
    letters = sorted(set("".join(ws)))
    idx = {c: i for i, c in enumerate(letters)}
    es = set()
    for a, b in zip(ws, ws[1:]):
        for x, y in zip(a, b):
            if x != y:
                es.add((idx[y], idx[x]))
                break
        else:
            if len(a) > len(b):
                return "INVALID"
    order = topo(len(letters), es)
    return "".join(letters[i] for i in order) or "INVALID"


def gen_alien(r, n):
    abc = r.sample("abcdefg", 7)
    ws = [word(r, r.randint(1, 4), abc[:2 + min(n, 5)]) for _ in range(n)]
    if r.random() < .8:
        ws.sort(key=lambda w: [abc.index(c) for c in w])
    return (ws,)


P("Alien Dictionary", H,
  "An unknown alphabet uses lowercase letters in some other order. The words are sorted by that order; a "
  "word that is a prefix of another must come first. Find an order of all letters that occur in the "
  "words. If several fit, print the one that is smallest in normal alphabetical order. If the list "
  "cannot be sorted under any order, print INVALID.",
  "words:W", "The letters as one string, or INVALID.", "1 ≤ words ≤ 1000\n1 ≤ length ≤ 100", alien,
  [((["wrt", "wrf", "er", "ett", "rftt"],), "wertf"), ((["z", "x", "z"],), "INVALID"), ((["abc", "ab"],), "INVALID")],
  gen_alien)

pattern("Graph Coloring")


def bipartite(n, es):
    adj = defaultdict(list)
    for a, b in es:
        adj[a].append(b)
        adj[b].append(a)
    color = {}
    for s in range(1, n + 1):
        if s not in color:
            color[s], st = 0, [s]
            while st:
                x = st.pop()
                for y in adj[x]:
                    if y not in color:
                        color[y] = 1 - color[x]
                        st.append(y)
                    elif color[y] == color[x]:
                        return False
    return True


def gen_bip(r, n):
    n = max(n, 3)
    k = n // 2
    es = {(r.randint(1, k), r.randint(k + 1, n)) for _ in range(n)}
    if r.random() < .5:
        a, b = r.sample(range(1, n + 1), 2)
        es.add((min(a, b), max(a, b)))
    return n, sorted(es)


P("Is Graph Bipartite", M,
  "Decide whether the vertices of an undirected graph can be split into two groups so that every edge "
  "joins vertices of different groups. The graph may be disconnected.",
  "n:i edges:E", "true or false.", "1 ≤ n ≤ 10000\n1 ≤ edges ≤ 20000\nVertices are numbered from 1; no self-loops",
  bipartite, [((4, [(1, 2), (2, 3), (3, 4), (4, 1)]), "true"), ((3, [(1, 2), (2, 3), (1, 3)]), "false")],
  gen_bip, hint="edges=u v")

pattern("Union-Find (DSU)")


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        self.p[a] = b
        return a != b


def provinces(g):
    d = DSU(len(g))
    return len(g) - sum(d.union(i, j) for i, j in cells(g) if g[i][j])


def gen_prov(r, n):
    n = min(n, 60)
    g = [[int(i == j) for j in range(n)] for i in range(n)]
    for a, b in edges(r, n, n * 2 // 3):
        g[a - 1][b - 1] = g[b - 1][a - 1] = 1
    return (g,)


P("Number of Provinces", M,
  "In a symmetric matrix, cell (i, j) is 1 when cities i and j are directly linked. A province is a "
  "largest possible group of cities connected directly or through others. Count the provinces.",
  "linked:G", "The number of provinces.", "1 ≤ cities ≤ 200\nlinked[i][i] = 1", provinces,
  [(([[1, 1, 0], [1, 1, 0], [0, 0, 1]],), "2"), (([[1, 0], [0, 1]],), "2")], gen_prov)


def redundant(es):
    d = DSU(len(es) + 1)
    return next(e for e in es if not d.union(*e))


def gen_red(r, n):
    n = max(n, 3)
    es = edges(r, n, 0, connected=True)
    have = {frozenset(e) for e in es}
    while len(es) < n:
        a, b = r.sample(range(1, n + 1), 2)
        if frozenset((a, b)) not in have:
            es.append((a, b))
    r.shuffle(es)
    return (es,)


P("Redundant Connection", M,
  "A tree on vertices 1 to n got one extra edge, so it now has n edges and one cycle. Find an edge whose "
  "removal leaves a tree. If several qualify, choose the one that comes last in the input.",
  "edges:E", "The two endpoints as given in the input.", "3 ≤ n ≤ 10000", redundant,
  [(([(1, 2), (1, 3), (2, 3)],), "2 3"), (([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)],), "1 4")], gen_red, hint="edges=u v")


def merge_accounts(rows):
    d, owner = DSU(len(rows)), {}
    for i, row in enumerate(rows):
        for m in row.split()[1:]:
            d.union(i, owner.setdefault(m, i))
    groups = defaultdict(set)
    for i, row in enumerate(rows):
        groups[d.find(i)] |= set(row.split()[1:])
    return lines(sorted(" ".join([rows[k].split()[0]] + sorted(v)) for k, v in groups.items()))


def gen_accounts(r, n):
    out = []
    for _ in range(n):
        k = r.randint(0, max(1, n // 2))
        ms = {f"p{k}m{r.randint(1, 5)}" for _ in range(r.randint(1, 3))}
        out.append(" ".join([f"name{k % 4}"] + sorted(sorted(ms), key=lambda _: r.random())))
    return (out,)


P("Accounts Merge", M,
  "Each line is an account: an owner name followed by one or more e-mail handles. Accounts that share a "
  "handle belong to the same person, and this also applies through a chain of accounts. The same name "
  "alone proves nothing. Merge the accounts of each person.",
  "accounts:O", "One merged account per line: the name, then its different handles in alphabetical (ASCII) "
  "order. Sort the lines alphabetically (ASCII order).",
  "1 ≤ accounts ≤ 2000\n1 ≤ handles per account ≤ 10\nLowercase letters and digits", merge_accounts,
  [((["john js1 jn1", "john js2", "john js1 j00", "mary m1"],), "john j00 jn1 js1\njohn js2\nmary m1")], gen_accounts)

pattern("Dijkstra")


def dijkstra(n, es, s):
    adj = defaultdict(list)
    for a, b, w in es:
        adj[a].append((b, w))
    d, h = {}, [(0, s)]
    while h:
        c, x = heapq.heappop(h)
        if x not in d:
            d[x] = c
            for y, w in adj[x]:
                heapq.heappush(h, (c + w, y))
    return d


def floyd(n, es, directed=True):
    d = [[0 if i == j else INF for j in range(n + 1)] for i in range(n + 1)]
    for a, b, w in es:
        d[a][b] = min(d[a][b], w)
        if not directed:
            d[b][a] = min(d[b][a], w)
    for k in range(1, n + 1):
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return d


def delay(n, es, k):
    d = dijkstra(n, es, k)
    return max(d.values()) if len(d) == n else -1


def gen_delay(r, n):
    n = max(n, 2)
    return n, edges(r, n, 3 * n, (1, 50), directed=True) or [(1, 2, 5)], r.randint(1, n)


P("Network Delay Time", M,
  "A directed graph describes a network; an edge (u, v, w) carries a signal from u to v in w units of "
  "time. A signal starts at node k and is passed on at once along every outgoing edge. Find when the "
  "last node receives it, or -1 if some node never does.",
  "n:i edges:E k:i", "The time, or -1.", "1 ≤ n ≤ 10000\n1 ≤ edges ≤ 50000\n1 ≤ w ≤ 1000\nNodes are numbered from 1",
  delay, [((4, [(2, 1, 1), (2, 3, 1), (3, 4, 1)], 2), "2"), ((2, [(1, 2, 1)], 2), "-1")], gen_delay, hint="edges=u v w",
  brute=lambda n, es, k: (lambda v: v if v < INF else -1)(max(floyd(n, es)[k][1:])) if n < 40 else delay(n, es, k))

pattern("Bellman-Ford")


def flights(n, es, s, t, k):
    d = [INF] * n
    d[s] = 0
    for _ in range(k + 1):
        e = d[:]
        for a, b, w in es:
            e[b] = min(e[b], d[a] + w)
        d = e
    return d[t] if d[t] < INF else -1


def gen_flights(r, n):
    n = max(n, 2)
    es = [(a - 1, b - 1, w) for a, b, w in edges(r, n, 3 * n, (1, 99), directed=True)] or [(0, 1, 4)]
    return (n, es, *r.sample(range(n), 2), r.randint(0, min(n, 5)))


P("Cheapest Flights Within K Stops", M,
  "There are n cities numbered from 0 and one-way flights (from, to, price). Find the cheapest total "
  "price from src to dst with at most k intermediate stops, or -1 if there is no such route.",
  "n:i flights:E src:i dst:i k:i", "The cheapest price, or -1.",
  "2 ≤ n ≤ 1000\n1 ≤ flights ≤ 5000\n1 ≤ price ≤ 10000\n0 ≤ k < n\nsrc ≠ dst", flights,
  [((4, [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)], 0, 3, 1), "700"),
   ((3, [(0, 1, 100), (1, 2, 100), (0, 2, 500)], 0, 2, 0), "500")],
  gen_flights, hint="flights=from to price", sizes=(2, 3, 5, 8, 15, 60, 300))


def neg_cycle(n, es):
    d = [0] * (n + 1)
    for _ in range(n):
        changed = False
        for a, b, w in es:
            if d[a] + w < d[b]:
                d[b] = d[a] + w
                changed = True
        if not changed:
            return False
    return True


P("Negative Cycle Detection", M,
  "Decide whether a directed graph contains a cycle whose edge weights add up to a negative number. The "
  "graph may be disconnected.",
  "n:i edges:E", "true or false.", "1 ≤ n ≤ 1000\n1 ≤ edges ≤ 5000\n|w| ≤ 10000\nNodes are numbered from 1",
  neg_cycle, [((3, [(1, 2, 1), (2, 3, -2), (3, 1, -1)]), "true"), ((3, [(1, 2, 1), (2, 3, -2), (3, 1, 1)]), "false")],
  lambda r, n: (max(n, 2), edges(r, max(n, 2), 2 * n, (-2, 12), directed=True) or [(1, 2, -5)]), hint="edges=u v w",
  sizes=(2, 3, 5, 6, 8, 15, 60, 250),
  brute=lambda n, es: any(floyd(n, es)[i][i] < 0 for i in range(1, n + 1)) if n < 20 else neg_cycle(n, es))

pattern("Floyd-Warshall")


def find_city(n, es, t):
    d = floyd(n, es, False)
    return min(range(1, n + 1), key=lambda i: (sum(d[i][j] <= t for j in range(1, n + 1)), -i))


P("City With the Fewest Reachable Neighbours", M,
  "Cities 1 to n are joined by two-way roads with lengths. For each city, count the other cities whose "
  "shortest distance from it is at most limit. Print the city with the smallest count; if several tie, "
  "print the largest number among them.",
  "n:i roads:E limit:i", "The number of the city.", "2 ≤ n ≤ 100\n1 ≤ roads ≤ n(n-1)/2\n1 ≤ length, limit ≤ 10000",
  find_city, [((4, [(1, 2, 3), (2, 3, 1), (2, 4, 4), (3, 4, 1)], 4), "4")],
  lambda r, n: (max(n, 2), edges(r, max(n, 2), 2 * n, (1, 30)) or [(1, 2, 3)], r.randint(5, 50)),
  sizes=(2, 3, 5, 6, 8, 8, 10, 10, 12, 15, 30, 60),
  edge=[(3, [(2, 3, 1), (1, 2, 10)], 5), (3, [(1, 3, 6), (2, 3, 23)], 42),
        (4, [(1, 2, 1), (1, 3, 1), (2, 4, 1)], 2)], hint="roads=u v length")

pattern("Minimum Spanning Tree")


def mst(ps):
    n = len(ps)
    d = DSU(n)
    es = sorted((abs(a[0] - b[0]) + abs(a[1] - b[1]), i, j) for (i, a), (j, b) in combinations(enumerate(ps), 2))
    return sum(w for w, i, j in es if d.union(i, j))


def prim(ps):
    left, cost, total = set(ps[1:]), {p: abs(p[0] - ps[0][0]) + abs(p[1] - ps[0][1]) for p in ps[1:]}, 0
    while left:
        p = min(left, key=cost.get)
        left.remove(p)
        total += cost[p]
        for q in left:
            cost[q] = min(cost[q], abs(p[0] - q[0]) + abs(p[1] - q[1]))
    return total


P("Min Cost to Connect All Points", M,
  "Joining two points costs |x1 - x2| + |y1 - y2|. Find the smallest total cost that connects all "
  "points, directly or through others.",
  "points:E", "The smallest total cost.", "1 ≤ points ≤ 1000, all different\n|x|, |y| ≤ 10^6", mst,
  [(([(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)],), "20"), (([(4, 4)],), "0")],
  lambda r, n: (list({tuple(arr(r, 2, -99, 99)) for _ in range(n)}),), brute=prim, sizes=(1, 3, 5, 8, 15, 60, 250),
  hint="points=x y")

pattern("Bridges & Strong Components (Tarjan)")


def reach_count(n, es, skip=None):
    adj = defaultdict(list)
    for e in es:
        if e != skip:
            adj[e[0]].append(e[1])
            adj[e[1]].append(e[0])
    seen, st = {1}, [1]
    while st:
        for y in adj[st.pop()]:
            if y not in seen:
                seen.add(y)
                st.append(y)
    return len(seen)


def bridges(n, es):
    return sorted(tuple(sorted(e)) for e in es if reach_count(n, es, e) < n)


P("Critical Connections", H,
  "Servers 1 to n form a connected network of two-way cables. A cable is critical if removing it splits "
  "the network. Find all critical cables in O(n + cables) time.",
  "n:i cables:E", "One \"u v\" with u < v per line, ordered by u and then by v. Print EMPTY if there are none.",
  "2 ≤ n ≤ 10000\n1 ≤ cables ≤ 20000, all different", bridges,
  [((4, [(1, 2), (2, 3), (3, 1), (2, 4)]), "2 4"), ((3, [(1, 2), (2, 3), (1, 3)]), "EMPTY")],
  lambda r, n: (max(n, 2), edges(r, max(n, 2), n // 3, connected=True)), sizes=(2, 3, 5, 8, 15, 60, 250), hint="cables=u v")


def scc(n, es):
    fwd, back = defaultdict(list), defaultdict(list)
    for a, b in es:
        fwd[a].append(b)
        back[b].append(a)
    seen, order = set(), []
    for s in range(1, n + 1):
        if s in seen:
            continue
        seen.add(s)
        st = [(s, iter(fwd[s]))]
        while st:
            x, it = st[-1]
            y = next((v for v in it if v not in seen), None)
            if y is None:
                order.append(x)
                st.pop()
            else:
                seen.add(y)
                st.append((y, iter(fwd[y])))
    seen, count = set(), 0
    for s in reversed(order):
        if s not in seen:
            count += 1
            seen.add(s)
            st = [s]
            while st:
                for y in back[st.pop()]:
                    if y not in seen:
                        seen.add(y)
                        st.append(y)
    return count


def scc_brute(n, es):
    d = floyd(n, [(a, b, 1) for a, b in es])
    return len({tuple(d[i][j] < INF and d[j][i] < INF for j in range(1, n + 1)) for i in range(1, n + 1)})


P("Count Strongly Connected Components", H,
  "In a directed graph, two vertices belong to the same strongly connected component when each can be "
  "reached from the other. Count the components in O(n + edges) time.",
  "n:i edges:E", "The number of components.", "1 ≤ n ≤ 10000\n1 ≤ edges ≤ 50000\nVertices are numbered from 1", scc,
  [((5, [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5)]), "3")],
  lambda r, n: (max(n, 2), edges(r, max(n, 2), 3 * n // 2, directed=True) or [(1, 2)]), hint="edges=u v",
  brute=lambda n, es: scc_brute(n, es) if n < 40 else scc(n, es))

pattern("Eulerian Path")


def itinerary(ts):
    adj = defaultdict(list)
    for t in sorted(ts, reverse=True):
        a, b = t.split()
        adj[a].append(b)
    st, out = ["JFK"], []
    while st:
        while adj[st[-1]]:
            st.append(adj[st[-1]].pop())
        out.append(st.pop())
    return out[::-1]


def itinerary_brute(ts):
    best = None

    def go(cur, left, path):
        nonlocal best
        if not left:
            best = min(best or path, path)
        for i, t in enumerate(left):
            a, b = t.split()
            if a == cur:
                go(b, left[:i] + left[i + 1:], path + [b])
    go("JFK", list(ts), ["JFK"])
    return best


def gen_itin(r, n):
    names = ["JFK"] + ["AAA", "BOM", "DEL", "GOI", "LHR", "SFO", "ZRH"][:max(2, min(7, n // 2))]
    cur, out = "JFK", []
    for _ in range(n):
        nxt = r.choice([x for x in names if x != cur])
        out.append(f"{cur} {nxt}")
        cur = nxt
    r.shuffle(out)
    return (out,)


P("Reconstruct Itinerary", H,
  "Each ticket is a one-way flight between two airports. A traveller starts at JFK and uses every ticket "
  "exactly once. Find the order of airports visited. If several orders work, print the "
  "lexicographically smallest one, comparing airport by airport.",
  "tickets:O", "The airports in order, separated by spaces.",
  "1 ≤ tickets ≤ 1000\nEach ticket is \"from to\", three uppercase letters each\nA valid order always exists", itinerary,
  [((["MUC LHR", "JFK MUC", "SFO SJC", "LHR SFO"],), "JFK MUC LHR SFO SJC"),
   ((["JFK KUL", "JFK NRT", "NRT JFK"],), "JFK NRT JFK KUL")],
  gen_itin, sizes=(1, 3, 5, 8, 9, 60, 400), brute=itinerary_brute)
