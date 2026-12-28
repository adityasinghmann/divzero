"""Explanations for the topic Two Pointers."""
from types import SimpleNamespace

from board import ask, formula
from engine import MERGE, case, explain, picture, text


def inside(n, left, right):
    """Greys out the cells the two pointers have already ruled out."""
    return ["" if left <= i <= right else "out" for i in range(n)]


def paint(tones, tone, *cells):
    tones = list(tones)
    for i in cells:
        tones[i] = tone
    return tones


def asking(frame, question):
    """Adds a question to a step. question(e) gives (picture to look at, question) or None."""
    def with_question(e):
        step = frame(e)
        extra = question(e) if isinstance(step, tuple) else None
        if not extra or not extra[1]:
            return step
        return (*step, {**extra[1], "state": extra[0]})
    return with_question


def which(question, left, wrong, right="left", other="right"):
    """A question with two answers. left: is the first one right? wrong: the mistake behind the other."""
    return ask(question, right if left else other, (other if left else right, wrong))


READ_ARRAY = text("Read the input",
                  "Reads the length, then the values. The result is printed at the end.",
                  "With up to 100000 values, fast input matters: every language here reads in bulk or with buffering.")


# ═════════════════════════════════════════════════════════════════════════════
# Valid Palindrome
# ═════════════════════════════════════════════════════════════════════════════

def pal(v, tone=None):
    tones = inside(len(v.text), v.left, v.right)
    if tone:
        tones = paint(tones, tone, v.left, v.right)
    return picture(["␣" if c == " " else c for c in v.text], dict(left=v.left, right=v.right), {}, tones)


def pal_skip(side):
    def frame(e):
        i = getattr(e.b, side)
        if getattr(e.a, side) == i:
            return None
        c = e.b.text[i]
        name = "The space" if c == " " else f"'{c}'"
        p = pal(e.b)
        p["tones"] = paint(p.get("tones") or [""] * len(e.b.text), "bad", i)
        return f"{name} at {side} is not a letter or digit, so it does not count. Move {side} past it.", p
    return frame


def pal_question(e):
    a, b = e.b.text[e.b.left], e.b.text[e.b.right]
    skip = "a letter or digit" if a.isalnum() else "no letter or digit"
    options = {"move left only": "'%s' at left counts, so it may not be skipped." % a,
               "move right only": "'%s' at right counts, or left has to be settled first." % b,
               "move both inward": "That is only right if both count and are equal.",
               "stop: false": "That is only right if both count and differ."}
    right = ("move left only" if not a.isalnum() else "move right only" if not b.isalnum() else
             "move both inward" if a.lower() == b.lower() else "stop: false")
    return ask(f"left is at '{a}' ({skip}), right is at '{b}'. What happens next?", right, *((o, w) for o, w in options.items() if o != right))


def pal_done(e):
    v = e.b
    where = "The pointers have met" if v.left == v.right else "The pointers have crossed"
    p = picture(["␣" if c == " " else c for c in v.text], dict(left=v.left, right=v.right), {"answer": "true"},
                ["good" if c.isalnum() else "out" for c in v.text])
    return f"{where}, and no pair differed. The answer is true.", p


explain(
    "Valid Palindrome", "cells", "is_palindrome",
    plain="A palindrome reads the same forwards and backwards. Decide whether a text is one, if you ignore spaces, punctuation, and capital letters.",
    slow="Copy the letters into a new text, turn it around and compare. That is correct, but it needs room for two more copies of the text.",
    idea="Read the text from both ends at once. Step over anything that is not a letter or digit, and compare "
         "what is left in pairs. One pair that differs settles it.",
    time="O(n)", space="O(1)",
    notes={
        "cpp": "isalnum and tolower take an int that must not be negative, so a char is cast to unsigned char first.",
        "java": "Character.isLetterOrDigit also accepts letters outside ASCII. The input here is ASCII, so nothing changes.",
        "python": "text.lower() and slicing would also work, but they copy the text and use O(n) extra memory.",
    },
    blocks={
        "init": text("Start at both ends", "left is at the first character and right at the last.",
                     "In a palindrome the first character pairs with the last, the second with the second to last, and so on."),
        "loop": text("While a pair is left", "Continues until the pointers meet or cross.",
                     "If they meet, one character stays in the middle. It pairs with itself, so there is nothing to check.",
                     "With left <= right the middle character is compared with itself: harmless, but a wasted step."),
        "skip-left": text("Skip on the left", "If the character at left is not a letter or digit, move left one step.",
                          "Going back to the loop check after a single step keeps the pointers inside the text.",
                          "An inner loop with no left < right check runs off the end of a text such as \".,\"."),
        "skip-right": text("Skip on the right", "The same for right.",
                           "Only one pointer moves per round, so left is settled before right is looked at."),
        "mismatch": text("A pair differs", "Both characters count now. If they differ, ignoring case, return false at once.",
                         "One bad pair is enough: no later pair can repair it.",
                         "Without lowercasing, 'N' and 'n' would count as different."),
        "match": text("A pair matches", "Move both pointers inward.",
                      "This pair is settled for good, so neither character is looked at again."),
        "done": text("Every pair matched", "The loop ended without finding a difference, so return true.",
                     "This also covers a text with no letters or digits: there was no pair to fail."),
        "io": text("Read the input", "Reads the whole line, spaces included, and prints true or false.", None,
                   "In C++, cin >> text would stop at the first space."),
    },
    frames={
        "init": lambda e: (f"Start with left at index 0 and right at index {e.a.right}.", pal(e.a)),
        "loop": lambda e: MERGE if e.b.left < e.b.right else None,
        "skip-left": asking(pal_skip("left"), lambda e: (pal(e.b), pal_question(e))),
        "skip-right": asking(pal_skip("right"), lambda e: (pal(e.b), pal_question(e))),
        "mismatch": asking(lambda e: (f"'{e.b.text[e.b.left]}' and '{e.b.text[e.b.right]}' differ, so this is not a "
                               "palindrome. Return false without checking the rest.",
                               {**pal(e.b, "bad"), "values": {"answer": "false"}}) if e.returned else None,
                           lambda e: (pal(e.b), pal_question(e))),
        "match": asking(lambda e: (f"'{e.b.text[e.b.left]}' and '{e.b.text[e.b.right]}' match"
                            + (", ignoring case" if e.b.text[e.b.left] != e.b.text[e.b.right] else "")
                            + ". Move both pointers inward.", pal(e.b, "good")),
                        lambda e: (pal(e.b), pal_question(e))),
        "done": pal_done,
    },
    cases=[
        case("Example", "A phrase with spaces and mixed case.", "Never odd or even"),
        case("Not a palindrome", "The pointers stop at the first pair that differs.", "race a car"),
        case("No letters at all", "Every character is skipped, and an empty text counts as a palindrome.", ".,"),
        case("Digit and letter", "Digits count too: 0 and P are different characters.", "0P"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Two Sum in a Sorted Array
# ═════════════════════════════════════════════════════════════════════════════

def pair_sum(e, tone=None, **values):
    v = e.b
    tones = inside(len(v.nums), v.left, v.right)
    if tone:
        tones = paint(tones, tone, v.left, v.right)
    return picture(v.nums, dict(left=v.left, right=v.right),
                   dict(target=v.target, **values), tones,
                   **({"formula": formula(f"{signed(v.nums[v.left], v.nums[v.right])} = {v.total}@now "
                                          f"{'<' if v.total < v.target else '>' if v.total > v.target else '='} {v.target}")} if hasattr(v, "total") else {}))


def pair_question(e):
    v = e.b
    if v.total == v.target:
        return None
    small = v.total < v.target
    return pair_sum(SimpleNamespace(b=v)), which(
        f"{signed(v.nums[v.left], v.nums[v.right])} = {v.total}, and the target is {v.target}. Which pointer moves?", small,
        "The sum is too small. Moving right would make it even smaller." if small else "The sum is too large. Moving left would make it even larger.")


def signed(*xs):
    """2 + (-3) + 4, with brackets only where a sign would be ambiguous."""
    return " + ".join(f"({x})" if x < 0 and i else str(x) for i, x in enumerate(xs))


explain(
    "Two Sum in a Sorted Array", "cells", "two_sum",
    plain="The numbers are sorted. Find the two that add up to the target, and say where they stand.",
    slow="Try every pair. With 100,000 numbers those are about 5 billion pairs. Two pointers need at most 100,000 steps.",
    idea="Start with the smallest and the largest value. The order tells you which end to give up: a sum that is too "
         "small can only grow by moving left, and one that is too large can only shrink by moving right.",
    time="O(n)", space="O(1)",
    notes={
        "cpp": "The largest possible sum is 2 × 10^9, which only just fits in int. long long keeps it safe if the limits grow.",
        "java": "The largest possible sum is 2 × 10^9, which only just fits in int. long keeps it safe if the limits grow.",
        "python": "Python integers have no size limit, so the sum needs no special type.",
    },
    blocks={
        "init": text("Start at both ends", "left is at the smallest value and right at the largest."),
        "loop": text("While two positions are left", "Continues as long as left and right are different positions.",
                     "The statement asks for i < j, so one element may not be used twice.",
                     "With left <= right, an array holding 4 and a target of 8 could wrongly pair 4 with itself."),
        "sum": text("Add the two ends", "Computes the sum of the current pair.",
                    "Every pair not yet ruled out lies between left and right, both included."),
        "found": text("Exactly the target", "Return both positions, plus 1 because the statement counts from 1.",
                      None, "Forgetting the + 1 gives a wrong answer on every test."),
        "need-more": text("Too small: move left", "Give up the value at left.",
                          "It was just added to the largest value available and still fell short. With any other partner the "
                          "sum is no larger, so this value cannot be in the answer."),
        "need-less": text("Too large: move right", "Give up the value at right.",
                          "It was just added to the smallest value available and was still too much. With any other partner the "
                          "sum is no smaller, so this value cannot be in the answer."),
        "no-pair": text("Never reached here", "The statement promises exactly one pair, so the loop always returns.",
                        "The compiler does not know about that promise, so C++ and Java still need a return.", unreached=True),
        "io": READ_ARRAY,
    },
    frames={
        "init": lambda e: (f"The array is sorted. Start with the smallest value, {e.a.nums[0]}, and the largest, "
                           f"{e.a.nums[-1]}.", pair_sum(SimpleNamespace(b=e.a))),
        "loop": lambda e: MERGE,
        "sum": lambda e: MERGE,
        "found": lambda e: (f"{signed(e.b.nums[e.b.left], e.b.nums[e.b.right])} = {e.b.total}, exactly the target. "
                            f"Counted from 1, the positions are {e.result[0]} and {e.result[1]}.",
                            pair_sum(e, "good", answer=f"{e.result[0]} {e.result[1]}")) if e.returned else None,
        "need-more": asking(lambda e: (f"{signed(e.b.nums[e.b.left], e.b.nums[e.b.right])} = {e.b.total}, below {e.b.target}. "
                                f"{e.b.nums[e.b.left]} is too small even with the largest partner, so move left.",
                                pair_sum(e, "active")) if e.a.left != e.b.left else None, pair_question),
        "need-less": asking(lambda e: (f"{signed(e.b.nums[e.b.left], e.b.nums[e.b.right])} = {e.b.total}, above {e.b.target}. "
                                f"{e.b.nums[e.b.right]} is too large even with the smallest partner, so move right.",
                                pair_sum(e, "active")), pair_question),
        "no-pair": lambda e: None,
    },
    cases=[
        case("Example", "The largest values are ruled out one by one.", [2, 7, 11, 15], 9),
        case("Negative values", "The same rule works below zero, because only the order matters.",
             [-8, -3, 0, 4, 9, 12], 6),
        case("Equal values", "The pair may hold the same value twice, at two different positions.", [1, 4, 4, 9], 8),
        case("Two elements", "The smallest possible input: the first pair must be the answer.", [-1, 0], -1),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# 3Sum
# ═════════════════════════════════════════════════════════════════════════════

def triple(v, tone=None, only_i=False, bad=()):
    n = len(v.nums)
    pointers = {"i": v.i} if hasattr(v, "i") else {}
    if not pointers:
        tones = [""] * n
    elif only_i:
        tones = paint(["out" if j < v.i else "" for j in range(n)], tone or "active", v.i)
    else:
        pointers.update(left=v.left, right=v.right)
        tones = paint(inside(n, v.left, v.right), "active", v.i)
        if tone:
            tones = paint(tones, tone, v.i, v.left, v.right)
    tones = paint(tones, "bad", *bad)
    return picture(v.nums, pointers, {}, tones, out=[" ".join(map(str, t)) for t in getattr(v, "triples", [])])


def triple_question(e):
    v = e.b
    small = v.total < 0
    return triple(v), which(f"{three_values(v)} = {v.total}. It should be 0. Which pointer moves?", small,
                            "The sum is too small, so a larger value is needed. Larger values are to the right of left." if small else
                            "The sum is too large, so a smaller value is needed. Smaller values are to the left of right.")


def three_values(v):
    return signed(v.nums[v.i], v.nums[v.left], v.nums[v.right])


explain(
    "3Sum", "cells", "three_sum",
    plain="Find all groups of three numbers that add up to 0. The same three values may appear only once in the answer.",
    slow="Try every group of three. With 2000 numbers those are about 1.3 billion groups. This solution needs about 2 million steps.",
    idea="Sort the array. Fix the smallest value of the triple, and the rest is Two Sum in a sorted array. Because equal "
         "values now stand side by side, repeated triples can be skipped instead of removed afterwards.",
    time="O(n²)", space="O(1) besides the answer and the sort",
    notes={
        "cpp": "nums is taken by value, so sorting does not change the caller's array.",
        "java": "Arrays.sort works in place. Here that also reorders the caller's array, which is not used again.",
        "python": "n is at most 2000, so up to about 2 million rounds of the inner loop. That fits in the time limit only "
                  "because each round is this short.",
    },
    blocks={
        "sort": text("Sort first", "Puts the values in order.",
                     "Sorting makes the two-pointer rule work and brings equal values together. It also produces the triples in "
                     "the order the statement asks for.",
                     "On an unsorted array, moving a pointer says nothing about whether the sum grows or shrinks."),
        "fix-first": text("Fix the first value", "nums[i] is the smallest value of the triple. Two more must follow it.",
                          "Taking the smallest first means each triple is found in one arrangement only."),
        "stop-early": text("Stop at a positive value", "If the smallest value is above 0, stop completely.",
                           "The other two are at least as large, so the sum can no longer be 0.",
                           "The answer stays right without it, but the loop does work that cannot succeed."),
        "skip-first": text("Skip a repeated first value", "If nums[i] equals the value before it, go to the next i.",
                           "Every triple starting with this value was already found the first time.",
                           "Without it, the sample would report -1 0 1 twice, once for each -1."),
        "init": text("Two pointers on the rest", "left starts just after i, and right at the end."),
        "loop": text("While two positions are left", "Searches the part after i for two values that sum to -nums[i]."),
        "sum": text("Add all three", "Computes the sum of the current triple."),
        "found": text("The sum is 0", "Store the triple, then move left on to look for another one with the same first value.",
                      "right needs no move of its own: once left holds a larger value, the sum is too large and right moves anyway.",
                      "Returning here would miss the other triples with the same first value."),
        "skip-second": text("Skip a repeated second value", "Moves left past values equal to the one just used.",
                            "The same first and second value force the same third value, so it would be the same triple.",
                            "Without it, 0 0 0 0 would report the triple 0 0 0 more than once."),
        "need-more": text("Too small: move left", "The sum is below 0, so a larger value is needed.",
                          "nums[left] already had the largest partner available."),
        "need-less": text("Too large: move right", "The sum is above 0, so a smaller value is needed.",
                          "nums[right] already had the smallest partner available."),
        "done": text("All first values tried", "Return the triples that were found."),
        "io": text("Read the input", "Reads the values and prints one triple per line, or EMPTY if there are none.", None,
                   "Printing nothing for an empty answer is judged as wrong."),
    },
    frames={
        "sort": lambda e: [("The values as they are given, in no particular order.", triple(e.b)),
                           ("Sort them. Equal values now stand next to each other.", triple(e.a))],
        "fix-first": lambda e: MERGE,
        "stop-early": lambda e: (f"The smallest value left is {e.b.nums[e.b.i]}, already above 0. Three values from here on "
                                 "cannot add up to 0, so stop.", triple(e.b, "bad", only_i=True)) if e.b.nums[e.b.i] > 0 else None,
        "skip-first": lambda e: (f"{e.b.nums[e.b.i]} was already used as the first value. Skip it, or the same triples would "
                                 "appear twice.", triple(e.b, "bad", only_i=True))
        if e.b.i > 0 and e.b.nums[e.b.i] == e.b.nums[e.b.i - 1] else None,
        "init": lambda e: (f"Fix {e.a.nums[e.a.i]} as the first value. The other two must add up to {-e.a.nums[e.a.i]}.",
                           triple(e.a)),
        "loop": lambda e: MERGE if e.b.left < e.b.right else (
            f"left and right have met. Every pair for {e.b.nums[e.b.i]} has been tried.", triple(e.b)),
        "sum": lambda e: MERGE,
        "found": lambda e: (f"{three_values(e.b)} = 0. Store this triple, then move left to look for another.",
                            {**triple(e.b, "good"), "out": [" ".join(map(str, t)) for t in e.a.triples]})
        if e.b.total == 0 else None,
        "skip-second": lambda e: (f"The next value is {e.b.nums[e.b.left]} again and would give the same triple. Move left past it.",
                                  triple(e.b, bad=(e.b.left,))) if e.a.left != e.b.left else None,
        "need-more": asking(lambda e: (f"{three_values(e.b)} = {e.b.total}, below 0. A larger value is needed, so move left.",
                                triple(e.b)) if e.a.left != e.b.left else None, triple_question),
        "need-less": asking(lambda e: (f"{three_values(e.b)} = {e.b.total}, above 0. A smaller value is needed, so move right.",
                                triple(e.b)), triple_question),
        "done": lambda e: ((f"Finished. {len(e.b.triples)} distinct triple{'s' if len(e.b.triples) != 1 else ''} found."
                            if e.b.triples else "Finished without finding a triple, so print EMPTY."),
                           picture(e.b.nums, {}, {}, None, out=[" ".join(map(str, t)) for t in e.b.triples] or ["EMPTY"])),
    },
    cases=[
        case("Example", "Two different triples share the first value -1.", [-1, 0, 1, 2, -1, -4]),
        case("All zeros", "One triple, although there are four ways to pick three zeros.", [0, 0, 0, 0]),
        case("All positive", "The first value already shows that no triple exists.", [1, 2, 3, 4]),
        case("No triple", "The pointers meet without reaching 0, so the output is EMPTY.", [0, 1, 1]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Container With Most Water
# ═════════════════════════════════════════════════════════════════════════════

def walls(v, water=False, tone="active", drop=None):
    tones = paint(inside(len(v.height), v.left, v.right), tone, v.left, v.right)
    if drop is not None:
        tones = paint(tones, "bad", drop)
    values = {}
    low = min(v.height[v.left], v.height[v.right])
    extra = dict(span=[v.left, v.right, low], formula=formula(f"{v.right - v.left} × min({v.height[v.left]},~{v.height[v.right]}) = {v.right - v.left} × {low} = {v.area}@now")
                 ) if water else {}
    return picture(v.height, dict(left=v.left, right=v.right), dict(**values, best=v.best), tones, **extra)


def measure(e):
    v = e.a
    low = min(v.height[v.left], v.height[v.right])
    said = f"Distance {v.right - v.left} × lower wall {low} = {v.area}"
    if low == 0:
        said += ", because a wall of height 0 holds nothing."
    elif v.best > e.b.best:
        said += f". That beats {e.b.best}, so best becomes {v.best}."
    else:
        said += f", so best stays {v.best}."
    return said, walls(v, water=True)


def wall_question(e):
    a, b = e.b.height[e.b.left], e.b.height[e.b.right]
    if a == b:
        return None
    low, high = min(a, b), max(a, b)
    return walls(e.b, water=True), which(
        f"The walls are {a} and {b}. Which one can be given up?", a < b,
        f"The wall of {high} may still find a better partner. The wall of {low} limits every container it is part of.",
        "the left one", "the right one")


def drop_left(e):
    if e.a.left == e.b.left:
        return None
    return (f"The left wall ({e.b.height[e.b.left]}) is the lower one. No narrower container using it can hold more, so drop it.",
            walls(e.b, water=True, drop=e.b.left))


def drop_right(e):
    a, b = e.b.height[e.b.left], e.b.height[e.b.right]
    if a == b:
        said = f"Both walls are {b}. No narrower container using the right one can hold more, so drop it."
    else:
        said = f"The right wall ({b}) is the lower one. No narrower container using it can hold more, so drop it."
    return said, walls(e.b, water=True, drop=e.b.right)


explain(
    "Container With Most Water", "bars", "max_area",
    plain="Vertical walls stand in a row. Pick two of them so that the space between holds as much water as possible.",
    slow="Measure every pair of walls. With 100,000 walls those are about 5 billion pairs. Two pointers measure at most 99,999.",
    idea="Start with the widest container. The lower wall decides how much it holds, so keeping that wall while the "
         "container gets narrower can never help. Drop it and look again.",
    time="O(n)", space="O(1)",
    notes={
        "cpp": "The largest area is about 10^5 × 10^4 = 10^9, which fits in int.",
        "java": "The largest area is about 10^5 × 10^4 = 10^9, which fits in int.",
        "python": "Checking all pairs is about 5 × 10^9 steps for n = 100000. This takes 10^5.",
    },
    blocks={
        "init": text("Start with the widest pair", "left is at the first wall, right at the last, and best is 0."),
        "loop": text("While two walls are left", "Continues until the pointers meet.",
                     "One wall on its own cannot hold water."),
        "area": text("Measure this container", "The area is the distance times the lower wall. Keep the largest seen.",
                     "Water runs over the lower wall, so the height of the taller one does not matter.",
                     "Using the taller wall, or right - left + 1 as the distance, is the usual mistake here."),
        "move-left": text("Left wall is lower: drop it", "Move left one step inward.",
                          "Any other container still possible with this wall is narrower and no higher, so it cannot hold "
                          "more than the one just measured. Nothing is lost.",
                          "Dropping the taller wall instead can skip the best container."),
        "move-right": text("Right wall is lower or equal: drop it", "Move right one step inward.",
                           "The same argument. When both walls are equal, either may go: a better container needs two "
                           "taller walls, and that uses neither of these."),
        "done": text("Every wall has been judged", "Return the largest area.",
                     "Each wall was dropped only after its best possible container had been measured."),
        "io": READ_ARRAY,
    },
    frames={
        "init": lambda e: ("Start with the widest container: the first wall and the last.", walls(e.a)),
        "loop": lambda e: MERGE if e.b.left < e.b.right else (
            "The pointers have met. One wall cannot hold water, so the loop ends.", walls(e.b)),
        "area": measure,
        "move-left": asking(drop_left, wall_question),
        "move-right": asking(drop_right, wall_question),
        "done": lambda e: (f"Every wall was dropped only after its best container was measured. The answer is {e.b.best}.",
                           picture(e.b.height, {}, {"answer": e.b.best})),
    },
    cases=[
        case("Example", "The best container is neither the widest nor the one with the two tallest walls.",
             [1, 8, 6, 2, 5, 4, 8, 3, 7]),
        case("All equal", "Only one branch ever runs, and the first container is the best.", [4, 4, 4, 4, 4]),
        case("Zero wall", "A wall of height 0 holds nothing, but it must still be measured and dropped.", [0, 5, 3]),
        case("Two walls", "The smallest possible input: one container.", [1, 1]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Trapping Rain Water
# ═════════════════════════════════════════════════════════════════════════════

def terrain(v, pool, active=None, final=False):
    values = {"left max": v.left_max, "right max": v.right_max, "water": v.water}
    if final:
        return picture(v.height, {}, {"answer": v.water}, None, pool=pool)
    n = len(v.height)
    tones = ["" if v.left <= i <= v.right else "done" for i in range(n)]
    if active is not None:
        tones = paint(tones, "active", active)
    return picture(v.height, dict(left=v.left, right=v.right), values, tones, pool=pool)


def pools(v, left, right):
    """The water settled so far: everything outside left..right."""
    h, n = v.height, len(v.height)
    settled = [max(0, min(max(h[:i + 1]), max(h[i:])) - h[i]) for i in range(n)]
    return [w if i < left or i > right else 0 for i, w in enumerate(settled)]


def water_question(side):
    def question(e):
        b, a = e.b, e.a
        i = getattr(b, side)
        added, top = a.water - b.water, getattr(a, f"{side}_max")
        if not added:
            return None
        return ({**terrain(b, pools(b, b.left, b.right), active=i)},
                ask(f"The highest bar so far on the {side} is {top}, and the other side has a higher one. How much water stands on index {i}, height {b.height[i]}?", added,
                    (top, f"The bar itself fills {b.height[i]} of that height.") if b.height[i] else (top + 1, "The water reaches up to the lower side and no further."),
                    (max(b.height) - b.height[i], "The water runs over the lower side. The higher one does not count.")))
    return question


def settle(side):
    def frame(e):
        b, a = e.b, e.a
        i = getattr(b, side)
        if getattr(a, side) == i:
            return None
        other = b.height[b.right if side == "left" else b.left]
        top = getattr(a, f"{side}_max")
        assert top <= other, "the pointer rule does not hold"
        added = a.water - b.water
        pool = pools(b, a.left, a.right)
        assert sum(pool) == a.water, "the picture does not match the total"
        h = b.height[i]
        if added:
            said = (f"The {side} max is {top}, and the other side has a wall of {other}. "
                    f"Index {i} holds {top} - {h} = {added}.")
        else:
            said = (f"No bar before index {i} on the {side} is higher, so no water stays on it. The {side} max is {top}.")
        p = terrain(a, pool, active=i)
        p["pointers"] = dict(left=b.left, right=b.right)
        return said, p
    return frame


explain(
    "Trapping Rain Water", "bars", "trap",
    plain="Bars of different heights stand side by side, and it rains. How much water stays between them?",
    slow="For every bar, look left and right for the highest bar. With 100,000 bars that is about 10 billion looks. Two pointers look at each bar once.",
    idea="The water above a bar reaches the lower of the highest bars on its two sides. Working inward from the lower "
         "end, one of those two is always known already, so a single pass is enough.",
    time="O(n)", space="O(1)",
    notes={
        "cpp": "The total can reach about 10^5 × 10^5 = 10^10, so water must be long long. int would overflow.",
        "java": "The total can reach about 10^5 × 10^5 = 10^10, so water must be long. int would overflow silently.",
        "python": "Python integers cannot overflow, so the total needs no special type.",
    },
    blocks={
        "init": text("Start at both ends", "Both maximums and the total start at 0.",
                     "left max is the highest bar seen from the left so far, right max from the right."),
        "loop": text("Until the pointers meet", "Each round settles one bar.",
                     "The last bar is the highest one seen, so nothing can stand on top of it."),
        "left-side": text("Left end is lower: settle it", "Update left max, add left max minus the height, and move left.",
                          "right stands at a bar at least as high as left max. So the water here is limited by left max "
                          "alone, whatever lies in between.",
                          "Updating left max after adding would give a negative amount at a new highest bar."),
        "right-side": text("Right end is lower or equal: settle it", "The same, mirrored.",
                           "Now left stands at a bar at least as high as right max, so right max alone decides."),
        "done": text("Every bar is settled", "Return the total."),
        "io": READ_ARRAY,
    },
    frames={
        "init": lambda e: ("Start at both ends. No water is counted yet.",
                           terrain(e.a, [0] * len(e.a.height))),
        "loop": lambda e: MERGE,
        "left-side": asking(settle("left"), water_question("left")),
        "right-side": asking(settle("right"), water_question("right")),
        "done": lambda e: (f"The pointers have met at the highest bar, which holds nothing. In total {e.b.water} "
                           f"unit{'s' if e.b.water != 1 else ''} of water stay.",
                           terrain(e.b, pools(e.b, 0, -1), final=True)),
    },
    cases=[
        case("Example", "Several separate pools.", [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]),
        case("One deep valley", "Every inner bar is under water, up to the lower of the two sides.", [4, 2, 0, 3, 2, 5]),
        case("Only rising", "Water always runs off to the lower side, so nothing stays.", [1, 2, 3, 4]),
        case("Flat top", "Equal bars hold nothing between them.", [3, 3, 3]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Move Zeroes
# ═════════════════════════════════════════════════════════════════════════════

def packed(v, read, active="active"):
    n = len(v.nums)
    tones = ["good" if i < v.write else "" for i in range(n)]
    if read < n and active:
        tones = paint(tones, active, read)
    return picture(v.nums, dict(write=v.write, read=read), {}, tones)


def zero_seen(e):
    read = getattr(e.a, "read", None)
    if read is None or read == getattr(e.b, "read", None):
        return None  # the loop is over
    if e.a.nums[read] != 0:
        return MERGE
    return f"read finds a 0. Leave it, and leave write at index {e.a.write}, where the next kept value will go.", packed(e.a, read, "bad")


def keep_question(e):
    x, r, w = e.b.nums[e.b.read], e.b.read, e.b.write
    if x == 0 or r == w:
        return None
    return packed(e.b, r), ask(f"read finds {x}. Where does it go?", f"index {w}", (f"index {r}", "Then the zeros before it would stay in front."),
                               ("the end", "The end is for the zeros. Kept values go to the front, in their order."))


def keep(e):
    if e.a.write == e.b.write:
        return None
    x, r, w = e.b.nums[e.b.read], e.b.read, e.b.write
    p = packed(e.a, r, None)
    if r == w:
        return f"{x} is not 0 and already in place. The swap changes nothing, and write moves on with read.", p
    return f"{x} is not 0. Swap it with the 0 at index {w}, then move write to {w + 1}.", p


explain(
    "Move Zeroes", "cells", "move_zeroes",
    plain="Move all zeros to the end of the array. The other numbers must keep their order, and no second array may be used.",
    slow="Whenever a zero is found, shift everything after it by one place. With many zeros that is billions of moves. Two pointers go through the array once.",
    idea="Let one pointer read every value and another mark where the next kept value belongs. Everything before write "
         "is finished, and everything between write and read is 0.",
    time="O(n)", space="O(1)",
    notes={
        "cpp": "swap of an element with itself is allowed and does nothing.",
        "java": "Java has no swap for int arrays, so the exchange is written out with a temporary variable.",
        "python": "The right side is evaluated completely before anything is stored, so no temporary variable is needed.",
    },
    blocks={
        "init": text("Nothing kept yet", "write is the index for the next value that is not 0."),
        "scan": text("Read every value once", "read goes through the array from left to right.",
                     "write never passes read, so no value is overwritten before it has been read."),
        "keep": text("Keep a value that is not 0", "Swap it into the write position and move write on.",
                     "Values are kept in the order they are read, so their order does not change. If write is behind read, "
                     "it points at a 0, and the swap sends that 0 backwards.",
                     "Swapping with the last element instead would be just as fast, but it would break the order."),
        "output": text("Print the array", "The zeros have collected at the end by themselves."),
        "io": READ_ARRAY,
    },
    frames={
        "init": lambda e: ("write starts at index 0. The first value that is not 0 belongs there.",
                           picture(e.a.nums, dict(write=0))),
        "scan": zero_seen,
        "keep": asking(keep, keep_question),
    },
    final=("output", lambda e: ("read has passed the end. All kept values are in front, in their original order.",
                                picture(e.a.nums, {}, {}, ["good" if x else "done" for x in e.a.nums]))),
    cases=[
        case("Example", "Three kept values move forward over two zeros.", [0, 1, 0, 3, 12]),
        case("No zeros", "write and read move together, and nothing changes.", [4, -1, 7]),
        case("Zeros in front", "Each kept value travels over the whole run of zeros.", [0, 0, 0, 5, 6]),
        case("Only a zero", "Nothing is kept, so write never moves.", [0]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Sort Colors
# ═════════════════════════════════════════════════════════════════════════════

def flag(v):
    n = len(v.nums)
    tones = ["zero" if i < v.low else "one" if i < v.mid else "two" if i > v.high else "" for i in range(n)]
    return picture(v.nums, dict(low=v.low, mid=v.mid, high=v.high), {}, tones)


def flag_question(e):
    if e.a.mid == e.b.mid and e.a.high == e.b.high:
        return None
    x = e.b.nums[e.b.mid]
    options = {0: "low and mid", 1: "only mid", 2: "only high"}
    mistakes = {0: "That is what happens for a 0.", 1: "That is what happens for a 1.", 2: "That is what happens for a 2."}
    if x == 2:
        mistakes[0], mistakes[1] = "The value coming back from the end is unchecked, so mid must stay and look at it.", "The 2 has to go to the back first."
    return flag(e.b), ask(f"mid finds a {x}. Which pointers move?", options[x], *((options[k], mistakes[k]) for k in options if k != x))


def two_found(e):
    if e.b.mid == e.b.high:
        return f"mid finds a 2. It is already at index {e.b.high}, so only high moves back. Nothing is left to check.", flag(e.a)
    return (f"mid finds a 2. Swap it with index {e.b.high} and move high back. mid stays, because the value that came back is "
            "unchecked.", flag(e.a))


def zero_found(e):
    if e.a.low == e.b.low:
        return None
    where = f"It is already at index {e.b.low}" if e.b.low == e.b.mid else f"Swap it with index {e.b.low}"
    return f"mid finds a 0. {where}. Move low and mid on.", flag(e.a)


explain(
    "Sort Colors", "cells", "sort_colors",
    plain="An array contains only 0s, 1s and 2s. Sort it in a single pass, without a second array.",
    slow="Count the 0s, 1s and 2s, then write them back. That works, but it goes through the array twice.",
    idea="Keep three finished regions: 0s at the front, 1s after them, 2s at the back. mid looks at the first value that "
         "is not sorted yet and sends it to its region.",
    time="O(n), one pass", space="O(1)",
    notes={
        "cpp": "std::sort would give the same output in O(n log n), but the statement asks for one pass.",
        "java": "Java has no swap for int arrays, so a small helper method does it.",
        "python": "In the tuple swap both indices are read before low and mid change, so the order of the lines matters.",
    },
    blocks={
        "init": text("Everything is unsorted", "low and mid start at the front, high at the back.",
                     "Before low: only 0s. From low to mid - 1: only 1s. After high: only 2s. From mid to high: not looked at yet."),
        "loop": text("While something is unsorted", "Runs as long as mid has not passed high.",
                     "high points at a value that has not been looked at yet, so it must be included.",
                     "With mid < high the last value is never checked: 2 0 would come out as 0 2 only by luck, and 2 0 1 would fail."),
        "zero": text("A 0 goes to the front", "Swap it with the value at low, then move both low and mid.",
                     "The value coming back from low is a 1, or the same 0 when low equals mid. It has been checked already, so "
                     "mid may move on."),
        "one": text("A 1 stays", "It is already in the middle region, so only mid moves."),
        "two": text("A 2 goes to the back", "Swap it with the value at high, then move high only.",
                    "The value coming back from high has not been looked at yet, so mid must stay and check it.",
                    "Moving mid here as well is the classic mistake: a 0 brought back from the end would stay in the middle."),
        "output": text("Print the array", "mid has passed high, so no unsorted value is left."),
        "io": READ_ARRAY,
    },
    frames={
        "init": lambda e: ("low and mid start at the front, high at the back. Nothing is sorted yet.", flag(e.a)),
        "loop": lambda e: MERGE,
        "zero": asking(zero_found, flag_question),
        "one": asking(lambda e: ("mid finds a 1. It belongs in the middle, so only mid moves on.", flag(e.a))
                      if e.a.mid != e.b.mid else None, flag_question),
        "two": asking(two_found, flag_question),
    },
    final=("output", lambda e: ("mid has passed high, so every value is in its region. The array is sorted.",
                                picture(e.a.nums, {}, {}, [("zero", "one", "two")[x] for x in e.a.nums]))),
    cases=[
        case("Example", "All three branches run.", [2, 0, 2, 1, 1, 0]),
        case("A 0 comes back", "The swap with high brings a 0 to mid. This is why mid must stay.", [2, 1, 0]),
        case("A 0 behind 1s", "The 0 changes places with the first 1, which has been checked already.", [1, 1, 0]),
        case("Already sorted", "The 0 swaps with itself, and the order does not change.", [0, 1, 2]),
    ])
