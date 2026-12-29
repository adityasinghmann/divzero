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
    for _ in range(30):
        s, b = call("POST", "/api/signup", body=dict(username=n, name=n.title(), password=PW))
        if s != 429: break
        time.sleep(b["retryAfterSeconds"] % 60 + 1)
    assert s == 201, (s, b); return b["token"]
def submit(tok, pid, code, lang=None): return call("POST", "/api/submit-code", tok, dict(code=code, problemId=pid, **({"language": lang} if lang else {})))
def wait(tok, sid, limit=150):
    t = time.time()
    while time.time() - t < limit:
        s, b = call("GET", "/api/view-submission?submissionId=" + sid, tok)
        if s == 200 and b["terminal"]: return b, time.time() - t
        time.sleep(.2)
    return dict(status="NO VERDICT", result=None), limit
def judge(tok, pid, code, lang=None):
    t = time.time(); s, b = submit(tok, pid, code, lang)
    if s != 202: return dict(status=f"HTTP {s}", result=b), 0
    r, _ = wait(tok, b["submissionId"]); return r, time.time() - t
SOL = {}
for slug in "valid-palindrome two-sum-in-a-sorted-array 3sum container-with-most-water trapping-rain-water move-zeroes sort-colors".split():
    SOL["dsa-" + slug] = json.load(open(f"client/src/explanations/dsa-{slug}.json"))["code"]
CW = "dsa-container-with-most-water"

def stats(label):
    o = sh("docker stats --no-stream --format '{{.Name}}|{{.MemUsage}}|{{.CPUPerc}}'").stdout.strip().splitlines(); total = 0; row = []
    for l in o:
        n, m, c = l.split("|")
        if not m.split("/")[0].strip()[:-3]: continue
        v = m.split("/")[0].strip(); x = float(v[:-3]) * {"GiB": 1024, "MiB": 1, "KiB": 1/1024}.get(v[-3:], 0); total += x; row.append(f"{n.split('-')[-2] if '-' in n else n} {x:.0f}")
    print(f"MEMORY {label}: {total:.0f} MiB in containers ({', '.join(row)}); host used {sh('free -m').stdout.splitlines()[1].split()[2]} MiB", flush=True)

print("### Server and access"); stats("idle after start")
s, b = call("GET", "/api/health"); check("API is healthy over HTTPS", s == 200, b)
c = http.client.HTTPConnection("localhost", 80, timeout=10); c.request("GET", "/"); r = c.getresponse(); check("HTTP redirects to HTTPS", r.status in (301, 308), f"{r.status} {r.getheader('Location')}")
for p in ("/actuator", "/actuator/env", "/api/actuator/health"): check(f"{p} is not exposed", call("GET", p)[0] in (401, 404), call("GET", p)[0])
for port, n in ((3000, "API"), (5432, "Postgres"), (6379, "Redis"), (9092, "Kafka")):
    q = socket.socket(); q.settimeout(2); check(f"{n} port {port} is closed from outside", q.connect_ex(("127.0.0.1", port)) != 0); q.close()
s, t, h = call("GET", "/problems", raw=True); check("Deep link serves the site", s == 200 and b'id="root"' in t, f"HSTS={h.get('Strict-Transport-Security')} nosniff={h.get('X-Content-Type-Options')}")
import re
js = re.search(rb'/assets/index-[^"]+\.js', t)[0].decode(); s, _, h = call("GET", js, raw=True); check("Assets are cached for a long time", "max-age=31536000" in (h.get("Cache-Control") or ""), h.get("Cache-Control"))
check("A missing asset gives 404, not a page", call("GET", "/assets/none.js", raw=True)[0] == 404)

print("### Accounts")
A = user("alice"); BOB = user("bob")
check("Duplicate username is refused", call("POST", "/api/signup", body=dict(username="alice", name="x", password=PW))[0] in (400, 409))
check("Short password is refused", call("POST", "/api/signup", body=dict(username="shorty", name="x", password="abc"))[0] == 400)
check("Wrong password gives 401", call("POST", "/api/signin", body=dict(username="alice", password="wrong-one-1"))[0] == 401, call("POST", "/api/signin", body=dict(username="nobody", password="wrong-one-1"))[0])
check("Right password signs in", call("POST", "/api/signin", body=dict(username="alice", password=PW))[0] == 200)
for m, p in (("GET", "/api/view-problems"), ("POST", "/api/submit-code"), ("GET", "/api/me")): check(f"{p} needs a login", call(m, p, body={} if m == "POST" else None)[0] == 401)
check("A forged token is refused", call("GET", "/api/me", A[:-3] + "abc")[0] == 401)
check("A normal user cannot list users or create problems", call("GET", "/api/view-users", A)[0] == 403 and call("POST", "/api/create-problem", A, dict(title="t", description="d"))[0] in (400, 403), (call("GET", "/api/view-users", A)[0], call("POST", "/api/create-problem", A, dict(title="t", description="d"))[0]))

print("### Problems")
s, P = call("GET", "/api/view-problems", A); check("All 192 problems are listed", s == 200 and len(P) == 192, len(P))
broken = []; hidden = 0; T = []
for p in P:
    t0 = time.time(); s, d = call("GET", "/api/view-problem?problemId=" + p["id"], A); T.append(time.time() - t0)
    if s != 200 or not d.get("tests") or not d.get("description"): broken.append(p["id"])
    hidden += sum(not t["sample"] for t in d.get("tests", []))
check("Every problem opens with a statement and samples", not broken, f"median {st.median(T)*1000:.0f} ms, slowest {max(T)*1000:.0f} ms {broken[:3]}")
check("Hidden tests never reach a normal user", hidden == 0)
check("All 7 animated problems exist in the database", set(SOL) <= {p["id"] for p in P})

print("### Correct solutions (the ones the site shows)")
for i, (pid, code) in enumerate(SOL.items()):
    r, t = judge(A, pid, code["cpp"]["source"]); check(f"{pid[4:]} is accepted", r["status"] == "ACCEPTED", f"{r['status']}, verdict after {t:.1f} s, compile {r.get('compileTimeMs')} ms, run {r.get('executionTimeMs')} ms, {r.get('memoryUsageKb')} KB")

for lang in ("java", "python"):
    print(f"### The same 7 in {lang}"); u = user(lang + "ist")
    for pid, code in SOL.items():
        r, t = judge(u, pid, code[lang]["source"], lang); check(f"{pid[4:]} in {lang} is accepted", r["status"] == "ACCEPTED" and r["language"] == lang, f"{r['status']}, verdict after {t:.1f} s, compile {r.get('compileTimeMs')} ms, all tests {r.get('executionTimeMs')} ms, {(r.get('memoryUsageKb') or 0)//1024} MB")
print("### Every other verdict in Java and Python")
JM = lambda b: "import java.util.*;\npublic class Main { public static void main(String[] a) throws Exception { " + b + " } }"
u1, u2 = user("javaverdicts"), user("pyverdicts")
for who, lang, n, code, want in (
  (u1, "java", "wrong answer", JM("System.out.println(-1);"), "WRONG_ANSWER"), (u1, "java", "syntax error", JM("int x"), "COMPILATION_ERROR"), (u1, "java", "class Solution", "class Solution {}", "COMPILATION_ERROR"),
  (u1, "java", "exception", JM("int[] x = {}; x[1] = 1;"), "RUNTIME_ERROR"), (u1, "java", "endless loop", JM("for(;;);"), "TIME_LIMIT_EXCEEDED"), (u1, "java", "endless memory", JM("List<byte[]> l = new ArrayList<>(); for(;;) l.add(new byte[1<<20]);"), "MEMORY_LIMIT_EXCEEDED"),
  (u1, "java", "endless output", JM('for(;;) System.out.println("spam");'), "OUTPUT_LIMIT_EXCEEDED"), (u1, "java", "thread bomb", JM("for(;;) new Thread(() -> { for(;;); }).start();"), "TIME_LIMIT_EXCEEDED"),
  (u2, "python", "wrong answer", "print(-1)", "WRONG_ANSWER"), (u2, "python", "syntax error", "def f(:", "COMPILATION_ERROR"), (u2, "python", "exception", "[][1]", "RUNTIME_ERROR"), (u2, "python", "endless loop", "while True: pass", "TIME_LIMIT_EXCEEDED"),
  (u2, "python", "endless memory", "x=[]\nwhile True: x.append(bytearray(1<<20))", "MEMORY_LIMIT_EXCEEDED"), (u2, "python", "endless output", "while True: print('spam')", "OUTPUT_LIMIT_EXCEEDED"), (u2, "python", "fork bomb", "import os\nwhile True:\n  try: os.fork()\n  except OSError: pass", "TIME_LIMIT_EXCEEDED")):
    r, t = judge(who, CW, code, lang); check(f"{lang}: {n} -> {want}", r["status"] == want, f"{r['status']} after {t:.1f} s")
s, b = submit(BOB, CW, "puts 1", "ruby"); check("An unknown language is refused", s == 400, b)
s, h = call("GET", "/api/view-submissions?problemId=" + CW, u2); check("The history shows the language", s == 200 and {x["language"] for x in h} == {"python"}, len(h))
print("### Every other verdict")
H = "#include <bits/stdc++.h>\n#include <unistd.h>\n#include <sys/socket.h>\n#include <arpa/inet.h>\nusing namespace std;\nint main(){"
C = user("carol"); D = user("dave")
for n, code, want in (
  ("wrong answer", H + 'puts("0");}', "WRONG_ANSWER"), ("syntax error", "int main( {", "COMPILATION_ERROR"), ("Python code", SOL[CW]["python"]["source"], "COMPILATION_ERROR"),
  ("Java code", SOL[CW]["java"]["source"], "COMPILATION_ERROR"), ("crash", H + "int*p=0;*p=1;}", "RUNTIME_ERROR"), ("endless loop", H + "volatile int x=0;for(;;)x++;}", "TIME_LIMIT_EXCEEDED"),
  ("1 GB of memory", H + "vector<char*>v;for(;;){char*p=(char*)malloc(1<<20);memset(p,1,1<<20);v.push_back(p);}}", "MEMORY_LIMIT_EXCEEDED"), ("endless output", H + 'for(;;)puts("spam spam spam spam");}', "OUTPUT_LIMIT_EXCEEDED")):
    r, t = judge(C, CW, code); check(f"{n} -> {want or 'any clean verdict'}", r["status"] == want if want else r["status"] not in ("NO VERDICT", "INTERNAL_ERROR"), f"{r['status']} after {t:.1f} s")
print("### Attacks on the judge")
for i in range(6):
    r, t = judge(D, CW, H + "for(;;)fork();}"); check(f"fork bomb {i+1} gets a verdict", r["status"] == "TIME_LIMIT_EXCEEDED", f"{r['status']} after {t:.1f} s")
r, t = judge(D, CW, H + 'int s=socket(AF_INET,SOCK_STREAM,0);sockaddr_in a{};a.sin_family=AF_INET;a.sin_port=htons(80);inet_pton(AF_INET,"1.1.1.1",&a.sin_addr);puts(connect(s,(sockaddr*)&a,sizeof a)==0?"NET-OPEN":"NET-CLOSED");}'); check("submitted code has no network", "NET-CLOSED" in json.dumps(r["result"]), r["result"].get("userOutput") if r["result"] else "")
r, t = judge(D, CW, H + 'printf("uid=%d w=%d ",getuid(),(int)(fopen("/code/x","w")!=0));fflush(stdout);system("ls /code | tr \'\\n\' \' \'");}'); print("INFO  what submitted code can see:", r["result"].get("userOutput") if r["result"] else r["status"])
r, t = judge(D, CW, SOL[CW]["cpp"]["source"]); check("a normal solution right after the attacks is accepted", r["status"] == "ACCEPTED", f"{t:.1f} s")

print("### Privacy and limits")
s, subs = call("GET", "/api/view-submissions?problemId=" + CW, A); check("History lists own submissions", s == 200 and len(subs) == 1, len(subs)); check("Another user's history does not show them", call("GET", "/api/view-submissions?problemId=" + CW, BOB) == (200, [])); check("Another user cannot read them", call("GET", "/api/view-submission?submissionId=" + subs[0]["id"], BOB)[0] == 404, call("GET", "/api/view-submission?submissionId=" + subs[0]["id"], BOB)[0])
E_ = user("erin"); codes = [submit(E_, CW, H + 'puts("0");}')[0] for _ in range(12)]; check("One user cannot flood the queue", codes[:3] == [202] * 3 and codes[3:].count(429) >= 6, codes)
check("Unknown problem gives 404", submit(BOB, "nope", "int main(){}")[0] == 404); check("Code over 64 KB is refused", submit(BOB, CW, "x" * 70000)[0] == 400)

print("### Live updates")
def stream(tok, pid, code):
    s, b = submit(tok, pid, code); req = urllib.request.Request(B + "/api/submission-events?submissionId=" + b["submissionId"], headers={"Authorization": tok, "Accept": "text/event-stream, application/json"}); seen = []; t0 = time.time()
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=60) as f:
            for line in f:
                if line.startswith(b"data:"):
                    d = json.loads(line[5:]); seen.append(f"{d['status']}@{time.time()-t0:.1f}s")
                    if d["terminal"]: break
    except Exception as e: seen.append(f"{type(e).__name__}@{time.time()-t0:.1f}s")
    return b["submissionId"], seen
_, seen = stream(BOB, "dsa-3sum", SOL["dsa-3sum"]["cpp"]["source"]); check("Status is streamed until the verdict", "ACCEPTED" in seen[-1], seen)
F = user("frank"); sid, seen = stream(F, CW, H + 'for(;;)puts("spam spam spam spam");}'); r, _ = wait(F, sid, 5); check("endless output is reported live, not 15 s late", "OUTPUT_LIMIT_EXCEEDED" in seen[-1] and float(seen[-1].split("@")[1][:-1]) < 6, seen); print("INFO  endless output: stream", seen, "| stored verdict", r["status"], "|", str((r["result"] or {}).get("message"))[:120], "| stderr:", str((r["result"] or {}).get("stderr"))[:120])

print("### 30 users submit at the same moment, 10 in each language")
LG = ["cpp", "java", "python"]
U = [user(f"load{i}") for i in range(30)]; time.sleep(1); t0 = time.time()
def one(i): return judge(U[i], list(SOL)[i % 7], SOL[list(SOL)[i % 7]][LG[i % 3]]["source"], LG[i % 3])
mid = threading.Timer(12, lambda: stats("while judging")); mid.start()
with ThreadPoolExecutor(30) as ex: R = list(ex.map(one, range(30)))
el = time.time() - t0; L = sorted(t for _, t in R); check("All 30 are accepted", all(r["status"] == "ACCEPTED" for r, _ in R), f"done in {el:.0f} s = {30/el*60:.0f} per minute; first {L[0]:.1f} s, median {st.median(L):.1f} s, last {L[-1]:.1f} s"); mid.join()

print("### The judge is killed while work is queued")
V = [user(f"crash{i}") for i in range(10)]; ids = [submit(v, CW, SOL[CW][LG[i % 3]]["source"], LG[i % 3])[1]["submissionId"] for i, v in enumerate(V)]; time.sleep(2)
sh(COMPOSE + "kill judge"); time.sleep(3); alive = call("GET", "/api/health")[0]; more = submit(BOB, CW, SOL[CW]["cpp"]["source"]); sh(COMPOSE + "up -d judge"); t0 = time.time()
R = [wait(v, i, 240)[0]["status"] for v, i in zip(V, ids)]; check("The site keeps accepting code while the judge is down", alive == 200 and more[0] == 202, (alive, more[0]))
check("No submission is lost", all(x == "ACCEPTED" for x in R), f"{R.count('ACCEPTED')}/10 judged within {time.time()-t0:.0f} s of the restart {sorted(set(R))}")

print("### Restart of the whole server")
time.sleep(2); before = call("GET", "/api/leaderboard")[1]; sh(COMPOSE + "down"); t0 = time.time(); u = sh(COMPOSE + "up -d"); up = None
while time.time() - t0 < 240:
    try:
        if call("GET", "/api/health")[0] == 200: up = time.time() - t0; break
    except Exception: pass
    time.sleep(1)
check("The site comes back by itself", up is not None, f"{up:.0f} s" if up else u.stderr[-200:])
after = call("GET", "/api/leaderboard")[1]; key = lambda b: sorted((e["username"], e["problemsSolved"]) for e in b); check("Accounts, sessions and scores survive", key(before) == key(after) and call("GET", "/api/me", A)[0] == 200, f"{len(after)} on the leaderboard, first: {after[0]['username']} with {after[0]['problemsSolved']}")
r, t = judge(BOB, "dsa-sort-colors", SOL["dsa-sort-colors"]["cpp"]["source"]); check("Judging works after the restart", r["status"] == "ACCEPTED", f"{r['status']} after {t:.1f} s")

print("### Admin and backup")
o = sh("bash deploy/make-admin.sh alice"); s, b = call("POST", "/api/signin", body=dict(username="alice", password=PW)); AD = b["token"]; check("make-admin.sh works", call("GET", "/api/view-users", AD)[0] == 200, o.stdout.strip()[:60])
s, d = call("GET", "/api/view-problem?problemId=" + CW, AD); check("An admin sees hidden tests", any(not t["sample"] for t in d["tests"]), f"{len(d['tests'])} tests")
o = sh("bash deploy/backup.sh"); check("backup.sh works", o.returncode == 0, (o.stdout + o.stderr).strip()[-160:])
stats("at the end"); print(f"\nTOTAL {ok} passed, {bad} failed")
