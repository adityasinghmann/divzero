import sys; sys.path.insert(0, ".e2e")
from common import *
import common, glob
X = [json.load(open(f)) for f in sorted(glob.glob("client/src/explanations/*.json"))]; jobs = [(x["id"], l, x["code"][l]["source"]) for x in X for l in ("cpp", "java", "python")]; us = [user(f"all{i}") for i in range(12)]; res = {}
def lane(k):
    for pid, l, src in jobs[k::12]: r, t = judge(us[k], pid, src, l); res[(pid, l)] = (r["status"], r.get("executionTimeMs") or 0, str(r.get("result"))[:200], r.get("memoryUsageKb") or 0)
t0 = time.time()
with ThreadPoolExecutor(12) as ex: list(ex.map(lane, range(12)))
wrong = {k: v for k, v in res.items() if v[0] != "ACCEPTED"}; check(f"All {len(jobs)} solutions shown on the site are accepted", not wrong and len(res) == 576, f"{time.time()-t0:.0f} s, {576/(time.time()-t0)*60:.0f} per minute"); [print("  ", k, v) for k, v in wrong.items()]
print("slowest:", sorted(((v[1], *k) for k, v in res.items()), reverse=True)[:8]); print("most memory MB:", sorted(((v[3] // 1024, *k) for k, v in res.items()), reverse=True)[:5])
# Wrong programs must fail on every problem.
s, P = call("GET", "/api/view-problems", us[0]); out = {}; bad = [(p["id"], c) for p in P for c in ("print()", "print(open(0).read())")]
def lane2(k):
    for pid, c in bad[k::12]: out[(pid, c)] = judge(us[k], pid, c, "python")[0]["status"]
with ThreadPoolExecutor(12) as ex: list(ex.map(lane2, range(12)))
acc = [k for k, v in out.items() if v == "ACCEPTED"]; check("Printing nothing, or the input, is accepted nowhere", not acc, acc[:5]); check("and always gets the verdict Wrong Answer", set(out.values()) == {"WRONG_ANSWER"}, {v: list(out.values()).count(v) for v in set(out.values())})
h = [(p, l, s) for p, l, s in jobs if l == "python"]; h = [x for _, x in sorted(((res[(p, l)][1], (p, l, s)) for p, l, s in h), reverse=True)[:6]]; same = []
for _ in range(6):
    with ThreadPoolExecutor(12) as ex: same += list(ex.map(lambda i: judge(us[i], h[i % 6][0], h[i % 6][2], "python")[0]["status"], range(12)))
check("The 6 slowest solutions get the same verdict 12 times each on a busy judge", set(same) == {"ACCEPTED"}, {v: same.count(v) for v in set(same)})
stats("after about 1000 submissions"); print(f"ALL576 TOTAL {common.ok} passed, {common.bad} failed")
