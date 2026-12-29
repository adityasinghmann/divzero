"""How an explanation is declared, recorded and checked.

An explanation has two parts, written by hand:

* solutions/<slug>/main.cpp, Main.java and main.py: complete programs. A comment line such as
  "//@ init" (or "#@ init") starts a named block that lasts until the next such comment; "-" starts
  lines that belong to no block. The same block names appear in all three languages, which is what
  lets one animation serve all of them.
* a call to explain(...) in a topic file: what each block does, the inputs to animate, and one
  function per block that turns what the block did into a caption and a picture.

The steps themselves are not written by hand. main.py is run on every input under a tracer, and each
time it leaves a block, the block's function gets the program's real variables before and after.
"""
import ast
import contextlib
import copy
import io
import re
import sys
from collections import deque
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
FILES = {"cpp": "main.cpp", "java": "Main.java", "python": "main.py"}

# Limits that keep a picture readable on a phone and a file small.
MAX_CELLS = 18
MAX_STEPS = 60
MAX_CAPTION = 230
MAX_COLS, MAX_ROWS = 13, 10
MAX_QUESTIONS = 5
MAX_LINE = 88

EXPLANATIONS = []

# Returned by a block's function when the block ran but needs no picture of its own: its lines are
# lit together with those of the next step.
MERGE = object()


def text(title, does, why=None, without=None, unreached=False):
    """One block's explanation: what it does, why that is right, what breaks without it.
    unreached: no valid input ever runs this block."""
    return dict(title=title, does=does, why=why, without=without, unreached=unreached)


def picture(cells, pointers=None, values=None, tones=None, **extra):
    """What a step shows. Extra: span=(from, to, level), pool=[water per cell], out=[lines]."""
    state = dict(cells=list(cells), pointers=dict(pointers or {}), values=dict(values or {}), **extra)
    if tones and any(tones):
        state["tones"] = list(tones)
    return state


def case(label, note, *args):
    return dict(label=label, note=note, args=args)


def explain(title, view, function, idea, time, space, blocks, frames, cases, notes=None, final=None,
            plain=None, slow=None, recipe=None, rule=None, smaller=None, why=None, legend=None, watch=()):
    """
    plain: the task in everyday words. slow: what the obvious solution costs.
    recipe: five answers, to the questions of one of the RECIPEs below. rule: its formula, for
    board.formula. smaller: how to save memory. why: an opening case from board.why_tree or board.intro.
    legend: {tone: meaning}, where the usual meanings (see the client's legendOf) do not fit.
    view: "cells", "bars" or "board" (see board.py). function: the function in main.py whose run is recorded, or several.
    frames: {block: f(e)}, where e has the variables before (e.b) and after (e.a) the block, whether
    it returned from the function (e.returned) and with what (e.result). e.alone says that a single line
    ran: for a block that starts with a loop, that is the visit to its head that ends it. e.calls has the variables of
    all calls of the recorded functions that are open, the outermost first. Copies of a tree node share its id. f returns (caption, picture)
    or (caption, picture, question from board.ask), a list of those, None to show nothing, or MERGE.
    A block that waits for a recursive call ends after everything the call shows. A frame named "block>" runs when it begins.
    final: (block, f(e)) adds a last step after the function has finished.
    watch: names of global variables that e.b and e.a should have as well.
    """
    EXPLANATIONS.append(dict(title=title, view=view, function=function, idea=idea, time=time, space=space,
                             blocks=blocks, frames=frames, cases=cases, notes=notes or {}, final=final,
                             plain=plain, slow=slow, recipe=recipe, rule=rule, smaller=smaller, why=why, legend=legend, watch=watch))


# The questions every dynamic programming solution answers, in this order.
RECIPE = dict(box="What does one box mean?", choice="What is the last choice?", start="What is known at the start?",
              order="In which order are the boxes filled?", answer="Where is the answer?")
# The same for recursion on trees, for graphs, and for everything else.
TREE_RECIPE = dict(ask="What does one call answer?", empty="What if there is no node?", join="What does a node do with the answers?",
                   why="Why is that enough?", answer="Where is the answer?")
PATTERN_RECIPE = dict(keep="What do we remember?", start="What do we know at the start?", step="What is one step?",
                      why="Why is that enough?", answer="Where is the answer?")
GRAPH_RECIPE = dict(graph="What are the points and the links?", memory="What do we remember?", step="What is one step?",
                    why="Why is that enough?", answer="Where is the answer?")


# ── Solutions ────────────────────────────────────────────────────────────────

MARKER = re.compile(r"^\s*(?://|#)@\s+(\S+)\s*$")


def read_solution(slug, language):
    """(source without the block comments, block name or None for each line)."""
    path = HERE / "solutions" / slug / FILES[language]
    lines, blocks, current = [], [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        marker = MARKER.match(line)
        if marker:
            current = None if marker[1] == "-" else marker[1]
            continue
        lines.append(line)
        blocks.append(current if line.strip() else None)
    return "\n".join(lines) + "\n", blocks


# ── Recording ────────────────────────────────────────────────────────────────

def snapshot(frame, watch=()):
    shared = {k: frame.f_globals[k] for k in watch if k in frame.f_globals}
    return SimpleNamespace(**{k: copy.deepcopy(v) for k, v in {**shared, **frame.f_locals}.items()})


def statements(source):
    """{line: first line of its statement}. A statement spread over several lines is one step."""
    first = {}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.stmt) and not hasattr(node, "body"):
            for line in range(node.lineno, node.end_lineno + 1):
                first[line] = node.lineno
    return first


def number_nodes(values, known):
    """Gives every node of a tree (level by level) or of a linked list an id, so that its copies can be recognized."""
    todo = list(values)
    for o in todo:
        if isinstance(o, dict):
            todo += [*o.keys(), *o.values()]
        elif isinstance(o, (list, tuple, set, deque)):
            todo += o
        elif hasattr(o, "next") and hasattr(o, "val"):
            # The nodes of a linked list, in the order of the list.
            while o is not None and not hasattr(o, "id"):
                o.id = len(known)
                known.append(o)
                o = o.next
        elif hasattr(o, "left") and hasattr(o, "right") and hasattr(o, "val"):
            if not hasattr(o, "id"):
                o.id = len(known)
                known.append(o)
                todo += [o.left, o.right]


def record(source, blocks, functions, stdin, openers=(), watch=()):
    """Runs the program and returns (its output, [(block, event, blocks of the functions it called)]) for the traced
    functions. A traced function may call itself: every call has its own steps, in the order in which they end. For the blocks
    in openers there is a second event, "name>", when the block begins."""
    functions = (functions,) if isinstance(functions, str) else functions
    code = compile(source, "<solution>", "exec")
    first = statements(source)
    events, calls, nodes = [], [], []

    def look(frame):
        number_nodes(frame.f_locals.values(), nodes)
        return snapshot(frame, watch)

    def close(call, after, returned=False, result=None):
        group = call["group"]
        if group:
            events.append((group["block"], SimpleNamespace(
                b=group["before"], a=after, returned=returned, result=copy.deepcopy(result), alone=len(group["lines"]) == 1,
                calls=[look(c["frame"]) for c in calls] if len(calls) > 1 else [after]), list(dict.fromkeys(group["helpers"]))))
        call["group"] = None

    def helper(frame, event, arg):
        """Follows the functions that the recorded one calls, so that their lines light up with the step."""
        group = calls[-1]["group"] if calls else None
        if event == "line" and group:
            block = blocks[frame.f_lineno - 1]
            if block and block != group["block"]:
                group["helpers"].append(block)
        return helper

    def trace(frame, event, arg):
        if frame.f_code.co_filename != "<solution>":
            return None
        if frame.f_code.co_name not in functions:
            return helper if calls and calls[-1]["group"] and not frame.f_code.co_name.startswith("<") else None
        if event == "call":
            calls.append(dict(frame=frame, group=None, last=None))
        elif event == "line":
            call = calls[-1]
            group = call["group"]
            line = first.get(frame.f_lineno, frame.f_lineno)
            block = blocks[line - 1]
            # A line seen again means the loop came round: that is a new step. The same line twice in
            # a row is only a comprehension at work.
            again = line in group["lines"] and line != call["last"] if group else True
            call["last"] = line
            if again or block != group["block"]:
                now = look(frame)
                close(call, now)
                if block is None:
                    return trace
                group = call["group"] = dict(block=block, before=now, lines=set(), helpers=[])
                if f"{block}>" in openers:
                    events.append((f"{block}>", SimpleNamespace(b=now, a=now, returned=False, result=None, alone=False,
                                                                calls=[look(c["frame"]) for c in calls]), []))
            group["lines"].add(line)
        elif event == "return":
            close(calls[-1], look(frame), returned=True, result=arg)
            calls.pop()
        return trace

    out, stdin_before, trace_before = io.StringIO(), sys.stdin, sys.gettrace()
    sys.stdin = io.StringIO(stdin)
    try:
        with contextlib.redirect_stdout(out):
            sys.settrace(trace)
            exec(code, {"__name__": "__main__"})
    finally:
        sys.settrace(trace_before)
        sys.stdin = stdin_before
    return out.getvalue(), events


def with_ids(steps):
    """Gives every cell an identity, so that a swap is drawn as two cells changing places."""
    before, ids = None, None
    for step in steps:
        cells = step["state"]["cells"]
        if before is None:
            ids = list(range(len(cells)))
        elif cells != before:
            assert sorted(map(str, cells)) == sorted(map(str, before)), "cells may only change places"
            free = [i for i in range(len(cells)) if cells[i] != before[i]]
            now = list(ids)
            for i in list(free):
                source = next(j for j in free if before[j] == cells[i])
                free.remove(source)
                now[i] = ids[source]
            ids = now
        before = cells
        if ids != list(range(len(cells))):
            step["state"]["ids"] = ids
    return steps


def steps_of(x, source, blocks, stdin, where):
    output, events = record(source, blocks, x["function"], stdin, x["frames"], x["watch"])
    order = {b: i for i, b in enumerate(x["blocks"])}
    steps, merged = [], []

    def add(block, frame):
        caption, state = frame[:2]
        assert len(caption) <= MAX_CAPTION, f"{where}: caption of {len(caption)} characters: {caption}"
        assert len(state["cells"]) <= MAX_CELLS, f"{where}: {len(state['cells'])} cells"
        for name, index in state["pointers"].items():
            assert -1 <= index <= len(state["cells"]), f"{where}: pointer {name} is at {index}"
        for key in ("tones", "pool"):
            assert key not in state or len(state[key]) == len(state["cells"]), f"{where}: {key}"
        steps.append(dict(block=order[block], text=caption, state=state))
        if len(frame) > 2 and frame[2]:
            steps[-1]["ask"] = frame[2]
        also = sorted({order[b] for b in merged if b != block})
        if also:
            steps[-1]["also"] = also
        merged.clear()

    for block, event, helpers in events:
        frame = x["frames"][block](event)
        block = block.rstrip(">")
        merged += helpers
        if frame is MERGE:
            merged.append(block)
        elif frame is not None:
            for one in frame if isinstance(frame, list) else [frame]:
                add(block, one)
    if x["final"]:
        merged.clear()
        frame = x["final"][1](events[-1][1])
        for one in frame if isinstance(frame, list) else [frame]:
            add(x["final"][0], one)
    assert 2 <= len(steps) <= MAX_STEPS, f"{where}: {len(steps)} steps"
    few_questions(steps)
    return output, steps if x["view"] == "board" else with_ids(steps)


def few_questions(steps):
    """Keeps a handful of questions, spread over the case. The first box is a poor place to ask."""
    asking = [i for i, s in enumerate(steps) if "ask" in s]
    if len(asking) > MAX_QUESTIONS:
        gap = (len(asking) - 1) / MAX_QUESTIONS
        keep = {asking[round((k + 1) * gap)] for k in range(MAX_QUESTIONS)}
        for i in asking:
            if i not in keep:
                del steps[i]["ask"]


# ── Boards ───────────────────────────────────────────────────────────────────

def lay_out(steps, where):
    """Checks the boards of one case and moves what never changes into a layout, which it returns."""
    from board import NO, TONES
    layout = None
    chains = [s["state"]["board"]["graph"] for s in steps if "chain" in s["state"]["board"].get("graph", {})]
    # In a linked list the arrows change. The layout knows all of them, and each step hides those it does not have.
    arrows = list(dict.fromkeys(link for g in chains for link in g["links"]))
    for g in chains:
        g["edges"] = [[a, b, ""] for a, b in arrows]
        g["edgeTones"] = {i: g["links"][link] if link in g["links"] else "hide" for i, link in enumerate(arrows)}
    for n, step in enumerate(steps):
        b = step["state"]["board"]
        fixed, drawn = {}, dict(links=b["links"], grids=[])
        for g in b["grids"]:
            rows, width = g["rows"], len(g["rows"][0])
            assert all(len(r) == width for r in rows), f"{where}, step {n}: {g['id']} is not a rectangle"
            assert width <= MAX_COLS and len(rows) <= MAX_ROWS, f"{where}: {g['id']} is {len(rows)} x {width}"
            assert g["cols"] is None or len(g["cols"]) == width, f"{where}: columns of {g['id']}"
            assert g["heads"] is None or len(g["heads"]) == len(rows), f"{where}: row headings of {g['id']}"
            for (r, c), tone in g["tones"].items():
                assert tone in TONES and 0 <= r < len(rows) and 0 <= c < width, f"{where}, step {n}: {g['id']} {r, c} {tone}"
            for r, c in [p for move in g["moves"].items() for p in move]:
                assert 0 <= r < len(rows) and 0 <= c < width, f"{where}, step {n}: {g['id']} moves {r, c}"
            fixed.setdefault("grids", []).append(
                {k: v for k, v in dict(id=g["id"], title=g["title"], cols=g["cols"], heads=g["heads"],
                                       look=None if g["look"] == "cells" else g["look"], size=[len(rows), width], axis=g["axis"], wide=[[r, c, k] for (r, c), k in g["wide"].items() if k > 1] or None,
                                       gaps=[[r, c] for r, row in enumerate(rows) for c, v in enumerate(row) if v is NO] or None,
                                       ).items() if v is not None})
            drawn["grids"].append(dict(rows=[["" if v is NO else v for v in row] for row in rows],
                                       # The colour of a name is no colour with a meaning of its own.
                                       **{"tones": {}, "ink" if g["look"] == "marks" else "tones": {f"{r},{c}": t for (r, c), t in g["tones"].items()}},
                                       **({"moves": {f"{r},{c}": list(p) for (r, c), p in g["moves"].items()}} if g["moves"] else {}),
                                       **({"area": list(g["area"])} if g["area"] else {}),
                                       **{k: g[k] for k in ("at", "path") if g[k] is not None}))
        sizes = {g["id"]: g["size"] for g in fixed.get("grids", [])}
        for name, r, c in [p for a, z, _ in b["links"] for p in (a, z)] + ([b["now"]] if "now" in b else []):
            assert 0 <= r < sizes[name][0] and 0 <= c < sizes[name][1], f"{where}, step {n}: no box {name} {r, c}"
        if "now" in b:
            drawn["now"] = b["now"]
        if "graph" in b:
            g = b["graph"]
            fixed["graph"] = dict(nodes=g["nodes"], edges=g["edges"], height=g["height"],
                                  **({"directed": g["directed"]} if g["directed"] else {}), **({"chain": g["chain"]} if "chain" in g else {}))
            drawn["graph"] = {k: {str(i): v for i, v in g[k].items() if v} for k in ("tones", "edgeTones", "subs")}
            drawn["graph"].update({k: {str(i): v for i, v in g[k].items()} for k in ("at", "labels") if g[k]})
        step["state"]["board"] = drawn
        assert layout in (None, fixed), f"{where}, step {n}: the layout changes:\n{layout}\n{fixed}"
        layout = fixed
    return layout


def opening(why, where):
    """The case built by board.why_tree or board.intro: steps that belong to no line of code."""
    steps = []
    for frame in why["steps"]:
        assert len(frame[0]) <= MAX_CAPTION, f"{where}: caption of {len(frame[0])} characters: {frame[0]}"
        steps.append(dict(block=-1, text=frame[0], state=frame[1]))
        if len(frame) > 2 and frame[2]:
            steps[-1]["ask"] = frame[2]
    return steps
