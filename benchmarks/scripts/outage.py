"""Item 5a client: submit N solutions while Kafka is down, then follow every one over SSE until a
verdict (the shell script restarts Kafka meanwhile).

  python scripts/outage.py <out-name> [n=100] [user-offset=0]
"""
import sys
import threading

import benchlib as b

out = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 100
offset = int(sys.argv[3]) if len(sys.argv) > 3 else 0
users = b.tokens()["users"]
problems = b.problems()

subs = []
for i in range(n):
    user, problem = users[(offset + i) % len(users)], problems[i % len(problems)]
    s = b.submit(user["token"], problem["id"], b.solution_for(problem))
    subs.append({"i": i, "user": user["username"], "token": user["token"], "problem": problem["id"], **s})
codes = {}
for s in subs:
    codes[s["status"]] = codes.get(s["status"], 0) + 1
print(f"SUBMITTED {n}: HTTP {codes}", flush=True)
b.save(out + ".submitted.json", [{k: v for k, v in s.items() if k not in ("token", "headers")} for s in subs])

results = {}


def follow(s):
    if s["status"] != 202:
        return
    events, connections = b.watch(s["token"], s["submission_id"], deadline_s=5400)
    results[s["submission_id"]] = {
        "terminal_events": [e for e in events if e["terminal"]],
        "statuses_seen": [e["status"] for e in events], "connections": connections,
    }


threads = [threading.Thread(target=follow, args=(s,)) for s in subs]
for t in threads:
    t.start()
for t in threads:
    t.join()

rows = []
for s in subs:
    r = results.get(s["submission_id"], {"terminal_events": [], "statuses_seen": [], "connections": 0})
    rows.append({"submission_id": s["submission_id"], "http": s["status"], "t_accepted": s["t_accepted"],
                 "verdict": r["terminal_events"][0]["status"] if r["terminal_events"] else None,
                 "t_verdict": r["terminal_events"][0]["t"] if r["terminal_events"] else None,
                 "terminal_events": len(r["terminal_events"]), "connections": r["connections"],
                 "statuses_seen": r["statuses_seen"]})
summary = {
    "submitted": n, "accepted_202": sum(1 for r in rows if r["http"] == 202),
    "verdict_received": sum(1 for r in rows if r["verdict"]),
    "no_verdict": sum(1 for r in rows if r["http"] == 202 and not r["verdict"]),
    "more_than_one_terminal_event": sum(1 for r in rows if r["terminal_events"] > 1),
    "verdict_counts": {v: sum(1 for r in rows if r["verdict"] == v) for v in {r["verdict"] for r in rows}},
}
b.save(out + ".json", {"summary": summary, "rows": rows})
print(summary, flush=True)
