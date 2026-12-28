import json, ssl, sys, time, subprocess, urllib.request, urllib.error, urllib.parse, threading, statistics as st, socket, http.client
from concurrent.futures import ThreadPoolExecutor
B = "https://localhost"
CTX = ssl._create_unverified_context()
COMPOSE = "docker compose -f docker-compose.prod.yml --env-file .env.production "
ok = bad = 0
def check(name, cond, info=""):
    global ok, bad
    ok += bool(cond); bad += not cond
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info != "" else ""), flush=True)
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True)
def call(method, path, token=None, body=None, raw=False):
    h = {"Content-Type": "application/json"}
    if token: h["Authorization"] = token
    r = urllib.request.Request(B + path, method=method, headers=h, data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(r, context=CTX, timeout=30) as f: s, t, hd = f.status, f.read(), f.headers
    except urllib.error.HTTPError as e: s, t, hd = e.code, e.read(), e.headers
    if raw: return s, t, hd
    try: return s, json.loads(t)
    except Exception: return s, t[:200]
PW = "e2e-throwaway-1"
def user(n):
    s, b = call("POST", "/api/signup", body=dict(username=n, name=n.title(), password=PW)); assert s == 201, (s, b); return b["token"]
def submit(tok, pid, code): return call("POST", "/api/submit-code", tok, dict(code=code, problemId=pid))
def wait(tok, sid, limit=150):
    t = time.time()
    while time.time() - t < limit:
        s, b = call("GET", "/api/view-submission?submissionId=" + sid, tok)
        if s == 200 and b["terminal"]: return b, time.time() - t
        time.sleep(.2)
    return dict(status="NO VERDICT", result=None), limit
def judge(tok, pid, code):
    t = time.time(); s, b = submit(tok, pid, code)
    if s != 202: return dict(status=f"HTTP {s}", result=b), 0
    r, _ = wait(tok, b["submissionId"]); return r, time.time() - t
SOL = {}
for slug in "valid-palindrome two-sum-in-a-sorted-array 3sum container-with-most-water trapping-rain-water move-zeroes sort-colors".split():
    SOL["dsa-" + slug] = json.load(open(f"client/src/explanations/dsa-{slug}.json"))["code"]
CW = "dsa-container-with-most-water"

def stats(label):
    o = sh("docker stats --no-stream --format '{{.Name}}|{{.MemUsage}}|{{.CPUPerc}}'").stdout.strip().splitlines(); total = 0; row = []
    for l in o:
        n, m, c = l.split("|"); v = m.split("/")[0].strip(); x = float(v[:-3]) * {"GiB": 1024, "MiB": 1, "KiB": 1/1024}.get(v[-3:], 0); total += x; row.append(f"{n.split('-')[-2] if '-' in n else n} {x:.0f}")
    print(f"MEMORY {label}: {total:.0f} MiB in containers ({', '.join(row)}); host used {sh('free -m').stdout.splitlines()[1].split()[2]} MiB", flush=True)


def kafka(c): return sh(COMPOSE + "exec -T kafka /opt/kafka/bin/" + c).stdout
def follow(tok, pid, code):
    s, b = submit(tok, pid, code); sid = b["submissionId"]; t0 = time.time(); stored = [None]
    def poll():
        while time.time() - t0 < 60:
            s, v = call("GET", "/api/view-submission?submissionId=" + sid, tok)
            if s == 200 and v["terminal"]: stored[0] = time.time() - t0; return
            time.sleep(.05)
    th = threading.Thread(target=poll); th.start(); live = None; seen = []
    req = urllib.request.Request(B + "/api/submission-events?submissionId=" + sid, headers={"Authorization": tok, "Accept": "text/event-stream, application/json"})
    with urllib.request.urlopen(req, context=CTX, timeout=60) as f:
        for line in f:
            if line.startswith(b"data:"):
                d = json.loads(line[5:]); seen.append(d["status"])
                if d["terminal"]: live = time.time() - t0; break
    th.join(); return sid, stored[0], live, seen
print(kafka("kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --all-groups")); rows = []
for phase, n in (("fresh start", 30), ("after the API restarted", 15)):
    if n == 15: sh(COMPOSE + "restart api"); time.sleep(45)
    us = [user(f"{phase.split()[0]}{i}") for i in range(n // 5)]
    for i in range(n):
        sid, stored, live, seen = follow(us[i // 5], CW, SOL[CW]["cpp"]["source"]); rows.append((phase, sid, live - stored)); print(f"{phase} {i+1:>2} {sid} stored {stored:5.2f} s, shown {live:5.2f} s, extra {live-stored:5.2f} s {seen}", flush=True); time.sleep(.5)
    x = [r[2] for r in rows if r[0] == phase]; print(f"{phase}: {sum(v > 1 for v in x)} of {n} shown more than 1 s late; median {st.median(x):.2f} s, worst {max(x):.2f} s")
print(kafka("kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --all-groups"))
late = [r for r in rows if r[2] > 1][:4]; fine = [r for r in rows if r[2] <= 1][:2]
logs = {x: sh(COMPOSE + "logs --no-color " + x).stdout.splitlines() for x in ("api", "judge")}
for r in late + fine:
    print("---", "LATE" if r[2] > 1 else "ON TIME", r[1])
    for n, l in logs.items():
        for q in l:
            if r[1] in q: print("  ", q[:330])
print("--- partition assignments"); [print("  ", n, q[:300]) for n, l in logs.items() for q in l if "partitions assigned" in q or "Resetting offset" in q or "Found no committed offset" in q]
