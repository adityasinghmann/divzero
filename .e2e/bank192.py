import sys; sys.path.insert(0, ".e2e")
from common import *
progs = json.load(open(".e2e/progs.json")); ids = list(progs); us = [user(f"bank{i}") for i in range(24)]; out = {}
def lane(k):
    for n, pid in enumerate(ids[k::24]):
        r, t = judge(us[k], pid, progs[pid], "python"); out[pid] = (r["status"], r.get("executionTimeMs"), (r.get("result") or {}))
        time.sleep(1)
t0 = time.time()
with ThreadPoolExecutor(24) as ex: list(ex.map(lane, range(24)))
badp = {k: v for k, v in out.items() if v[0] != "ACCEPTED"}
check(f"All {len(ids)} problems accept a correct Python solution", not badp and len(out) == 192, f"{time.time()-t0:.0f} s in total"); [print("   ", k, v[0], str(v[2])[:200]) for k, v in badp.items()]
print("slowest (all tests of a problem):", sorted(((v[1] or 0, k[4:]) for k, v in out.items()), reverse=True)[:5]); print(f"TOTAL {ok} passed, {bad} failed") if False else None
import common; print(f"BANK TOTAL {common.ok} passed, {common.bad} failed")
