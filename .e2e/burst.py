import sys; sys.path.insert(0, ".e2e")
from common import *
LG = ["cpp", "java", "python"]; us = [user(f"burst{i}") for i in range(30)]; res = []; P = list(SOL)
for i in range(6): judge(us[i], P[i], SOL[P[i]][LG[i % 3]]["source"], LG[i % 3])
def lane(k):
    for n in range(10): l = LG[(k + n) % 3]; p = P[(k * 3 + n) % 7]; r, t = judge(us[k], p, SOL[p][l]["source"], l); res.append((r["status"], t, r.get("compileTimeMs") or 0, r.get("executionTimeMs") or 0))
t0 = time.time()
with ThreadPoolExecutor(30) as ex: list(ex.map(lane, range(30)))
el = time.time() - t0; print(f"BURST {sys.argv[1]}: {len(res)} in {el:.0f} s = {len(res)/el*60:.0f} per minute, all accepted: {all(r[0] == 'ACCEPTED' for r in res)}, median wait {st.median(r[1] for r in res):.1f} s, longest {max(r[1] for r in res):.0f} s, compile median {st.median(r[2] for r in res):.0f} ms, run median {st.median(r[3] for r in res):.0f} ms", flush=True)
