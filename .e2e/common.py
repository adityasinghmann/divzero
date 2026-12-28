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
        n, m, c = l.split("|"); v = m.split("/")[0].strip(); x = float(v[:-3]) * {"GiB": 1024, "MiB": 1, "KiB": 1/1024}.get(v[-3:], 0); total += x; row.append(f"{n.split('-')[-2] if '-' in n else n} {x:.0f}")
    print(f"MEMORY {label}: {total:.0f} MiB in containers ({', '.join(row)}); host used {sh('free -m').stdout.splitlines()[1].split()[2]} MiB", flush=True)

