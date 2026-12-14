"""Item 7: the per-user submission limit (production config: 10 per 60 s fixed window).

  python scripts/ratelimit.py <out-name> <user-index-a> <user-index-b>

Uses a program that fails to compile, so the accepted submissions cost the judge one compile each.
  sequential: one user sends 15 submissions back to back
  burst:      another user sends 30 submissions at the same instant (checks the INCR is atomic)
  rollover:   the first user submits again once the next window has started
Every phase starts just after a window boundary so it cannot straddle two windows.
"""
import sys
import threading
import time

import benchlib as b

out, ua, ub = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
WINDOW = 60
users = b.tokens()["users"]
problem = b.problems()[0]
code = b.program("compile-error.cpp")


def wait_for_window_start():
    now = time.time()
    time.sleep(WINDOW - (now % WINDOW) + 0.5)


def one(token):
    s = b.submit(token, problem["id"], code)
    return {"status": s["status"], "retry_after": s["headers"].get("Retry-After"),
            "body": s["body"] if s["status"] != 202 else None,
            "ms": (s["t_accepted"] - s["t_send"]) * 1000, "t": s["t_send"]}


result = {}

wait_for_window_start()
result["sequential"] = [one(users[ua]["token"]) for _ in range(15)]

wait_for_window_start()
barrier = threading.Barrier(30)


def burst_one(_):
    barrier.wait()
    return one(users[ub]["token"])


result["burst"] = b.parallel(burst_one, list(range(30)), 30)

wait_for_window_start()
result["rollover"] = [one(users[ua]["token"])]


def counts(rows):
    c = {}
    for r in rows:
        c[r["status"]] = c.get(r["status"], 0) + 1
    return c


summary = {
    "sequential_status_sequence": [r["status"] for r in result["sequential"]],
    "sequential_counts": counts(result["sequential"]),
    "first_rejected_attempt": next((i + 1 for i, r in enumerate(result["sequential"]) if r["status"] != 202), None),
    "retry_after_values": sorted({r["retry_after"] for r in result["sequential"] + result["burst"] if r["retry_after"]}),
    "rejection_body": next((r["body"] for r in result["sequential"] if r["status"] == 429), None),
    "burst_counts": counts(result["burst"]),
    "rollover_counts": counts(result["rollover"]),
    "accepted_ms": b.summary([r["ms"] for r in result["sequential"] + result["burst"] if r["status"] == 202]),
    "rejected_ms": b.summary([r["ms"] for r in result["sequential"] + result["burst"] if r["status"] == 429]),
}
b.save(out, {"summary": summary, "raw": result})
print(summary)
