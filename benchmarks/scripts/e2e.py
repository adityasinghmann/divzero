"""Item 3: submit -> final verdict over SSE, one submission at a time (judge otherwise idle).

  python scripts/e2e.py <ac|tle> <count> <out-name> [user-offset]

Client-side timestamps only; scripts/e2e_breakdown.py joins them with the API/judge logs and the
docker events captured during the run.
"""
import sys
import time

import benchlib as b

kind, count, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
offset = int(sys.argv[4]) if len(sys.argv) > 4 else 0
users = b.tokens()["users"]
problem = next(p for p in b.problems() if p["family"] == "array-sum")
code = b.solution_for(problem) if kind == "ac" else b.program("tle.cpp")

rows = []
for i in range(count):
    user = users[(offset + i) % len(users)]
    sub = b.submit(user["token"], problem["id"], code)
    if sub["status"] != 202:
        rows.append({"i": i, "error": sub["status"], "body": sub["body"]})
        print(f"{kind} #{i}: HTTP {sub['status']} {sub['body']}", flush=True)
        continue
    events, connections = b.watch(user["token"], sub["submission_id"])
    final = next((e for e in events if e["terminal"]), None)
    row = {
        "i": i, "submission_id": sub["submission_id"], "t_send": sub["t_send"],
        "t_accepted": sub["t_accepted"], "events": events, "connections": connections,
        "t_verdict": final["t"] if final else None, "verdict": final["status"] if final else None,
        "compileTimeMs": final.get("compileTimeMs") if final else None,
        "executionTimeMs": final.get("executionTimeMs") if final else None,
    }
    rows.append(row)
    total = (row["t_verdict"] - row["t_send"]) * 1000 if final else None
    print(f"{kind} #{i}: {row['verdict']} total={total:.0f}ms accept={(row['t_accepted']-row['t_send'])*1000:.1f}ms "
          f"events={[e['status'] for e in events]}", flush=True)
    time.sleep(1.0)  # let the judge go idle so samples do not overlap

b.save(out, {"kind": kind, "problem": problem, "rows": rows})
