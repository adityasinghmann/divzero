"""Side-by-side medians of two result folders measured on the same runner (prints Markdown).

  python scripts/compare.py <baseline-results> <current-results>

Only scenarios present in both are shown. A ratio above 1 always means the current code is better.
"""
import glob
import json
import os
import re
import statistics
import sys

base, cur = sys.argv[1:3]


def load(path):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return None


def median(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def k6(root, prefix, metric, stat):
    runs = [load(p) for p in sorted(glob.glob(f"{root}/{prefix}-run[0-9].json"))]
    return median([r["metrics"][metric][stat] for r in runs if r])


def sql_per_request(root, prefix):
    values = []
    for path in sorted(glob.glob(f"{root}/{prefix}-run[0-9].json")):
        run, db = load(path), load(path.replace(".json", "-db.json"))
        if run and db:
            values.append(db["all_statements"] / run["metrics"]["http_reqs"]["count"])
    return median(values)


def e2e(root, kind, phase, q):
    rows = [r for p in sorted(glob.glob(f"{root}/e2e/run[0-9]-breakdown.json"))
            for r in (load(p) or {"rows": []})["rows"] if r["kind"] == kind and r.get(phase) is not None]
    values = sorted(r[phase] for r in rows)
    if not values:
        return None
    return values[max(0, min(len(values) - 1, -(-len(values) * q // 100) - 1))]


def judged_twice(root, conf):
    total = 0
    for path in glob.glob(f"{root}/throughput/{conf}-run[0-9]-judge-logs.txt"):
        seen = {}
        for sid in re.findall(r"Starting judge submissionId=([A-Za-z0-9]+)", open(path, errors="replace").read()):
            seen[sid] = seen.get(sid, 0) + 1
        total += sum(1 for n in seen.values() if n > 1)
    return total


def throughput(root, conf):
    runs = [r["summary"] for r in map(load, sorted(glob.glob(f"{root}/throughput/{conf}-run[0-9].json"))) if r]
    if not runs:
        return None
    return {
        "correct": median([r["verdict_counts"].get("ACCEPTED", 0) / r["last_verdict_s"] * 60 for r in runs]),
        "wrong": sum(r["n"] - r["verdict_counts"].get("ACCEPTED", 0) for r in runs),
        "twice": judged_twice(root, conf),
        "n": sum(r["n"] for r in runs),
    }


def relay(root):
    try:
        row = [c.strip() for c in open(f"{root}/submit/outbox-relay.txt").read().splitlines()[2].split("|")]
    except (OSError, IndexError):
        return None
    return {"rate": float(row[0]) / float(row[3]), "p50": float(row[4]), "max": float(row[6])}


def outage(root):
    folder = f"{root}/reliability/kafka-outage"
    result = load(f"{folder}/client.json")
    if not result:
        return None
    from datetime import datetime, timezone
    times = dict(line.strip().split("=", 1) for line in open(f"{folder}/timeline.txt") if "=" in line)
    restarted = datetime.strptime(times["kafka_started"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc).timestamp()
    verdicts = [r["t_verdict"] for r in result["rows"] if r["t_verdict"]]
    return {"recovery": max(verdicts) - restarted if verdicts else None, "summary": result["summary"]}


def row(name, a, b, unit="", lower_is_better=True, digits=0):
    if a is None or b is None:
        return
    gain = "" if not a or not b else f"{(a / b if lower_is_better else b / a):.1f}x"
    print(f"| {name} | {a:,.{digits}f}{unit} | {b:,.{digits}f}{unit} | {gain} |")


print("| Metric (median) | Baseline | Current | Gain |")
print("|---|---:|---:|---:|")
for kind, label in (("ac", "Accepted"), ("tle", "Time Limit Exceeded")):
    for q in (50, 95):
        row(f"Submit to live verdict, {label}, p{q}", e2e(base, kind, "total", q), e2e(cur, kind, "total", q), " ms")
for phase in ("judge_setup", "compile", "container_ovh", "run", "verdict_delivery"):
    row(f"- Accepted p50, phase `{phase}`", e2e(base, "ac", phase, 50), e2e(cur, "ac", phase, 50), " ms")
for conf in ("c1-p3", "c2-p3", "c4-p3"):
    a, b = throughput(base, conf), throughput(cur, conf)
    if a and b:
        row(f"Correct verdicts/min, {conf}", a["correct"], b["correct"], "", False, 1)
        row(f"- wrong verdicts of {a['n']} / {b['n']}, {conf}", a["wrong"], b["wrong"])
        row(f"- judged twice of {a['n']} / {b['n']}, {conf}", a["twice"], b["twice"])
for vus in (20, 50):
    prefix = f"submit/vus{vus}"
    row(f"POST /submit-code, {vus} VUs, req/s", k6(base, prefix, "http_reqs", "rate"), k6(cur, prefix, "http_reqs", "rate"), "", False)
    row(f"- p95, {vus} VUs", k6(base, prefix, "http_req_duration", "p(95)"), k6(cur, prefix, "http_req_duration", "p(95)"), " ms", True, 1)
    row(f"- SQL statements per request, {vus} VUs", sql_per_request(base, prefix), sql_per_request(cur, prefix), "", True, 2)
a, b = relay(base), relay(cur)
if a and b:
    row("Outbox relay, events/s", a["rate"], b["rate"], "", False)
    row("- relay lag p50", a["p50"], b["p50"], " ms")
    row("- relay lag max", a["max"], b["max"], " ms")
for folder, endpoints in (("cache-recheck", ("problem", "problems")), ("cache", ("leaderboard",))):
    for endpoint in endpoints:
        prefix = f"{folder}/redis-{endpoint}"
        row(f"GET {endpoint} (cached), req/s", k6(base, prefix, "http_reqs", "rate"), k6(cur, prefix, "http_reqs", "rate"), "", False)
        row(f"- p95, {endpoint}", k6(base, prefix, "http_req_duration", "p(95)"), k6(cur, prefix, "http_req_duration", "p(95)"), " ms", True, 1)
a, b = outage(base), outage(cur)
if a and b:
    row("Kafka outage: last of 100 verdicts after the broker returned", a["recovery"], b["recovery"], " s", True, 1)
    print(f"\nKafka outage, baseline: {a['summary']}\n\nKafka outage, current: {b['summary']}")
