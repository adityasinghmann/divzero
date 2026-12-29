import sys; sys.path.insert(0, ".e2e")
from common import *
import common, random
MIN = float(sys.argv[1]); U = [user(f"soak{i}") for i in range(100)]; ids = [p["id"] for p in call("GET", "/api/view-problems", U[0])[1]]; end = time.time() + MIN * 60; lat = []; bad_ = []; ver = []; track = []
def visitor(k):
    r = random.Random(k)
    while time.time() < end:
        p = r.choice(["/api/view-problems", "/api/leaderboard", "/problems", "/api/me"] + ["/api/view-problem?problemId=" + r.choice(ids)] * 4 + ["/api/view-submissions?problemId=" + r.choice(ids)] * 2); t = time.time()
        try: s = call("GET", p, U[k])[0]
        except Exception as e: s = type(e).__name__
        lat.append(time.time() - t); s == 200 or bad_.append((s, p)); time.sleep(r.random() * 2)
def coder(k):
    r = random.Random(1000 + k)
    while time.time() < end: pid = r.choice(list(SOL)); l = r.choice(["cpp", "java", "python"]); v, t = judge(U[k], pid, SOL[pid][l]["source"], l); ver.append((v["status"], t)); time.sleep(8)
def watch():
    while time.time() < end:
        o = {l.split("|")[0]: l.split("|")[1].split("/")[0].strip() for l in sh("docker stats --no-stream --format '{{.Name}}|{{.MemUsage}}'").stdout.split("\n") if "divzero-" in l}
        fd = sh("sudo ls /proc/$(docker inspect -f '{{.State.Pid}}' divzero-api-1)/fd | wc -l").stdout.strip(); th = sh("sudo ls /proc/$(docker inspect -f '{{.State.Pid}}' divzero-api-1)/task | wc -l").stdout.strip(); track.append((o.get("divzero-api-1"), o.get("divzero-judge-1"), fd, th)); time.sleep(60)
w = threading.Thread(target=watch); w.start()
with ThreadPoolExecutor(110) as ex: [ex.submit(visitor, k) for k in range(100)]; [ex.submit(coder, k) for k in range(8)]
w.join(); L = sorted(lat); check(f"{len(L)} page requests by 100 visitors in {MIN:.0f} minutes without an error", not bad_, bad_[:4]); check("Answers stay quick", L[int(len(L)*.99)] < 1, f"median {L[len(L)//2]*1000:.0f} ms, 99% under {L[int(len(L)*.99)]*1000:.0f} ms, worst {L[-1]*1000:.0f} ms"); V = [v for v, _ in ver]; check(f"{len(V)} submissions meanwhile are all accepted", set(V) == {"ACCEPTED"}, f"longest wait {max(t for _, t in ver):.0f} s {set(V)}")
print("   api memory, judge memory, api open files, api threads, each minute:"); [print("    ", x) for x in track[::3] + track[-1:]]; q = sh(COMPOSE + "exec -T postgres psql -U divzero -d divzero -At -c 'select count(*) from pg_stat_activity'").stdout.strip(); print("   database connections:", q); print(f"SOAK TOTAL {common.ok} passed, {common.bad} failed")
