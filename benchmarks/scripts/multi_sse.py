"""Item 5c: two API instances (api, api2). Each submission is sent to one instance (alternating),
and the client watches it on BOTH instances at once. A verdict counts as delivered on an instance
when that instance's stream ends with the terminal event.

  python scripts/multi_sse.py <out-name> [n=20] [user-offset=100]
"""
import sys
import threading

import benchlib as b

out = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
offset = int(sys.argv[3]) if len(sys.argv) > 3 else 100
users = b.tokens()["users"]
problem = next(p for p in b.problems() if p["family"] == "array-sum")
code = b.solution_for(problem)
HOSTS = ["api", "api2"]

rows = []
for i in range(n):
    user = users[(offset + i) % len(users)]
    submit_host = HOSTS[i % 2]
    sub = b.submit(user["token"], problem["id"], code, host=submit_host)
    row = {"i": i, "submission_id": sub["submission_id"], "submitted_to": submit_host, "http": sub["status"],
           "t_accepted": sub["t_accepted"], "streams": {}}
    if sub["status"] == 202:
        def follow(host, row=row, user=user, sid=sub["submission_id"]):
            events, connections = b.watch(user["token"], sid, host=host, deadline_s=900)
            final = next((e for e in events if e["terminal"]), None)
            row["streams"][host] = {"verdict": final["status"] if final else None,
                                    "t_verdict": final["t"] if final else None,
                                    "statuses": [e["status"] for e in events], "connections": connections}
        threads = [threading.Thread(target=follow, args=(h,)) for h in HOSTS]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        times = [s["t_verdict"] for s in row["streams"].values() if s["t_verdict"]]
        row["delivery_skew_ms"] = (max(times) - min(times)) * 1000 if len(times) == 2 else None
    rows.append(row)
    print(i, submit_host, {h: s["verdict"] for h, s in row["streams"].items()},
          f"skew={row.get('delivery_skew_ms')}", flush=True)

summary = {
    "submissions": n,
    "delivered": {h: sum(1 for r in rows if r["streams"].get(h, {}).get("verdict")) for h in HOSTS},
    "delivered_on_other_instance": sum(
        1 for r in rows if r["streams"].get("api2" if r["submitted_to"] == "api" else "api", {}).get("verdict")),
    "both_instances_same_verdict": sum(
        1 for r in rows if len({s.get("verdict") for s in r["streams"].values()}) == 1
        and all(s.get("verdict") for s in r["streams"].values())),
    "delivery_skew_ms": b.summary([r["delivery_skew_ms"] for r in rows if r.get("delivery_skew_ms") is not None]),
}
b.save(out, {"summary": summary, "rows": rows})
print(summary)
