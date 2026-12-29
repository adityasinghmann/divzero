"""Builds the animated explanations the client shows, and checks them on the way.

    python3 problem-bank/build_explanations.py            check everything and write the JSON files
    python3 problem-bank/build_explanations.py --check    fail if the committed JSON is out of date
    ... --only container-with-most-water                  one problem (nothing stale is removed)
    ... --fast                                            without the judge's tests, while writing

Needs g++, a JDK and Python 3 (CI uses 3.13): every C++, Java and Python solution that is shown has to
pass the same tests the judge uses. See explanations/engine.py for how an explanation is declared.
"""
import gzip
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "explanations"))

from build import copy, text_of, tests_of  # noqa: E402  (also fills core.PROBLEMS)
from core import PROBLEMS, render, segments  # noqa: E402
import engine  # noqa: E402

from board import formula  # noqa: E402

import two_pointers  # noqa: E402,F401  (topic files fill engine.EXPLANATIONS)
import dp_lines  # noqa: E402,F401
import dp_knapsack  # noqa: E402,F401
import dp_lis  # noqa: E402,F401
import dp_grids  # noqa: E402,F401
import dp_strings  # noqa: E402,F401
import dp_intervals  # noqa: E402,F401
import dp_states  # noqa: E402,F401
import graph_grids  # noqa: E402,F401
import graph_order  # noqa: E402,F401
import graph_union  # noqa: E402,F401
import graph_paths  # noqa: E402,F401
import graph_deep  # noqa: E402,F401
import tree_up  # noqa: E402,F401
import tree_maps  # noqa: E402,F401
import tree_levels  # noqa: E402,F401
import tree_orders  # noqa: E402,F401
import tree_search  # noqa: E402,F401
import array_maps  # noqa: E402,F401
import array_sums  # noqa: E402,F401
import array_moves  # noqa: E402,F401
import search_halves  # noqa: E402,F401
import search_answers  # noqa: E402,F401
import list_turns  # noqa: E402,F401
import list_races  # noqa: E402,F401
import list_joins  # noqa: E402,F401
import stack_reading  # noqa: E402,F401
import stack_waiting  # noqa: E402,F401
import back_choices  # noqa: E402,F401
import back_boards  # noqa: E402,F401
import window_sizes  # noqa: E402,F401
import window_more  # noqa: E402,F401
import heap_best  # noqa: E402,F401
import heap_choice  # noqa: E402,F401
import greedy  # noqa: E402,F401
import intervals  # noqa: E402,F401
import bits  # noqa: E402,F401
import tries  # noqa: E402,F401
import range_trees  # noqa: E402,F401
import range_tables  # noqa: E402,F401
import maths  # noqa: E402,F401
import texts  # noqa: E402,F401
import sorting  # noqa: E402,F401
import caches  # noqa: E402,F401

OUT = ROOT.parent / "client/src/explanations"
SCHEMA = 2
TIME_LIMIT_FACTOR = {"cpp": 1, "java": 2, "python": 4}


# ── The solutions pass the judge's tests ─────────────────────────────────────

def command_for(language, source, folder):
    path = folder / engine.FILES[language]
    path.write_text(source, encoding="utf-8")
    if language == "cpp":
        subprocess.run(["g++", "-O2", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-Wno-sign-compare",
                        str(path), "-o", str(folder / "main")], check=True)
        return [str(folder / "main")]
    if language == "java":
        subprocess.run(["javac", "-encoding", "UTF-8", "-d", str(folder), str(path)], check=True)
        return ["java", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", "-Xshare:auto", "-cp", str(folder), "Main"]
    return [sys.executable, str(path)]


def judge(p, solutions):
    """Runs every language on every test of the problem, comparing as the judge does (trimmed)."""
    tests = [(text_of(segs), expected) for segs, expected, _ in tests_of(p)]
    for language, (source, _) in solutions.items():
        with tempfile.TemporaryDirectory() as tmp:
            command = command_for(language, source, Path(tmp))
            limit = p["ms"] / 1000 * TIME_LIMIT_FACTOR[language]
            for i, (stdin, expected) in enumerate(tests, 1):
                run = subprocess.run(command, input=stdin, capture_output=True, text=True, timeout=limit)
                if run.returncode or run.stdout.strip() != expected.strip():
                    raise SystemExit(f"{p['title']}, {language}, test {i}: expected {expected[:80]!r}, got "
                                     f"{run.stdout[:80]!r} (exit {run.returncode})\n{run.stderr[-600:]}")
    return len(tests)


# ── One file per problem ─────────────────────────────────────────────────────

def input_line(spec, args):
    names = [f.split(":")[0] for f in spec.split()]
    return ", ".join(f"{n} = " + (f'"{a}"' if isinstance(a, str) else json.dumps(a)) for n, a in zip(names, args))


def explanation(p, x, solutions):
    names = list(x["blocks"])
    for language, (source, blocks) in solutions.items():
        assert set(blocks) - {None} == set(names), \
            f"{p['title']}, {language}: blocks {set(blocks) - {None} ^ set(names)} are not on both sides"
        long = [line for line in source.splitlines() if len(line) > engine.MAX_LINE]
        assert not long, f"{p['title']}, {language}: line too long: {long[0]}"

    source, blocks = solutions["python"]
    cases, shown = [], set()
    if x["why"]:
        steps = engine.opening(x["why"], f"{p['title']}, why")
        cases.append(dict(label=x["why"]["label"], note=x["why"]["note"], input="", output="", steps=steps,
                          layout=engine.lay_out(steps, f"{p['title']}, why")))
    for c in x["cases"]:
        where = f"{p['title']}, case {c['label']}"
        stdin = text_of(segments(p["spec"], c["args"]))
        output, steps = engine.steps_of(x, source, blocks, stdin, where)
        expected = render(p["sol"](*copy(c["args"])))
        assert output.strip() == expected.strip(), f"{where}: {output!r} is not {expected!r}"
        for step in steps:
            shown |= {step["block"], *step.get("also", [])}
        cases.append(dict(label=c["label"], note=c["note"], input=input_line(p["spec"], c["args"]),
                          output=expected, steps=steps,
                          **({"layout": engine.lay_out(steps, where)} if x["view"] == "board" else {})))
    assert cases[0]["steps"], p["title"]

    if x["legend"]:
        boards = [s["state"]["board"] for c in cases for s in c["steps"]]
        used = {t for b in boards for part in [g["tones"] for g in b["grids"]] + [b.get("graph", {}).get(k, {}) for k in ("tones", "edgeTones")]
                for t in part.values()} - {"hide"}
        assert used <= set(x["legend"]), f"{p['title']}: no meaning for the colours {used - set(x['legend'])}"

    out = []
    for i, (name, b) in enumerate(x["blocks"].items()):
        fixed = name == "io" or b["unreached"]
        assert fixed != (i in shown), f"{p['title']}: block {name} is {'' if fixed else 'never '}shown by the cases"
        out.append({"title": b["title"], "does": b["does"], **({"why": b["why"]} if b["why"] else {}),
                    **({"without": b["without"]} if b["without"] else {}), **({"fixed": True} if fixed else {})})
    questions = next((r for r in (engine.RECIPE, engine.GRAPH_RECIPE, engine.TREE_RECIPE, engine.PATTERN_RECIPE) if list(r) == list(x["recipe"] or [])), None)
    assert questions or not x["recipe"], f"{p['title']}: recipe"
    extra = dict(plain=x["plain"], slow=x["slow"], smaller=x["smaller"],
                 rule=x["rule"] and formula(x["rule"]),
                 recipe=x["recipe"] and [[questions[k], v] for k, v in x["recipe"].items()], legend=x["legend"])
    return dict(
        schema=SCHEMA, id=p["id"], title=p["title"], view=x["view"], idea=x["idea"], time=x["time"], space=x["space"],
        **{k: v for k, v in extra.items() if v}, blocks=out,
        code={language: dict(source=source.rstrip("\n"), blocks=[-1 if b is None else names.index(b) for b in lines],
                             **({"note": x["notes"][language]} if language in x["notes"] else {}))
              for language, (source, lines) in solutions.items()},
        cases=cases)


def main():
    check = "--check" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    for tool in ("g++", "javac", "java"):
        if not shutil.which(tool):
            raise SystemExit(f"{tool} is not installed; it is needed to test the solutions")
    problems = {p["title"]: p for p in PROBLEMS}
    raw = packed = steps = tests = 0
    files = {}
    for x in engine.EXPLANATIONS:
        p = problems[x["title"]]
        if only and p["slug"] != only:
            continue
        started = time.time()
        solutions = {language: engine.read_solution(p["slug"], language) for language in engine.FILES}
        done = explanation(p, x, solutions)
        count = 0 if "--fast" in sys.argv else judge(p, solutions)
        body = json.dumps(done, ensure_ascii=False, separators=(",", ":")) + "\n"
        assert p["id"] + ".json" not in files, f"{p['title']} is explained twice"
        files[p["id"] + ".json"] = body
        size = (len(body.encode()), len(gzip.compress(body.encode(), 9)))
        n = sum(len(c["steps"]) for c in done["cases"])
        raw, packed, steps, tests = raw + size[0], packed + size[1], steps + n, tests + count
        print(f"{p['title']:<28} {len(done['blocks'])} blocks, {n:>3} steps, {count} tests x 3 languages, "
              f"{size[0] / 1024:5.1f} KB ({size[1] / 1024:.1f} KB gzip), {time.time() - started:.1f} s")
    if not files:
        raise SystemExit(f"No explanation matches {only}")
    print(f"{len(files)} of {len(PROBLEMS)} problems, {steps} steps, {tests * 3} test runs, "
          f"{raw / 1024:.0f} KB ({packed / 1024:.0f} KB gzip)")

    OUT.mkdir(parents=True, exist_ok=True)
    extra = [] if only else sorted(f.name for f in OUT.glob("*.json") if f.name not in files)
    if check:
        stale = [n for n, body in files.items()
                 if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != body] + extra
        if stale:
            raise SystemExit(f"Out of date: {', '.join(stale)}. Run problem-bank/build_explanations.py")
        return
    for n, body in files.items():
        (OUT / n).write_text(body, encoding="utf-8", newline="\n")
    for n in extra:
        (OUT / n).unlink()


if __name__ == "__main__":
    main()
