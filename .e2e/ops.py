import sys; sys.path.insert(0, ".e2e")
from common import *
import common, sys, random
phase = sys.argv[1]
if phase == "seed":   # on the version from main
    T = user("early_user"); r, t = judge(T, CW, SOL[CW]["cpp"]["source"]); print("old version:", r["status"]); json.dump(dict(token=T, id=r["submissionId"]), open("/tmp/early.json", "w"))
if phase == "upgraded":
    e = json.load(open("/tmp/early.json")); check("After the upgrade the old session still works", call("GET", "/api/me", e["token"])[0] == 200); s, h = call("GET", "/api/view-submissions?problemId=" + CW, e["token"]); check("Old submissions are kept and shown as C++", s == 200 and len(h) == 1 and h[0]["language"] == "cpp", h); check("and can be opened", call("GET", "/api/view-submission?submissionId=" + e["id"], e["token"])[1].get("status") == "ACCEPTED")
    r, t = judge(e["token"], CW, SOL[CW]["java"]["source"], "java"); check("The old user can submit Java", r["status"] == "ACCEPTED", r["status"])
if phase == "load":
    U = [user(f"soak{i}") for i in range(60)]; LG = ["cpp", "java", "python"]; stats("before the load"); T = []; res = []
    def worker(k):
        for n in range(8):
            pid = random.choice(list(SOL)); l = random.choice(LG); r, t = judge(U[k], pid, SOL[pid][l]["source"], l); res.append(r["status"]); T.append(t); time.sleep(random.random() * 3)
    def reader(k):
        out = []; end = time.time() + 60
        while time.time() < end: t = time.time(); s = call("GET", random.choice(["/api/view-problems", "/api/leaderboard", "/api/view-problem?problemId=" + random.choice(list(SOL))]), U[k])[0]; out.append((s, time.time() - t))
        return out
    t0 = time.time()
    with ThreadPoolExecutor(90) as ex:
        w = [ex.submit(worker, k) for k in range(60)]; rd = [ex.submit(reader, k) for k in range(25)]; [x.result() for x in w]; R = [y for x in rd for y in x.result()]
    el = time.time() - t0; L = sorted(x[1] for x in R); check(f"{len(res)} submissions in one go are all accepted", set(res) == {"ACCEPTED"} and len(res) == 480, f"{el:.0f} s = {len(res)/el*60:.0f} per minute, median wait {st.median(T):.0f} s, longest {max(T):.0f} s {[x for x in res if x != 'ACCEPTED'][:5]}")
    check("The site stays quick meanwhile", all(x[0] == 200 for x in R) and L[int(len(L)*.95)] < 1, f"{len(R)} page requests in 60 s, median {st.median(L)*1000:.0f} ms, 95% under {L[int(len(L)*.95)]*1000:.0f} ms, worst {L[-1]*1000:.0f} ms"); stats("after the load")
    left = sh("docker ps -aq --filter name=divzero_").stdout.split(); check("The judge leaves nothing behind", not left and sh("sudo ls /var/lib/divzero-workspaces").stdout.split() == [], (len(left), sh("sudo ls /var/lib/divzero-workspaces | wc -l").stdout.strip())); print(sh("df -h / | tail -1").stdout.strip())
if phase == "backup": print(sh("bash deploy/backup.sh").stdout.strip()); T = call("GET", "/api/leaderboard")[1]; json.dump([(x["username"], x["problemsSolved"]) for x in T], open("/tmp/board.json", "w")); print("users before:", len(T))
if phase == "restored":
    T = call("GET", "/api/leaderboard")[1]; got = sorted(map(tuple, [(x["username"], x["problemsSolved"]) for x in T])); want = sorted(map(tuple, json.load(open("/tmp/board.json")))); check("A restored backup brings back every account and score", got == want and len(got) > 5, f"{len(got)} of {len(want)}")
    s, b = call("POST", "/api/signin", body=dict(username="soak1", password=PW)); check("Restored users can sign in", s == 200, s); P = call("GET", "/api/view-problems", b.get("token"))[1] if s == 200 else []; check("All problems are there once", len(P) == len({p["id"] for p in P}) >= 192, len(P))
    if s == 200: r, t = judge(b["token"], CW, SOL[CW]["cpp"]["source"]); check("Judging works after a restore", r["status"] == "ACCEPTED", r["status"])
print(f"OPS {phase} TOTAL {common.ok} passed, {common.bad} failed")
