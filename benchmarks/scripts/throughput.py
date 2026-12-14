"""Item 4: N submissions released at the same instant (one per user, so the per-user rate limit is
never involved), then every client follows its own SSE stream until the verdict.

  python scripts/throughput.py <out-name> [n=200] [kind=ac]

Each submission i goes to problem i mod 50 with that problem family's accepted solution, so all 10
tests of every submission run (the most expensive verdict).
"""
import sys
import threading
import time

import benchlib as b

out = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
users = b.tokens()["users"]
problems = b.problems()
assert n <= len(users), "one user per submission"

barrier = threading.Barrier(n)
rows = [None] * n


def client(i):
    user, problem = users[i], problems[i % len(problems)]
    code = b.solution_for(problem)
    barrier.wait()
    sub = b.submit(user["token"], problem["id"], code)
    row = {"i": i, "problem": problem["id"], "status": sub["status"], "submission_id": sub["submission_id"],
           "t_send": sub["t_send"], "t_accepted": sub["t_accepted"]}
    if sub["status"] == 202:
        events, connections = b.watch(user["token"], sub["submission_id"], deadline_s=7200)
        final = next((e for e in events if e["terminal"]), None)
        row.update({"t_verdict": final["t"] if final else None, "verdict": final["status"] if final else None,
                    "connections": connections,
                    "terminal_events": sum(1 for e in events if e["terminal"])})
    rows[i] = row


threads = [threading.Thread(target=client, args=(i,)) for i in range(n)]
for t in threads:
    t.start()
for t in threads:
    t.join()

t0 = min(r["t_send"] for r in rows)
done = sorted(r["t_verdict"] - t0 for r in rows if r.get("t_verdict"))
accepted = [r for r in rows if r["status"] == 202]


def rate_between(lo, hi):
    """Verdicts per minute between the lo-th and hi-th verdict (steady state, no ramp/tail)."""
    a, z = done[int(lo * (len(done) - 1))], done[int(hi * (len(done) - 1))]
    return (int(hi * (len(done) - 1)) - int(lo * (len(done) - 1))) / (z - a) * 60 if z > a else None


summary = {
    "n": n, "accepted_202": len(accepted), "verdicts": len(done),
    "verdict_counts": {v: sum(1 for r in rows if r.get("verdict") == v) for v in {r.get("verdict") for r in rows}},
    "submit_burst_ms": b.summary([(r["t_accepted"] - r["t_send"]) * 1000 for r in rows]),
    "first_verdict_s": done[0] if done else None,
    "last_verdict_s": done[-1] if done else None,
    "verdicts_per_min_overall": len(done) / done[-1] * 60 if done else None,
    "verdicts_per_min_p10_p90": rate_between(0.10, 0.90) if len(done) > 10 else None,
    "time_to_verdict_s": b.summary(done),
    "sse_reconnects": sum(r.get("connections", 1) - 1 for r in rows),
    "duplicate_terminal_events": sum(max(0, r.get("terminal_events", 0) - 1) for r in rows),
}
b.save(out, {"summary": summary, "rows": rows, "t0": t0})
print({k: v for k, v in summary.items() if k not in ("submit_burst_ms", "time_to_verdict_s")})
