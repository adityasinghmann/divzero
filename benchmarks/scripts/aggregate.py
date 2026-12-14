"""Builds the tables used in RESULTS.md from the raw files in results/ (prints Markdown).

  python scripts/aggregate.py [section ...]     sections: cache submit e2e throughput

Every cell is the median of the 3 runs of that scenario; the per-run values follow in brackets
where they matter. Latencies in ms.
"""
import glob
import json
import os
import statistics
import sys

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")


def k6(path):
    m = json.load(open(path))["metrics"]
    d = m["http_req_duration"]
    failed = m["http_req_failed"]
    total = failed["passes"] + failed["fails"]
    return {"reqs": m["http_reqs"]["count"], "rps": m["http_reqs"]["rate"], "p50": d["med"], "p90": d["p(90)"],
            "p95": d["p(95)"], "p99": d["p(99)"], "avg": d["avg"], "max": d["max"],
            "err": failed["passes"] / total if total else 0.0}


def med(rows, key):
    vals = [r[key] for r in rows if r.get(key) is not None]
    return statistics.median(vals) if vals else None


def runs_of(prefix):
    out = []
    for path in sorted(glob.glob(f"{prefix}-run[0-9].json")):
        row = k6(path)
        db = path.replace(".json", "-db.json")
        if os.path.exists(db):
            row.update(json.load(open(db)))
        out.append(row)
    return out


def cache(directory="cache", endpoints=("problems", "problem", "leaderboard")):
    print("| endpoint | mode | req/s | p50 | p95 | p99 | error rate | SQL data stmts/req | all SQL stmts/req | Redis hits/req |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    table = {}
    for endpoint in endpoints:
        for mode in ("none", "redis"):
            rows = runs_of(f"{R}/{directory}/{mode}-{endpoint}")
            if not rows:
                continue
            for r in rows:
                r["data_per_req"] = r["data_statements"] / r["reqs"]
                r["all_per_req"] = r["all_statements"] / r["reqs"]
                r["hits_per_req"] = r["redis_hits"] / r["reqs"]
            t = {k: med(rows, k) for k in ("rps", "p50", "p95", "p99", "err", "data_per_req", "all_per_req", "hits_per_req")}
            t["runs"] = rows
            table[(endpoint, mode)] = t
            print(f"| {endpoint} | {mode} | {t['rps']:.0f} | {t['p50']:.1f} | {t['p95']:.1f} | {t['p99']:.1f} | "
                  f"{t['err']:.2%} | {t['data_per_req']:.2f} | {t['all_per_req']:.2f} | {t['hits_per_req']:.2f} |")
    print("\nPer-run p95 (ms) / req/s:")
    for (endpoint, mode), t in table.items():
        print(f"- {endpoint}/{mode}: " + ", ".join(f"{r['p95']:.1f} / {r['rps']:.0f}" for r in t["runs"]))
    print("\nGain (none -> redis), medians:")
    for endpoint in ("problems", "problem", "leaderboard"):
        a, z = table.get((endpoint, "none")), table.get((endpoint, "redis"))
        if a and z:
            print(f"- {endpoint}: p95 {a['p95']:.1f} -> {z['p95']:.1f} ms ({a['p95'] / z['p95']:.1f}x), "
                  f"p99 {a['p99']:.1f} -> {z['p99']:.1f} ms ({a['p99'] / z['p99']:.1f}x), "
                  f"req/s {a['rps']:.0f} -> {z['rps']:.0f} ({z['rps'] / a['rps']:.1f}x), "
                  f"data stmts/req {a['data_per_req']:.2f} -> {z['data_per_req']:.2f}")


def recheck():
    cache("cache-recheck", ("problems", "problem"))


def submit():
    print("| VUs | req/s | p50 | p95 | p99 | max | error rate | SQL data stmts/req | all SQL stmts/req | outbox backlog at end |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for vus in (20, 50):
        rows = runs_of(f"{R}/submit/vus{vus}")
        if not rows:
            continue
        for r in rows:
            r["data_per_req"] = r["data_statements"] / r["reqs"]
            r["all_per_req"] = r["all_statements"] / r["reqs"]
        print(f"| {vus} | {med(rows, 'rps'):.0f} | {med(rows, 'p50'):.1f} | {med(rows, 'p95'):.1f} | {med(rows, 'p99'):.1f} | "
              f"{med(rows, 'max'):.0f} | {med(rows, 'err'):.2%} | {med(rows, 'data_per_req'):.2f} | {med(rows, 'all_per_req'):.2f} | "
              f"{', '.join(str(r.get('outbox_pending_at_end')) for r in rows)} |")
        print(f"|  | runs p95: {', '.join(f'{r['p95']:.1f}' for r in rows)} | | | | | | | | |")


def e2e():
    phases = ["total", "accept", "queue_wait", "judge_setup", "container_ovh", "compile", "run", "verdict_delivery",
              "verdict_persist", "verdict_publish", "ovh_daemon_create_to_start", "per_test_container_wall_ms"]
    for kind in ("ac", "tle"):
        rows = []
        for path in sorted(glob.glob(f"{R}/e2e/run[0-9]-breakdown.json")):
            rows += [r for r in json.load(open(path))["rows"] if r["kind"] == kind]
        if not rows:
            continue
        print(f"\n**{kind.upper()}** (n={len(rows)}, verdicts: {sorted({r['verdict'] for r in rows})})\n")
        print("| phase | p50 | p95 | p99 | max | share of p50 total |")
        print("|---|---:|---:|---:|---:|---:|")
        total50 = pct([r["total"] for r in rows], 50)
        for p in phases:
            v = [r[p] for r in rows if r.get(p) is not None]
            print(f"| {p} | {pct(v, 50):.0f} | {pct(v, 95):.0f} | {pct(v, 99):.0f} | {max(v):.0f} | "
                  f"{pct(v, 50) / total50:.0%} |")
        per_run = []
        for path in sorted(glob.glob(f"{R}/e2e/run[0-9]-breakdown.json")):
            sel = [r["total"] for r in json.load(open(path))["rows"] if r["kind"] == kind]
            if sel:
                per_run.append(pct(sel, 50))
        print(f"\nmedian of per-run p50 totals: {statistics.median(per_run):.0f} ms (runs: {', '.join(f'{x:.0f}' for x in per_run)})")


def pct(values, p):
    import math
    s = sorted(values)
    return s[max(0, min(len(s) - 1, math.ceil(p / 100 * len(s)) - 1))]


def fmt(v):
    return "n/a" if v is None else f"{v:.2f}"


def throughput():
    """One row per run, then the median per configuration. Judge-side counts come from that run's judge log."""
    import re
    import subprocess
    runs = {}
    for path in sorted(glob.glob(f"{R}/throughput/c*-p*-run[0-9].json")):
        name = os.path.basename(path)[:-5]
        conf = name.rsplit("-run", 1)[0]
        s = json.load(open(path))["summary"]
        log = open(f"{R}/throughput/{name}-judge-logs.txt", errors="replace").read()
        judged = {}
        for sid in re.findall(r"Starting judge submissionId=([A-Za-z0-9]+)", log):
            judged[sid] = judged.get(sid, 0) + 1
        a = json.loads(subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "throughput_analysis.py"),
                                       f"{R}/throughput/{name}"], capture_output=True, text=True).stdout)
        wrong = sum(v for k, v in s["verdict_counts"].items() if k != "ACCEPTED")
        runs.setdefault(conf, []).append({
            "name": name, "vpm": s["verdicts_per_min_overall"], "vpm_ss": s["verdicts_per_min_p10_p90"],
            "correct_vpm": s["verdict_counts"].get("ACCEPTED", 0) / s["last_verdict_s"] * 60,
            "last_s": s["last_verdict_s"], "wrong": wrong, "mix": s["verdict_counts"],
            "judged_twice": sum(1 for v in judged.values() if v > 1),
            "evictions": log.count("consumer poll timeout has expired"),
            "redeliveries_skipped": log.count("Skipping already terminal"),
            "host_timeouts": log.count("Docker process timed out"),
            # Docker CLI exit 125 = the daemon refused the run (here: container name already in use).
            "name_conflicts": len(re.findall(r"Compilation finished .*exitCode=125 ", log)),
            "alive": a["mean_sandbox_containers_alive"], "useful": a["share_of_container_lifetime_running_user_code_or_gxx"],
            "c2s_p50": a["create_to_start_ms"]["p50"], "c2s_p95": a["create_to_start_ms"]["p95"],
            "cpu": a["vm_cpu_busy_mean"], "lost": s["n"] - s["verdicts"], "dup_sse": s["duplicate_terminal_events"],
        })
    print("| run | verdicts/min | correct verdicts/min | steady (p10-p90) | drain s | wrong verdicts | judged twice | evictions | "
          "compile exit 125 | host-timeout TLE | sandboxes alive (mean) | useful share | create->start p50/p95 ms | VM CPU busy |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for conf, rows in runs.items():
        for r in rows:
            print(f"| {r['name']} | {r['vpm']:.2f} | {r['correct_vpm']:.2f} | {fmt(r['vpm_ss'])} | {r['last_s']:.0f} | {r['wrong']} {r['mix']} | "
                  f"{r['judged_twice']} | {r['evictions']} | {r['name_conflicts']} | {r['host_timeouts']} | {r['alive']:.2f} | "
                  f"{r['useful']:.0%} | {r['c2s_p50']:.0f} / {r['c2s_p95']:.0f} | {r['cpu']:.0%} |")
    print()
    print("| config | runs | verdicts/min (median) | correct verdicts/min (median) | per run | wrong verdicts (total) | judged twice (total) | lost | duplicate SSE verdicts |")
    print("|---|---:|---:|---:|---|---:|---:|---:|---:|")
    for conf, rows in runs.items():
        print(f"| {conf} | {len(rows)} | {statistics.median(r['vpm'] for r in rows):.2f} | "
              f"{statistics.median(r['correct_vpm'] for r in rows):.2f} | "
              f"{', '.join(fmt(r['vpm']) for r in rows)} | {sum(r['wrong'] for r in rows)} | "
              f"{sum(r['judged_twice'] for r in rows)} | {sum(r['lost'] for r in rows)} | {sum(r['dup_sse'] for r in rows)} |")

if __name__ == "__main__":
    for section in (sys.argv[1:] or ["cache", "submit", "e2e", "throughput"]):
        print(f"\n### {section}\n")
        globals()[section]()
