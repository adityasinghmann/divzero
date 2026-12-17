"""Joins the client timings (e2e.py) with the API/judge logs and docker events of the same run.

  python scripts/e2e_breakdown.py <out.json> <logs.txt> <events.jsonl> <e2e-result.json>...

Phases (ms), all on the Docker VM clock and additive (they sum to `total`):
  accept        client sends POST /submit-code -> client has the 202
  queue_wait    202 -> judge logs "Consumed SubmissionCreated" (outbox relay + Kafka + consumer poll)
  judge_setup   consumed -> compile container `create` event (markRunning tx, workspace, test fetch,
                docker CLI spawn)
  container_ovh every non-program moment between the compile container's `create` and the last run
                container's `destroy`: daemon create->start, die->destroy, docker CLI process spawn
                and the extra `docker rm -f` per container, writing the next input file
  compile       compile container start -> die (g++ inside the sandbox)
  run           sum over test containers of start -> die (the submitted program, plus the tiny
                shell wrapper that reads memory.peak)
  verdict_delivery last container `destroy` -> client receives the terminal SSE event (persist verdict,
                publish SubmissionCompleted, API consumes it, pushes over SSE). Split further into
                persist (destroy -> "Submission completed" log) and publish (that log -> client).

The judge used to start one container per test (divzero_run_<id>_<testIndex>). It now starts one
per submission (divzero_run_<id>_<attempt>), next to the compiler's, and removes it after the verdict. For
that layout `run` is the sum of the durations the judge logged per test, and the containers' part
ends at the last test's log line, because teardown is no longer on the path to the verdict.
"""
import json
import re
import sys
from datetime import datetime

import benchlib as b

out_path, logs_path, events_path = sys.argv[1:4]
inputs = sys.argv[4:]

TS = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z)")
PATTERNS = {
    "queued": re.compile(r"Submission queued submissionId=(\S+)"),
    "published_created": re.compile(r"Published Kafka event topic=divzero\.submission\.created key=(\S+)"),
    "consumed": re.compile(r"Consumed SubmissionCreated event submissionId=(\S+)"),
    "start_judge": re.compile(r"Starting judge submissionId=(\S+)"),
    "compiled": re.compile(r"Compilation finished submissionId=(\S+) .*durationMs=(\d+)"),
    "executed": re.compile(r"Execution finished submissionId=(\S+) .*durationMs=(\d+)"),
    "completed": re.compile(r"Submission completed submissionId=(\S+)"),
    "published_completed": re.compile(r"Published Kafka event topic=divzero\.submission\.completed key=(\S+)"),
    "api_consumed_completed": re.compile(r"Consumed SubmissionCompleted event submissionId=(\S+)"),
}


def epoch(iso):
    return datetime.strptime(iso, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=__import__("datetime").timezone.utc).timestamp()


log_marks = {}  # (kind, submission, service) -> [timestamps]
app_durations = {}  # submission -> {"compile": ms, "tests": [ms...]} as logged by the judge itself
for line in open(logs_path, encoding="utf-8", errors="replace"):
    service = line.split("|", 1)[0].strip() if "|" in line else "?"
    m_ts = TS.search(line)
    if not m_ts:
        continue
    for kind, pattern in PATTERNS.items():
        m = pattern.search(line)
        if m:
            log_marks.setdefault((kind, m.group(1), service), []).append(epoch(m_ts.group(1)))
            d = app_durations.setdefault(m.group(1), {"compile": None, "tests": []})
            if kind == "compiled":
                d["compile"] = int(m.group(2))
            elif kind == "executed":
                d["tests"].append(int(m.group(2)))

containers = {}  # name -> {action: t}
for line in open(events_path, encoding="utf-8", errors="replace"):
    try:
        e = json.loads(line)
    except ValueError:
        continue
    name = e.get("Actor", {}).get("Attributes", {}).get("name", "")
    if name.startswith("divzero_"):
        containers.setdefault(name, {})[e["Action"]] = e["timeNano"] / 1e9


def mark(kind, sid, service_prefix=None, which=0):
    hits = [ts for (k, s, svc), v in log_marks.items() if k == kind and s == sid
            and (service_prefix is None or svc.startswith(service_prefix)) for ts in v]
    hits.sort()
    return hits[which] if hits else None


rows, kinds = [], {}
for path in inputs:
    data = json.load(open(path))
    for r in data["rows"]:
        if not r.get("t_verdict"):
            continue
        sid = r["submission_id"]
        legacy = f"divzero_compile_{sid}" in containers  # one container per test
        compile_c = containers[f"divzero_compile_{sid}"] if legacy else next(
            (v for k, v in containers.items() if k.startswith(f"divzero_compile_{sid}_")), {})
        runs = sorted((v for k, v in containers.items() if k.startswith(f"divzero_run_{sid}_")),
                      key=lambda c: c.get("create", 0))
        if not compile_c or "create" not in compile_c:
            continue
        all_c = [compile_c] + runs
        consumed = mark("consumed", sid, "judge")
        completed = mark("completed", sid, "judge")
        test_ms = app_durations.get(sid, {}).get("tests", [])
        compile_ms = (compile_c["die"] - compile_c["start"]) * 1000
        if legacy:
            first_create = compile_c["create"]
            last_destroy = max(c.get("destroy", c.get("die", 0)) for c in all_c)
            run_ms = sum((c["die"] - c["start"]) * 1000 for c in runs)
        else:
            first_create = min(c["create"] for c in all_c if "create" in c)
            last_destroy = mark("executed", sid, "judge", -1)
            run_ms = sum(test_ms)
        span_ms = (last_destroy - first_create) * 1000
        row = {
            "kind": data["kind"], "submission_id": sid, "verdict": r["verdict"], "tests_run": len(test_ms),
            "containers": len(all_c),
            "total": (r["t_verdict"] - r["t_send"]) * 1000,
            "accept": (r["t_accepted"] - r["t_send"]) * 1000,
            "queue_wait": (consumed - r["t_accepted"]) * 1000,
            "queue_outbox_publish": ((mark("published_created", sid) or consumed) - r["t_accepted"]) * 1000,
            "judge_setup": (first_create - consumed) * 1000,
            "container_ovh": span_ms - compile_ms - run_ms,
            "compile": compile_ms,
            "run": run_ms,
            "verdict_delivery": (r["t_verdict"] - last_destroy) * 1000,
            "verdict_persist": (completed - last_destroy) * 1000 if completed else None,
            "verdict_publish": (r["t_verdict"] - completed) * 1000 if completed else None,
            # docker-event detail for the container overhead
            "ovh_daemon_create_to_start": sum((c["start"] - c["create"]) * 1000 for c in all_c if "start" in c),
            "ovh_die_to_destroy": sum((c.get("destroy", c["die"]) - c["die"]) * 1000 for c in all_c if "die" in c),
            "per_test_container_wall_ms": span_ms / len(all_c) if legacy else run_ms / max(1, len(test_ms)),
            # The judge's own wall-clock measurements (include docker CLI + container lifecycle).
            "app_compile_durationMs": app_durations.get(sid, {}).get("compile"),
            "app_run_durationMs_sum": sum(app_durations.get(sid, {}).get("tests", [])) or None,
        }
        row["sum_of_phases"] = sum(row[k] for k in ("accept", "queue_wait", "judge_setup", "container_ovh",
                                                     "compile", "run", "verdict_delivery"))
        rows.append(row)

phases = ["total", "accept", "queue_wait", "queue_outbox_publish", "judge_setup", "container_ovh",
          "ovh_daemon_create_to_start", "ovh_die_to_destroy", "compile", "run", "verdict_delivery",
          "verdict_persist", "verdict_publish", "per_test_container_wall_ms",
          "app_compile_durationMs", "app_run_durationMs_sum", "sum_of_phases"]
summary = {}
for kind in sorted({r["kind"] for r in rows}):
    sel = [r for r in rows if r["kind"] == kind]
    summary[kind] = {p: b.summary([r[p] for r in sel if r[p] is not None]) for p in phases}
    summary[kind]["n"] = len(sel)
    summary[kind]["verdicts"] = sorted({r["verdict"] for r in sel})
json.dump({"rows": rows, "summary": summary}, open(out_path, "w"), indent=1)

for kind, s in summary.items():
    print(f"\n{kind} (n={s['n']}, verdicts={s['verdicts']})")
    print(f"{'phase':28} {'p50':>9} {'p95':>9} {'max':>9}")
    for p in phases:
        if s[p].get("n"):
            print(f"{p:28} {s[p]['p50']:9.0f} {s[p]['p95']:9.0f} {s[p]['max']:9.0f}")
