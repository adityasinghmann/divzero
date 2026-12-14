"""Rebuilds a k6 --summary-export JSON from k6's end-of-test text summary.

Used for the GitHub Actions run of 2026-12-14: k6's container user could not write into the
runner's checkout, so --summary-export failed with "permission denied" while the text summary
(same numbers, printed to stdout) was captured. Only the fields aggregate.py reads are rebuilt:
http_req_duration (min/avg/med/p90/p95/p99/max, ms), http_reqs (count, rate), http_req_failed
(passes = failed requests, fails = successful ones). Each output carries "rebuilt_from".

  python benchmarks/scripts/k6_text_to_summary.py <results dir>    # every *-runN.txt without a .json
"""
import json
import os
import re
import sys

UNIT_MS = {"ns": 1e-6, "µs": 1e-3, "us": 1e-3, "ms": 1.0, "s": 1000.0, "m": 60000.0}


def to_ms(v):
    m = re.fullmatch(r"([0-9.]+)(ns|µs|us|ms|s|m)", v)
    if not m:
        raise ValueError(f"unparsed duration {v!r}")
    return float(m.group(1)) * UNIT_MS[m.group(2)]


def parse(text):
    dur = re.search(r"^\s*http_req_duration\.+: (.+)$", text, re.M)
    reqs = re.search(r"^\s*http_reqs\.+: (\d+)\s+([0-9.]+)/s", text, re.M)
    failed = re.search(r"^\s*http_req_failed\.+: [0-9.]+%\s+(\d+) out of (\d+)", text, re.M)
    if not (dur and reqs and failed):
        return None
    d = {k: to_ms(v) for k, v in re.findall(r"(min|avg|med|p\(\d+\)|max)=(\S+)", dur.group(1))}
    n_failed, n_total = int(failed.group(1)), int(failed.group(2))
    return {"metrics": {
        "http_req_duration": d,
        "http_reqs": {"count": int(reqs.group(1)), "rate": float(reqs.group(2))},
        "http_req_failed": {"passes": n_failed, "fails": n_total - n_failed, "value": n_failed / n_total if n_total else 0},
    }}


def main(root):
    made = 0
    for dirpath, _, files in os.walk(root):
        for f in files:
            if not re.search(r"-run\d+\.txt$", f):
                continue
            txt = os.path.join(dirpath, f)
            out = txt[:-4] + ".json"
            if os.path.exists(out):
                continue
            s = parse(open(txt, encoding="utf-8", errors="replace").read())
            if s is None:
                continue
            s["rebuilt_from"] = f
            json.dump(s, open(out, "w"), indent=1)
            made += 1
            print(os.path.relpath(out, root))
    print(f"{made} summaries rebuilt", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1])
