import sys; sys.path.insert(0, ".e2e")
from common import *
import glob
X = [x for x in (json.load(open(f)) for f in sorted(glob.glob("client/src/explanations/*.json"))) if x["id"] in json.load(open(".e2e/new.json"))]; jobs = [(x["id"], l, x["code"][l]["source"]) for x in X for l in ("cpp", "java", "python")]; us = [user(f"sol{i}") for i in range(12)]; res = {}
def lane(k):
    for pid, l, src in jobs[k::12]:
        r, t = judge(us[k], pid, src, l); res[(pid, l)] = (r["status"], r.get("executionTimeMs"), str(r.get("result"))[:200]); time.sleep(5)
with ThreadPoolExecutor(12) as ex: list(ex.map(lane, range(12)))
wrong = {k: v for k, v in res.items() if v[0] != "ACCEPTED"}; print(f"SOLUTIONS {len(res) - len(wrong)} of {len(jobs)} accepted by the real judge"); [print("  ", k, v) for k, v in wrong.items()]
print("slowest:", sorted(((v[1] or 0, *k) for k, v in res.items()), reverse=True)[:4])
