import sys; sys.path.insert(0, ".e2e")
from common import *
import common
def get(path, tok=None, t=40):
    s0 = time.time()
    try: s, b = call("GET", path, tok)
    except Exception as e: s, b = type(e).__name__, str(e)[:100]
    return s, time.time() - s0, b
def post(path, body, tok=None):
    s0 = time.time()
    try: s, b = call("POST", path, tok, body)
    except Exception as e: s, b = type(e).__name__, str(e)[:100]
    return s, time.time() - s0, b
def back(tok, limit=240):
    t = time.time()
    while time.time() - t < limit:
        try:
            if call("GET", "/api/me", tok)[0] == 200 and call("GET", "/api/view-problems", tok)[0] == 200: return time.time() - t
        except Exception: pass
        time.sleep(.5)
    return None
GOOD = SOL[CW]["cpp"]["source"]; PID = lambda c: sh(f"docker inspect -f '{{{{.State.Pid}}}}' divzero-{c}-1").stdout.strip()
restarts = lambda: sh("docker inspect -f '{{.Name}}:{{.RestartCount}}' $(docker ps -aq --filter name=divzero-)").stdout.split()
T = user("chaos"); call("GET", "/api/view-problems", T); r, t = judge(T, CW, GOOD); check("Before: a submission is accepted", r["status"] == "ACCEPTED", f"{t:.1f} s")
def works(n, who=None):
    k = who or user(n); b = back(k); r, t = judge(k, CW, GOOD); check(f"{n}: the site and the judge recover without help", b is not None and r["status"] == "ACCEPTED", f"site after {b if b is None else round(b,1)} s, verdict {r['status']} after {t:.1f} s")
print("### Redis is gone"); sh(COMPOSE + "stop redis"); time.sleep(2); K = {}
for p in ("/api/me", "/api/view-problems", "/api/view-problem?problemId=" + CW, "/api/leaderboard"): K[p] = get(p, T)[:2]
K["signin"] = post("/api/signin", dict(username="chaos", password=PW))[:2]; s, d, b = post("/api/submit-code", dict(code=GOOD, problemId=CW), T); K["submit"] = (s, d); print("  ", {k: (v[0], round(v[1], 1)) for k, v in K.items()})
check("Without Redis everything still answers", all(v[0] in (200, 202) for v in K.values()), f"slowest {max(v[1] for v in K.values()):.1f} s"); r = wait(T, b["submissionId"], 60)[0] if s == 202 else {}; check("and code is still judged", r.get("status") == "ACCEPTED", r.get("status")); sh(COMPOSE + "start redis"); works("redis_back")
print("### Kafka is gone"); T2 = user("kafkaless"); sh(COMPOSE + "stop kafka"); time.sleep(2); s, d, b = post("/api/submit-code", dict(code=GOOD, problemId=CW), T2); check("Without Kafka code is accepted for judging", s == 202, f"{s} in {d:.1f} s"); check("and pages still answer", get("/api/view-problems", T2)[0] == 200); sh(COMPOSE + "start kafka"); t0 = time.time(); r = wait(T2, b["submissionId"], 200)[0] if s == 202 else {}; check("and it is judged once Kafka is back", r.get("status") == "ACCEPTED", f"{r.get('status')} {time.time()-t0:.0f} s after the start")
print("### Postgres is gone"); sh(COMPOSE + "stop postgres"); time.sleep(2); K = {p: get(p, T) for p in ("/api/me", "/api/view-problems", "/api/leaderboard")}; K["signin"] = post("/api/signin", dict(username="chaos", password=PW)); K["submit"] = post("/api/submit-code", dict(code=GOOD, problemId=CW), T); print("  ", {k: (v[0], round(v[1], 1), str(v[2])[:90]) for k, v in K.items()})
check("Without the database requests end in a clear error, not a hang", all(v[1] < 12 for v in K.values()) and all(isinstance(v[0], int) for v in K.values()), f"slowest {max(v[1] for v in K.values()):.1f} s"); check("and nobody is signed out by it (no 401)", K["/api/me"][0] != 401, K["/api/me"][0]); check("and no internals leak", not any(w in str(v[2]) for v in K.values() for w in ("jdbc", "Exception", "hibernate", "SQL")), "")
sh(COMPOSE + "start postgres"); works("postgres_back", T)
print("### Crashes"); X = [submit(user(f"crash{i}"), CW, GOOD)[1]["submissionId"] for i in range(6)]; sh("sudo kill -9 " + PID("judge")); time.sleep(1); R = [wait(T, x, 1) for x in X[:0]]
time.sleep(1); works("judge_killed"); left = sh("docker ps -a --filter name=divzero_ --format '{{.Names}} {{.Status}}'").stdout.split("\n"); time.sleep(20); left = [x for x in sh("docker ps -a --filter name=divzero_ --format '{{.Names}} {{.Status}}'").stdout.split("\n") if x]; check("No sandbox containers are left over after the crash", not left, left[:3]); print("   workspaces:", sh("sudo ls /var/lib/divzero-workspaces | wc -l").stdout.strip())
q = sh(COMPOSE + "exec -T postgres psql -U divzero -d divzero -At -c \"select status,count(*) from \\\"Submission\\\" group by 1\"").stdout.split(); check("Every submission has a verdict", not any(x.startswith(("QUEUED", "RUNNING", "INTERNAL")) for x in q), q)
for c in ("api", "client", "caddy", "postgres", "redis", "kafka"):
    sh("sudo kill -9 " + PID(c)); time.sleep(.5); works(c + "_killed", T)
print("   restarts:", restarts())
print("### The whole machine restarts"); y = submit(user("reboot"), CW, "import time\nwhile True: pass", "python")[1]["submissionId"]; time.sleep(1); t0 = time.time(); sh("sudo systemctl restart docker"); b = back(T, 300); check("Everything starts by itself after a reboot", b is not None, f"{time.time()-t0:.0f} s"); works("reboot_done", T); r = wait(T, y, 1)
q = sh(COMPOSE + "exec -T postgres psql -U divzero -d divzero -At -c \"select status,count(*) from \\\"Submission\\\" group by 1\"").stdout.split(); print("   verdicts:", q); wait(T, y, 1); time.sleep(40); left = [x for x in sh("docker ps -a --filter name=divzero_ --format '{{.Names}} {{.Status}}'").stdout.split("\n") if x]; check("No sandbox containers are left over after a reboot", not left, left[:3]); print("   workspaces:", sh("sudo ls /var/lib/divzero-workspaces | wc -l").stdout.strip())
print("### The disk is full"); d = sh("docker info -f '{{.DockerRootDir}}'").stdout.strip(); free = int(sh(f"df --output=avail -B1 {d} | tail -1").stdout); sh(f"sudo fallocate -l {free - 2_000_000} {d}/fill"); print("  ", sh(f"df -h {d} | tail -1").stdout.strip())
z = []
for i in range(40): z.append(post("/api/signup", dict(username=f"full{i}", name="f", password=PW))[0])
s, dd, b = post("/api/submit-code", dict(code=GOOD + "\n//" + "x" * 60000, problemId=CW), T); r = wait(T, b["submissionId"], 60)[0] if s == 202 else {}; print("   signups:", {str(c): z.count(c) for c in set(z)}, "submit:", s, r.get("status"), "pages:", [get(p, T)[0] for p in ("/api/view-problems", "/problems")])
sh(f"sudo rm {d}/fill"); time.sleep(5); works("disk_freed", T); print("   restarts:", restarts())
print(f"CHAOS TOTAL {common.ok} passed, {common.bad} failed")
