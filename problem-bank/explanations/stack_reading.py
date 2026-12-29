"""Reading a text from left to right, with a stack for everything that is not finished yet."""
from board import ask, board, grid, intro
from dp_lines import plural
from engine import MERGE, case, explain, text
from graph_draw import memory, names, opening
from stack_draw import pile


def read(chars, i=None, tone="now", title="s", name="s", heads=None):
    """The text that is read. Everything before place i is done."""
    n = len(chars)
    tones = {} if i is None else {**{k: "out" for k in range(min(i, n))}, **({i: tone} if i < n else {})}
    return grid(name, [c if c != " " else "_" for c in chars], title, cols=range(n) if n <= 13 else None, tones=tones)


def begin(**more):
    memory.clear()
    memory.update(i=-1, **more)


# ═════════════════════════════════════════════════════════════════════════════
# Valid Parentheses
# ═════════════════════════════════════════════════════════════════════════════

WANT = {"(": ")", "[": "]", "{": "}"}


def par(s, waiting, i=None, tone="now", tones=None, **values):
    return board(read(s, i, tone), *pile(waiting, memory["size"], "waiting: which bracket has to close next (top on the right)", tones), **values)


def par_start(e):
    s = e.a.s
    deep = most = 0
    for c in s:
        deep = max(0, deep + (1 if c in WANT else -1))
        most = max(most, deep)
    begin(size=max(4, most + 1))
    return "Go through the text. For every opening bracket, note which closing bracket has to come for it. The latest note is always at the top.", par(s, [])


def par_open(e):
    memory["i"] += 1
    if e.alone:
        return MERGE
    v = e.a
    top = len(v.waiting) - 1
    return (f"{v.c} opens. So a {v.waiting[-1]} must come at some point. Put it on top: it has to be closed before everything below.", par(v.s, v.waiting, memory["i"], tones={top: "now"}),
            ask(f"{v.c} opens. What is put on the stack?", v.waiting[-1], (v.c, "That would work too, but then every closing bracket has to be translated back. This program notes what it waits for.")) if memory["i"] else None)


def par_close(e):
    v, before = e.a, e.b.waiting
    i = memory["i"]
    if e.returned:
        if not before:
            return f"{v.c} closes, but nothing is open: the stack is empty. So the text is wrong: false.", par(v.s, before, i, "bad", answer="false")
        return (f"{v.c} closes, but the bracket that was opened last waits for {before[-1]}. Wrong kind or wrong order: false.", par(v.s, before, i, "bad", {len(before) - 1: "bad"}, answer="false"),
                ask(f"The top of the stack waits for {before[-1]}. Now comes {v.c}. What does that mean?", "the text is wrong", ("go on, it may come later", f"The bracket opened last has to be closed first. {v.c} is too early."), ("take it off", "It does not fit.")))
    return (f"{v.c} closes, and the top waits for exactly that. They belong together, so take the note off." + (" The stack is empty: everything so far is closed." if not v.waiting else f" Next, {v.waiting[-1]} is awaited."), par(v.s, v.waiting, i, "good"),
            ask(f"The top of the stack waits for {before[-1]}. Now comes {v.c}. What happens?", "the top is taken off", ("the whole stack is emptied", "Each closing bracket closes exactly one."), ("false", "It fits.")))


def par_done(e):
    v = e.b
    if e.result:
        return "The text is finished and nothing is waiting any more. Every bracket found its partner: true.", par(v.s, v.waiting, len(v.s), answer="true")
    return f"The text is finished, but {names(v.waiting)} {'is' if len(v.waiting) == 1 else 'are'} still awaited. Something was never closed: false.", par(v.s, v.waiting, len(v.s), tones={k: "bad" for k in range(len(v.waiting))}, answer="false")


def boxes_in(s, waiting, tones=None, wait_tones=None, **values):
    return board(grid("s", list(s), "s", cols=range(len(s)), tones=tones), grid("w", list(waiting) + [None] * (4 - len(waiting)), "waiting for", tones=wait_tones), **values)


explain(
    "Valid Parentheses", "board", "is_valid",
    plain="A text of brackets. Is every bracket closed by one of the same kind, and in the right order?",
    slow="Deleting neighbouring pairs such as () again and again: up to 2.5 billion steps for 100,000 brackets.",
    idea="The bracket that was opened LAST has to be closed FIRST. That is exactly what a stack does: the last thing you put on is the first thing you take off. So note for every opening bracket what has to close it, and compare with the top.",
    recipe=dict(keep="A stack of the closing brackets that are still awaited.", start="An empty stack.", step="Opening: put its partner on the stack. Closing: it must be equal to the top, which is then taken off.",
                why="Brackets are nested like boxes in boxes. The innermost open box is always at the top.", answer="true, if nothing went wrong and the stack is empty at the end."),
    time="O(n)", space="O(n)", legend={"now": "this bracket", "good": "fits", "bad": "does not fit", "out": "done", "a": "outer", "b": "inner"},
    why=intro("Boxes in boxes.",
              ("( [ ] ) is a box inside a box. You cannot close the outer one before the inner one. So the order of closing is the opposite of the order of opening.", boxes_in("([])", "", {0: "a", 3: "a", 1: "b", 2: "b"})),
              ("Counting is not enough: ( [ ) ] has one of each, but the round box is closed while the square one inside is still open. That is wrong.", boxes_in("([)]", "", {0: "a", 2: "bad", 1: "b"})),
              ("So keep notes on a pile. After ( and [, the pile says: ), and on top of it ]. Only the top note counts: ] must come first.", boxes_in("([])", ")]", {0: "out", 1: "out"}, {0: "a", 1: "b"}),
               ask("The text so far is { ( [. Which bracket must close first?", "]", ("}", "That one was opened first, so it closes last."), (")", "[ was opened after it and has to be closed before."))),
              label="The key insight"),
    notes={"cpp": "waiting.back() is only read if the stack is not empty. The || takes care of that.", "java": "peek() returns a Character. Comparing it with the char c compares the values, because one side is a plain char.",
           "python": "A list is a stack: append puts on top, pop takes off, [-1] is the top."},
    blocks={
        "start": text("Which bracket belongs to which", "A small table of partners, and an empty stack."),
        "open": text("An opening bracket", "Puts the bracket that will have to close it on top of the stack."),
        "close": text("A closing bracket", "It must be what the top is waiting for. Then the top is taken off.", None, "Without the test for an empty stack, a text like ) would crash."),
        "done": text("Is anything still open?", "Only an empty stack means that everything was closed.", None, "Always returning true here would accept a text like ((."),
        "io": text("Read the input", "Reads the text and prints true or false."),
    },
    frames={"start": opening("waiting")(par_start), "open": par_open, "close": par_close, "done": par_done},
    cases=[
        case("Example", "Boxes in boxes, all in order.", "([]{})"),
        case("Wrong order", "One of each kind, but crossed.", "([)]"),
        case("Never closed", "The text ends too early.", "(("),
        case("Closed too early", "Nothing is open.", ")("),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Min Stack
# ═════════════════════════════════════════════════════════════════════════════

def tower(e, i=None, tones=None, out_tone=None, **values):
    ops = e.a.ops
    short = [o[1] if o[0] == "push" else o[0] for o in ops]
    outs = memory["outs"]
    return board(read(short, i, title="the operations (a number means: push it)", name="ops"), *pile(e.a.stack, memory["size"], "the stack (its top is on the right)", tones, heads=["value", "smallest"]),
                 grid("out", list(e.a.out) + [None] * (outs - len(e.a.out)), "printed", tones={len(e.a.out) - 1: out_tone} if out_tone else {}), **values)


def tower_start(e):
    high = most = 0
    for o in e.a.ops:
        high += {"push": 1, "pop": -1}.get(o[0], 0)
        most = max(most, high)
    begin(size=max(4, most + 1), outs=max(1, sum(o[0] in ("top", "min") for o in e.a.ops)))
    return "Every place of the stack will hold two numbers: the value itself, and the smallest value from the bottom up to here.", tower(e)


def tower_push(e):
    memory["i"] += 1
    if e.a.op != "push":
        return MERGE
    v = e.a
    below = e.b.stack[-1][1] if e.b.stack else None
    said = f"push {v.x}: the stack is empty, so {v.x} is the smallest itself." if below is None else f"push {v.x}: the smallest so far is {below}. The smaller one of {v.x} and {below} is {v.smallest}. Store both numbers together."
    return said, tower(e, memory["i"], {len(v.stack) - 1: "now"}), ask(f"The smallest number so far is {below}. Now {v.x} is pushed. What is stored as the smallest?", v.smallest, (max(v.x, below), f"{min(v.x, below)} is smaller.")) if below is not None and below != v.x else None


def tower_pop(e):
    if e.a.op != "pop":
        return MERGE
    gone, low = e.b.stack[-1]
    left = e.a.stack
    return (f"pop: {gone} goes, and its note goes with it." + (f" Below it, the old smallest number is still written: {left[-1][1]}. Nothing has to be searched." if left else " The stack is empty."), tower(e, memory["i"], {len(left) - 1: "good"} if left else {}),
            ask(f"{gone} is taken off. Now the smallest is ...", left[-1][1], (low, "That note belonged to the number that has just gone."), (left[-1][0], "That is the value on top, not the smallest one.")) if left and (low != left[-1][1] or left[-1][0] != left[-1][1]) else None)


def tower_look(kind, row, said):
    def frame(e):
        if e.a.op != kind:
            return MERGE
        picture = tower(e, memory["i"], None, "good")
        picture["board"]["grids"][1]["tones"] = {(row, len(e.a.stack) - 1): "good"}
        return said.format(e.a.out[-1]), picture
    return frame


def notes_on(values, lows, tones=None, **more):
    pad = [None] * (4 - len(values))
    return board(grid("t", [list(values) + pad, list(lows) + pad], "a stack (its top is on the right)", heads=["value", "smallest"], tones=tones), **more)


explain(
    "Min Stack", "board", "run",
    plain="An ordinary stack, but it can also tell its smallest number at any time, at once.",
    slow="Searching the whole stack at every min: up to 2.5 billion steps for 100,000 operations.",
    idea="Remembering only ONE smallest number is not enough: when it is popped, you need the one before it. So let every place remember the smallest number up to itself. When the top goes, its note goes too, and the note below is right again.",
    recipe=dict(keep="For every place two numbers: the value, and the smallest one from the bottom up to here.", start="An empty stack.", step="push: the new note is the smaller one of x and the note below. pop: take both off.",
                why="What lies below a place never changes as long as the place exists. So its note stays right.", answer="top reads the value of the top place, min reads its note."),
    time="O(1) for each operation", space="O(n)", legend={"now": "just pushed", "good": "read, or valid now", "out": "done", "bad": "lost"},
    why=intro("Notes that disappear at the right moment.",
              ("The stack holds 5, 2 and 8. The smallest number is 2. Easy: remember 2 in a variable.", notes_on([5, 2, 8], [None, None, None], {(0, 1): "good"}, smallest=2)),
              ("But now 8 and 2 are popped. The variable still says 2, and that is wrong. Which one is the smallest now? You would have to search the whole stack again.", notes_on([5], [None], {(0, 0): "bad"}, smallest="2 ?")),
              ("So write a note at every place: the smallest number from the bottom up to here. At 5: 5. At 2: 2. At 8: still 2.", notes_on([5, 2, 8], [5, 2, 2], {(1, 0): "now", (1, 1): "now", (1, 2): "now"}),
               ask("The notes are 5, 2, 2. Now 4 is pushed on top. What is its note?", 2, (4, "2 is still below, and it is smaller."), (5, "5 is not the smallest."))),
              ("Pop 8 and 2 again: their notes go with them, and the top note says 5. Right at once, without any search.", notes_on([5], [5], {(1, 0): "good"})),
              label="The key insight"),
    notes={"cpp": "A pair keeps the value and its note together, so they are always pushed and popped together.", "java": "An int[] with two entries keeps the value and its note together.", "python": "A tuple keeps the value and its note together."},
    blocks={
        "start": text("An empty stack", "Each place will hold a pair: value and smallest so far."),
        "push": text("push x", "The note is the smaller one of x and the note below."),
        "pop": text("pop", "Takes off the value and its note together.", "The note below is still right, because nothing below has changed."),
        "top": text("top", "Reads the value of the top place."),
        "min": text("min", "Reads the note of the top place. No search."),
        "done": text("The answers", "Everything that top and min have reported."),
        "io": text("Read the input", "Reads the operations and prints the answers."),
    },
    frames={"start": opening("out")(tower_start), "push": tower_push, "pop": tower_pop, "top": tower_look("top", 0, "top: read the value of the top place: {}."), "min": tower_look("min", 1, "min: read the note of the top place: {}. One look."),
            "done": lambda e: (f"All operations are done. Printed: {', '.join(map(str, e.result))}.", tower(e, len(e.a.ops)))},
    cases=[
        case("Example", "The smallest number is popped, and the old one is back.", ["push -2", "push 0", "push -3", "min", "pop", "top", "min"]),
        case("Equal numbers", "The same smallest number twice.", ["push 4", "push 4", "pop", "min"]),
        case("Growing", "The first number stays the smallest.", ["push 1", "push 5", "push 9", "min", "top"]),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Evaluate Reverse Polish Notation
# ═════════════════════════════════════════════════════════════════════════════

SIGN = {"+": "+", "-": "-", "*": "·", "/": "/"}


def rpn(e, stack, i=None, tones=None, **values):
    return board(read(e.a.tokens, i, title="the expression", name="tokens"), *pile(stack, memory["size"], tones=tones), **values)


def rpn_start(e):
    deep = most = 0
    for t in e.a.tokens:
        deep += -1 if t in SIGN else 1
        most = max(most, deep)
    begin(size=max(4, most + 1))
    return "Read from left to right. Numbers have to wait on the stack until an operator needs them.", rpn(e, [])


def rpn_number(e):
    memory["i"] += 1
    v = e.a
    if v.token in SIGN:
        return MERGE
    return f"{v.token} is a number. Nobody needs it yet, so put it on the stack.", rpn(e, v.stack, memory["i"], {len(v.stack) - 1: "now"})


def rpn_operands(e):
    v, old = e.a, e.b.stack
    n = len(old)
    return (f"{v.token} is an operator. It needs the last two numbers: first take off {v.b}, then {v.a}. {v.b} was on top, so it is the RIGHT one: {v.a} {SIGN[v.token]} {v.b}.", rpn(e, old, memory["i"], {n - 2: "a", n - 1: "b"}, left=v.a, right=v.b),
            ask(f"The top two are {v.a} and, on top, {v.b}. Now comes {v.token}. What is computed?", f"{v.a} {SIGN[v.token]} {v.b}", (f"{v.b} {SIGN[v.token]} {v.a}", "The top number came last, so it is the right one.")) if v.a != v.b else None)


def rpn_compute(e):
    v = e.a
    x = v.stack[-1]
    note = ""
    if v.token == "/" and v.a % v.b:
        note = f" The part after the point is dropped, towards 0: {v.a / v.b:.2f} becomes {x}."
    return (f"{v.a} {SIGN[v.token]} {v.b} = {x}.{note} The result is an ordinary number, so it goes back onto the stack and may be needed again.", rpn(e, v.stack, memory["i"], {len(v.stack) - 1: "good"}),
            ask(f"What is {v.a} / {v.b} here?", x, (v.a // v.b, "Dropping the part after the point means rounding towards 0, not down."), (x + (1 if v.a * v.b > 0 else -1), "It is not rounded to the nearest number.")) if v.token == "/" and v.a % v.b else None)


def heap(tokens, waiting, tones=None, wait_tones=None, **values):
    return board(grid("t", tokens, "the expression", cols=range(len(tokens)), tones=tones), grid("w", list(waiting) + [None] * (4 - len(waiting)), "waiting numbers", tones=wait_tones), **values)


explain(
    "Evaluate Reverse Polish Notation", "board", "evaluate",
    plain="An expression where every operator stands BEHIND its two numbers: 2 1 + 3 * means (2 + 1) · 3. No brackets are needed. What is the result?",
    slow="Searching for the first operator again and again and replacing three tokens by one: up to 25 million steps for 10,000 tokens.",
    idea="When an operator comes, its two numbers are always the last two results that nobody has used yet. So keep unused numbers on a stack. An operator takes two off and puts its result back.",
    recipe=dict(keep="A stack of numbers that nobody has used yet.", start="An empty stack.", step="Number: put it on top. Operator: take two off, compute, put the result back.",
                why="An operator belongs to what stands directly before it. That is always at the top.", answer="The only number that is left."),
    time="O(tokens)", space="O(tokens)", legend={"now": "this token", "a": "left number", "b": "right number", "good": "the result", "out": "done"},
    why=intro("First the numbers, then what to do with them.",
              ("(2 + 1) · 3 needs brackets. Written as 2 1 + 3 * it does not: the order is clear. Take 2 and 1, add them. Take the result and 3, multiply them.", heap(["2", "1", "+", "3", "*"], [])),
              ("2 and 1 have to wait: nobody knows yet what to do with them. Then + comes, and it always means the LAST two.", heap(["2", "1", "+", "3", "*"], [2, 1], {0: "out", 1: "out", 2: "now"}, {0: "a", 1: "b"}),
               ask("5 waits, then 9, then 4. Now a minus comes. What is computed?", "9 - 4", ("4 - 9", "4 came last, so it is the right one."), ("5 - 9", "Only the last two are taken. 5 has to wait."))),
              ("Their result, 3, waits as well. It is now a number like any other. 3 comes, then *: 3 · 3 = 9. One number is left, and that is the answer.", heap(["2", "1", "+", "3", "*"], [9], {k: "out" for k in range(5)}, {0: "good"})),
              label="The key insight"),
    notes={"cpp": "/ drops the part after the point by itself. A token like -3 is longer than one character, so it is no operator.", "java": "/ drops the part after the point by itself. A token like -3 is longer than one character, so it is no operator.",
           "python": "int(a / b) drops the part after the point. a // b would round down: -7 // 2 is -4, but we need -3."},
    blocks={
        "start": text("An empty stack", "For numbers that nobody has used yet."),
        "number": text("A number", "It has to wait, so it goes on top."),
        "operands": text("Take two off", "The first one taken off is the right one, because it came last.", None, "Mixing up the two gives wrong results for minus and division."),
        "compute": text("Compute and put back", "The result waits for the next operator, like any other number."),
        "done": text("The last number", "Every operator turns two numbers into one. At the end, exactly one is left."),
        "io": text("Read the input", "Splits the line at the spaces, and prints the result."),
    },
    frames={"start": opening("stack")(rpn_start), "number": rpn_number, "operands": rpn_operands, "compute": rpn_compute,
            "done": lambda e: (f"Everything is read. One number is left on the stack: {e.result}.", rpn(e, e.b.stack, len(e.b.tokens), {0: "good"}, answer=e.result))},
    cases=[
        case("Example", "(2 + 1) · 3", "2 1 + 3 *"),
        case("Division inside", "4 + 13 / 5: the 4 has to wait.", "4 13 5 / +"),
        case("Negative division", "Rounding goes towards 0.", "7 -3 /"),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Basic Calculator II
# ═════════════════════════════════════════════════════════════════════════════

def calc(e, i=None, tones=None, tone="now", **values):
    v = e.a
    return board(read(v.expression + "+", i, tone, "the expression, with an extra + at the end", "expr"), *pile(v.terms, memory["size"], "terms: what will be added up (top on the right)", tones), sign=v.sign.replace("*", "·"), number=v.number, **values)


def calc_start(e):
    signs = sum(c in "+-" for c in e.a.expression.replace(" ", ""))
    begin(size=max(4, signs + 2), used=0)
    return "sign is the operator BEFORE the current number. At the beginning it is a plus. An extra + at the end makes sure that the last number is used, too.", calc(e)


def calc_digit(e):
    memory["i"] += 1
    v, i = e.a, memory["i"]
    if v.c.isdigit():
        if e.b.number:
            return f"{v.c}: the number goes on. {e.b.number} · 10 + {v.c} = {v.number}.", calc(e, i), ask(f"The number so far is {e.b.number}. Now comes the digit {v.c}. What is the number?", v.number, (e.b.number + int(v.c), "The old digits move one place to the left: times 10."), (int(v.c), f"The {e.b.number} before it belongs to the same number."))
        return f"{v.c} is a digit. The number is {v.number} so far." + (" We do not use it yet: perhaps more digits follow." if not v.terms else ""), calc(e, i)
    if v.c == " ":
        return "A space. Nothing happens.", calc(e, i)
    return MERGE


def calc_use(e):
    b, v = e.b, e.a
    if v.sign not in "+-":
        return MERGE
    top = len(v.terms) - 1
    why = "the extra + at the end" if memory["i"] == len(v.expression) else SIGN[v.c]
    return f"Here comes {why}. So the number {v.number} is complete, and the sign before it was {v.sign}. Put {v.terms[-1]} on the stack: {'it is a term of its own, at least for now' if top == 0 else 'a new term'}.", calc(e, memory["i"], {top: "now"})


def calc_times(e):
    b, v = e.b, e.a
    if v.sign not in "*/" or len(b.terms) == 0 or b.terms == v.terms and e.alone:
        return MERGE
    old, new = b.terms[-1], v.terms[-1]
    sign = SIGN[v.sign]
    note = " The part after the point is dropped." if v.sign == "/" and old % v.number else ""
    return (f"The number {v.number} is complete, and the sign before it was {sign}. Times and divide bind tighter: do it NOW with the last term. {old} {sign} {v.number} = {new}.{note}", calc(e, memory["i"], {len(v.terms) - 1: "good"}),
            ask(f"{f'The only term is {old}' if len(b.terms) == 1 else 'The terms are ' + ', '.join(map(str, b.terms))}. The sign is {sign}, the number is {v.number}. What happens?", f"the last term becomes {new}", (f"{v.number} is put on the stack", "Times and divide must not wait. They belong to the term before."), *([(f"the sum of all terms is taken {sign} {v.number}", "Only the last term belongs to it.")] if len(b.terms) > 1 else [])))


def calc_next(e):
    v = e.a
    if memory["i"] == len(v.expression):
        return MERGE
    return f"Remember {SIGN[v.sign]} as the sign for the next number, and start that one at 0.", calc(e, memory["i"])


def terms(cells, marks_=None, piles=(), pile_tones=None, **values):
    return board(grid("x", cells, "the expression", cols=range(len(cells)), tones=marks_), grid("t", list(piles) + [None] * (4 - len(piles)), "terms", tones=pile_tones), **values)


explain(
    "Basic Calculator II", "board", "calculate",
    plain="Compute an expression such as 14 - 3 / 2. Times and divide come before plus and minus.",
    slow="Going over the text once for all · and / and rewriting it, then again for + and -, is slow and full of special cases.",
    idea="Every expression is a sum of terms: 14 - 3 / 2 is 14 plus (-3 / 2). A plus or minus begins a new term. A times or divide changes only the LAST term, at once. So keep the terms on a stack and add them up at the end.",
    recipe=dict(keep="A stack of terms, the current number, and the sign before it.", start="No terms, number 0, sign +.", step="Digit: extend the number. Operator: the number before it is complete. Use it with the OLD sign, then remember the new one.",
                why="After + or -, a term may still grow by times or divide. But no other term is touched by that, so the last one is enough.", answer="The sum of all terms."),
    time="O(n)", space="O(n)", legend={"now": "this character, or the new term", "good": "the last term, changed", "out": "done", "a": "first term", "b": "second term", "c": "third term"},
    why=intro("A sum of blocks.",
              ("3 + 2 · 4 - 6 / 3. Where would you put brackets? Around everything that times and divide hold together.", terms(["3", "+", "2", "·", "4", "-", "6", "/", "3"], {0: "a", 2: "b", 3: "b", 4: "b", 6: "c", 7: "c", 8: "c"})),
              ("So it is a sum of three terms: 3, then 2 · 4 = 8, then -(6 / 3) = -2. Together 9.", terms(["3", "+", "2", "·", "4", "-", "6", "/", "3"], {0: "a", 2: "b", 3: "b", 4: "b", 6: "c", 7: "c", 8: "c"}, [3, 8, -2], {0: "a", 1: "b", 2: "c"})),
              ("Reading from the left, 2 looks like a term of its own at first. Then · comes: the 2 on top becomes 2 · 4. The 3 below is never touched.", terms(["3", "+", "2", "·", "4", "-", "6", "/", "3"], {0: "out", 1: "out", 2: "out", 3: "out", 4: "now"}, [3, 8], {1: "good"}),
               ask("5 - 2 · 3: the terms are 5 and -2 when · 3 comes. What happens?", "-2 becomes -6", ("5 - 2 = 3 becomes 9", "Only the last term belongs to the 3."), ("3 is put on the stack", "Times has to be done at once."))),
              label="The key insight"),
    notes={"cpp": "/ drops the part after the point by itself, also for a negative term.", "java": "/ drops the part after the point by itself, also for a negative term.", "python": "int(a / b) drops the part after the point. a // b would round -3 / 2 down to -2, but we need -1."},
    blocks={
        "start": text("A plus before the first number", "The first number is an ordinary term, as if there were a + before it."),
        "digit": text("A digit", "Numbers can have several digits: the old ones move one place to the left. Spaces are skipped."),
        "add": text("Plus or minus: a new term", "A minus is stored inside the term, as a negative number. So at the end everything can simply be added."),
        "multiply": text("Times or divide: change the last term", "Takes the last term off, computes, and puts the result back.", None, "If this waited until the end, plus and minus would be done first."),
        "next": text("Remember the new sign", "The operator just read belongs to the NEXT number."),
        "done": text("Add up", "All times and divide signs are gone, so the order does not matter any more."),
        "io": text("Read the input", "Reads the whole line, with its spaces, and prints the result."),
    },
    frames={"start": opening("terms")(calc_start), "digit": calc_digit, "add": calc_use, "multiply": calc_times, "next": calc_next,
            "done": lambda e: (f"Everything is read. " + (f"Add up the terms: {' + '.join(str(t) if t >= 0 else f'({t})' for t in e.b.terms)} = {e.result}." if len(e.b.terms) > 1 else f"There is only one term, so the answer is {e.result}."), calc(e, len(e.b.expression) + 1, {k: "good" for k in range(len(e.b.terms))}, answer=e.result))},
    cases=[
        case("Example", "3 waits, and 2 · 2 is done first.", "3+2*2"),
        case("Two digits and a division", "-3 / 2 is dropped to -1.", "14-3/2"),
        case("A chain", "The last term changes several times.", "2*3*4-5"),
        case("With spaces", "Spaces are skipped.", " 3/2 "),
    ])


# ═════════════════════════════════════════════════════════════════════════════
# Decode String
# ═════════════════════════════════════════════════════════════════════════════

def deco(e, i=None, tones=None, tone="now", **values):
    v = e.a
    return board(read(v.s, i, tone), *pile([(t or '""', k) for t, k in v.stack], memory["size"], "unfinished work outside (its top is on the right)", tones, heads=["text before", "times"]), text=v.text or "(empty)", times=v.times, **values)


def deco_start(e):
    deep = most = 0
    for c in e.a.s:
        deep += {"[": 1, "]": -1}.get(c, 0)
        most = max(most, deep)
    begin(size=max(3, most + 1))
    return "text is what we have built on the current level. times is the number that is being read. Both are empty.", deco(e)


def deco_digit(e):
    memory["i"] += 1
    v = e.a
    if not v.c.isdigit():
        return MERGE
    return (f"{v.c} is a digit: times = {v.times}." if not e.b.times else f"{v.c}: the number goes on. {e.b.times} · 10 + {v.c} = {v.times}."), deco(e, memory["i"])


def deco_open(e):
    v = e.a
    if v.c != "[":
        return MERGE
    before, k = v.stack[-1]
    return (f"[ opens a new level. Put the unfinished work aside: the text before, {before or 'empty so far'}, and the {k}. Inside the bracket we begin again with an empty text.", deco(e, memory["i"], {len(v.stack) - 1: "now"}),
            ask("A [ opens. What has to be remembered?", "the text before it, and the number", ("only the number", "Then the text before the bracket would be lost."), ("only the text before it", "Then nobody would know how often to repeat.")) if len(v.stack) == 1 and "]" not in v.s[:memory["i"]] else None)


def deco_close(e):
    v, b = e.a, e.b
    if v.c != "]":
        return MERGE
    before, k = b.stack[-1]
    inside = b.text
    return (f"] closes this level. Its text is {inside}. The top says: {k} times, behind {before or 'nothing'}. So {before + ' + ' if before else ''}{k} · {inside} = {v.text}.", deco(e, memory["i"], None, "good"),
            ask(f"Inside stands {inside}. The top says: text before {before or 'empty'}, {k} times. What is the new text?", v.text, *([(before + inside, f"{inside} has to be repeated {k} times.")] if k > 1 else []), *([((before + inside) * k, f"Only the inside is repeated, not the {before} before it.")] if before else [(inside + str(k), "The number says how often, it is not written down.")])))


def deco_letter(e):
    v = e.a
    if v.c.isdigit() or v.c in "[]":
        return MERGE
    return f"{v.c} is a letter. Append it to the text of this level: {v.text}.", deco(e, memory["i"])


NEST = list("3[a2[c]]")


def nest(tones=None, **values):
    return board(grid("s", NEST, "s", cols=range(8), tones=tones), **values)


explain(
    "Decode String", "board", "decode",
    plain="3[ab] means ab three times: ababab. Brackets can stand inside brackets. Write out the whole text.",
    slow="Searching for the innermost bracket and replacing it, again and again, copies the whole text each time.",
    idea="When a bracket opens, the work outside has to pause: put the text so far and the number aside, on a stack. When it closes, the inside is complete. Take the latest paused work from the top, append the inside k times, and go on there.",
    recipe=dict(keep="The text of the current level, and a stack of paused levels: text before, and how many times.", start="Empty text, empty stack.", step="Letter: append. Digit: extend the number. [: pause. ]: finish this level and return to the one outside.",
                why="The bracket that was opened last closes first. So the paused work that is needed next is always on top.", answer="The text, when everything is read."),
    time="O(length of the result · depth)", space="O(length of the result)", legend={"now": "this character", "good": "a level is finished", "out": "done", "a": "outer level", "b": "inner level"},
    why=intro("Put your work aside, and come back to it.",
              ("3[a2[c]]: the outer bracket says 3 times. But what is inside is not known yet, because there is another bracket in it.", nest({0: "a", 1: "a", 2: "a", 7: "a", 3: "b", 4: "b", 5: "b", 6: "b"})),
              ("So the outer work has to wait: \"I have an a, and then comes something 2 times\". First the inner one is done: 2[c] = cc.", nest({**{k: "out" for k in (0, 1, 2, 7)}, 3: "b", 4: "b", 5: "b", 6: "b"}, waiting="a, 2 times", inside="c")),
              ("Back to the outer one: a and cc make acc. And that 3 times: accaccacc. Whoever was put aside last comes back first: a stack.", nest({k: "a" for k in range(8)}, inside="acc", result="accaccacc"),
               ask("What is 2[b3[a]]?", "baaabaaa", ("bbaaaaaa", "The b belongs to the outer bracket: it is repeated together with aaa."), ("baba", "The a stands 3 times inside."))),
              label="The key insight"),
    notes={"cpp": "text is copied when a bracket closes. That is fine, because the result has at most 100,000 letters.", "java": "Two stacks, one for the texts and one for the numbers, are always pushed and popped together.", "python": "text * count repeats a text, and + puts two texts together."},
    blocks={
        "start": text("Nothing yet", "An empty text on the outermost level."),
        "digit": text("A digit", "The number can have several digits: the old ones move one place to the left."),
        "open": text("A level opens", "The text so far and the number go onto the stack. Inside, everything begins anew.", None, "Without setting times back to 0, the next number would begin with the old digits."),
        "close": text("A level closes", "Its text is appended to the paused one, as many times as noted."),
        "letter": text("A letter", "It belongs to the text of the current level."),
        "done": text("The whole text", "Every bracket is closed, so the text is complete."),
        "io": text("Read the input", "Reads the text and prints it decoded."),
    },
    frames={"start": opening("stack")(deco_start), "digit": deco_digit, "open": deco_open, "close": deco_close, "letter": deco_letter,
            "done": lambda e: (f"Everything is read: {e.result}.", deco(e, len(e.b.s), answer=e.result))},
    cases=[
        case("Example", "A bracket inside a bracket.", "3[a2[c]]"),
        case("Side by side", "One after the other, and a letter at the end.", "2[ab]3[c]d"),
        case("Two digits", "10 times.", "10[z]"),
    ])
