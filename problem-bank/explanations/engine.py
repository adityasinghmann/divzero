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
import contextlib
import copy
import io
import re
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
FILES = {"cpp": "main.cpp", "java": "Main.java", "python": "main.py"}

# Limits that keep a picture readable on a phone and a file small.
MAX_CELLS = 18
MAX_STEPS = 60
MAX_CAPTION = 190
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


def explain(title, view, function, idea, time, space, blocks, frames, cases, notes=None, final=None):
    """
    view: "cells" or "bars". function: the function in main.py whose run is recorded.
    frames: {block: f(e)}, where e has the variables before (e.b) and after (e.a) the block, whether
    it returned from the function (e.returned) and with what (e.result). f returns (caption, picture),
    a list of those, None to show nothing, or MERGE.
    final: (block, f(e)) adds a last step after the function has finished.
    """
    EXPLANATIONS.append(dict(title=title, view=view, function=function, idea=idea, time=time, space=space,
                             blocks=blocks, frames=frames, cases=cases, notes=notes or {}, final=final))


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

def snapshot(frame):
    return SimpleNamespace(**{k: copy.deepcopy(v) for k, v in frame.f_locals.items()})


def record(source, blocks, function, stdin):
    """Runs the program and returns (its output, [(block, event)]) for the traced function."""
    code = compile(source, "<solution>", "exec")
    events, group = [], None

    def close(after, returned=False, result=None):
        nonlocal group
        if group:
            events.append((group["block"], SimpleNamespace(
                b=group["before"], a=after, returned=returned, result=copy.deepcopy(result))))
        group = None

    def trace(frame, event, arg):
        nonlocal group
        if frame.f_code.co_filename != "<solution>" or frame.f_code.co_name != function:
            return None
        if event == "line":
            line, block = frame.f_lineno, blocks[frame.f_lineno - 1]
            # A line seen again means the loop came round: that is a new step.
            if group is None or block != group["block"] or line in group["lines"]:
                now = snapshot(frame)
                close(now)
                group = dict(block=block, before=now, lines=set())
            group["lines"].add(line)
        elif event == "return":
            close(snapshot(frame), returned=True, result=arg)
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
    output, events = record(source, blocks, x["function"], stdin)
    order = {b: i for i, b in enumerate(x["blocks"])}
    steps, merged = [], []

    def add(block, frame):
        caption, state = frame
        assert len(caption) <= MAX_CAPTION, f"{where}: caption of {len(caption)} characters: {caption}"
        assert len(state["cells"]) <= MAX_CELLS, f"{where}: {len(state['cells'])} cells"
        for name, index in state["pointers"].items():
            assert -1 <= index <= len(state["cells"]), f"{where}: pointer {name} is at {index}"
        for key in ("tones", "pool"):
            assert key not in state or len(state[key]) == len(state["cells"]), f"{where}: {key}"
        steps.append(dict(block=order[block], text=caption, state=state))
        also = sorted({order[b] for b in merged if b != block})
        if also:
            steps[-1]["also"] = also
        merged.clear()

    for block, event in events:
        frame = x["frames"][block](event)
        if frame is MERGE:
            merged.append(block)
        elif frame is not None:
            for one in frame if isinstance(frame, list) else [frame]:
                add(block, one)
    if x["final"]:
        merged.clear()
        add(x["final"][0], x["final"][1](events[-1][1]))
    assert 2 <= len(steps) <= MAX_STEPS, f"{where}: {len(steps)} steps"
    return output, with_ids(steps)
