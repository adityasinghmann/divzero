import sys; sys.path.insert(0, ".e2e")
from common import *
import common, random
random.seed(7); A = user("fuzzer"); sh("bash deploy/make-admin.sh fuzzer"); AD = call("POST", "/api/signin", body=dict(username="fuzzer", password=PW))[1]["token"]; N = user("plain")
print("### Unusual accounts")
for n, pw in (("Hindi password", "पासवर्डबहुतलंबाहैभाई"*2), ("emoji password", "🔐"*20), ("72 letters", "x"*72), ("73 letters", "x"*73), ("spaces", "        a")):
    u = "pw" + str(abs(hash(n)) % 99999); s, b = call("POST", "/api/signup", body=dict(username=u, name="N", password=pw)); s2 = call("POST", "/api/signin", body=dict(username=u, password=pw))[0] if s == 201 else None; check(f"Sign up with {n}: accepted and usable, or a clear refusal", (s == 201 and s2 == 200) or s == 400, (s, s2, "" if s == 201 else str(b)[:120]))
for n, nm in (("NUL", "a\u0000b"), ("lone surrogate", "a\ud800b"), ("right-to-left", "\u202eevil"), ("zero width", "\u200b"), ("newline", "a\nb"), ("4-byte", "𝕏"*30)): s, b = call("POST", "/api/signup", body=dict(username="nm" + str(abs(hash(n)) % 99999), name=nm, password=PW)); check(f"Display name with {n} does not break the server", s in (201, 400), (s, str(b)[:100] if s != 201 else ""))
s1 = call("POST", "/api/signup", body=dict(username="Plain", name="Not plain", password=PW))[0]; check("Nobody can register an existing name in other capitals", s1 == 409, s1)
s, b = call("POST", "/api/signin", body=dict(username="a\u0000b", password=PW)); check("NUL in the sign-in name", s in (400, 401), (s, b))
print("### 3000 random requests"); V = [None, True, 0, -1, 1e308, 2**63, "", " ", "x", "\u0000", "' OR 1=1", "𝕏", "x"*300, [], {}, [1], {"a": {"b": []}}, "dsa-3sum", "cpp", "../../x", "NaN", "\ud800"]
EP = [("POST", "/api/signup", ("username", "name", "password")), ("POST", "/api/signin", ("username", "password")), ("POST", "/api/submit-code", ("code", "problemId", "language")), ("POST", "/api/create-problem", ("title", "description", "timeLimitMs", "memoryLimitMb", "difficulty")), ("POST", "/api/create-test", ("problemId", "input", "correctOutput", "sample"))]
GE = ["/api/view-problem?problemId=", "/api/view-submissions?problemId=", "/api/view-submission?submissionId=", "/api/submission-events?submissionId=", "/api/view-problems?x=", "/api/leaderboard?limit=", "/api/view-users?x=", "/api/me?x="]
seen = {}; errs = []
def one(i):
    r = random.Random(i); tok = r.choice([AD, N, None])
    try:
        if r.random() < .6: m, p, f = r.choice(EP); b = {k: r.choice(V) for k in f if r.random() < .9}; b = b if r.random() < .95 else r.choice(V); s, x = call(m, p, tok, b); d = (m, p, str(b)[:200])
        else: p = r.choice(GE) + urllib.parse.quote(str(r.choice(V)).encode("utf-8", "surrogatepass")); m = r.choice(["GET"] * 6 + ["PUT", "DELETE", "PATCH", "HEAD"]); s, x = call(m, p, tok); d = (m, p)
    except Exception as e: s, x, d = type(e).__name__, str(e), (m, p)
    seen[s] = seen.get(s, 0) + 1
    if not isinstance(s, int) or s >= 500: errs.append((s, d, str(x)[:120]))
with ThreadPoolExecutor(12) as ex: list(ex.map(one, range(3000)))
check("No random request causes a server error", not errs, seen); [print("    ", e) for e in list({(str(e[0]), e[1][0], e[1][1].split("?")[0], e[1][-1][:150]): e for e in errs}.values())[:14]]
print("### Paths and headers")
def rawreq(data, tls=True, port=443):
    q = socket.create_connection(("127.0.0.1", port), 10); q = CTX.wrap_socket(q, server_hostname="localhost") if tls else q; q.settimeout(15); q.sendall(data); o = b""
    try:
        while len(o) < 4000:
            z = q.recv(4000)
            if not z: break
            o += z
            if b"\r\n\r\n" in o: break
    except Exception as e: o += type(e).__name__.encode()
    return o
for p in ("/api/../actuator/env", "/api/%2e%2e/actuator/env", "//actuator/env", "/api/..;/actuator/env", "/actuator;/env", "/api/;/../actuator/health", "/%61ctuator/env", "/.env", "/.git/config", "/api/.env", "/api/v3/api-docs", "/api/swagger-ui.html", "/server-status"):
    o = rawreq(f"GET {p} HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n".encode()); code = o.split(b" ")[1].decode() if b" " in o else o; leak = any(w in o for w in (b"propertySources", b"systemProperties", b"[core]", b"JWT_SECRET", b'"_links"')); check(f"{p} gives nothing away", not leak, code)
o = rawreq(b"POST /api/signin HTTP/1.1\r\nHost: localhost\r\nContent-Length: 5\r\nTransfer-Encoding: chunked\r\n\r\n0\r\n\r\nGET /api/view-users HTTP/1.1\r\nHost: localhost\r\n\r\n"); check("Request smuggling is refused", b" 200 " not in o.split(b"\r\n")[0], o.split(b"\r\n")[0]); o = rawreq(b"GET / HTTP/1.1\r\nHost: evil.example\r\nConnection: close\r\n\r\n"); check("A foreign Host header does not reach the site", not (b" 200 " in o.split(b"\r\n")[0] and b'id="root"' in o), o.split(b"\r\n")[0])
o = rawreq(b"GET /api/me HTTP/1.1\r\nHost: localhost\r\nX-Big: " + b"a" * 60000 + b"\r\nConnection: close\r\n\r\n"); check("Huge headers are refused", o.split(b" ")[1] in (b"400", b"431", b"401"), o.split(b"\r\n")[0])
for v in ("-tls1", "-tls1_1"): o = sh(f"echo | timeout 8 openssl s_client -connect localhost:443 -servername localhost {v} -cipher 'ALL:@SECLEVEL=0' 2>&1 | grep -E 'Cipher is|alert|no protocols'").stdout; check(f"Old encryption {v[1:]} is refused", "Cipher is (NONE)" in o or "alert" in o or "no protocols" in o, o.strip()[:80])
s, b, h = call("GET", "/", raw=True); H = {k.lower(): v for k, v in h.items()}; print("   headers:", {k: H.get(k) for k in ("strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options", "referrer-policy", "server", "cache-control")}); check("Other sites cannot put this one in a frame", "frame-ancestors" in H.get("content-security-policy", "") or "x-frame-options" in H); check("A content security policy is set", "content-security-policy" in H); check("index.html is always checked for a new version", "no-cache" in (H.get("cache-control") or "") , H.get("cache-control"))
print("### Slow and many connections"); S = []
for i in range(400):
    try: q = socket.create_connection(("127.0.0.1", 443), 5); q = CTX.wrap_socket(q, server_hostname="localhost"); q.sendall(b"POST /api/signin HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: 10000\r\n\r\n{"); S.append(q)
    except Exception as e: print("   stopped at", i, e); break
time.sleep(3); L = [];
for _ in range(20):
    t = time.time()
    try: s = call("GET", "/api/view-problems", N)[0]
    except Exception as e: s = type(e).__name__
    L.append((s, time.time() - t))
check(f"{len(S)} deliberately slow connections do not stop the site", all(x[0] == 200 for x in L) and max(x[1] for x in L) < 2, f"slowest answer {max(x[1] for x in L):.2f} s"); [q.close() for q in S]
Q = [submit(user(f"st{i}"), CW, "while True: pass", "python") for i in range(3)]; U = [user(f"sse{i}") for i in range(25)]; ids = [submit(u, CW, "import time\nwhile True: pass", "python")[1]["submissionId"] for u in U]; O = []
def hold(k):
    q = urllib.request.Request(B + "/api/submission-events?submissionId=" + ids[k % 25], headers={"Authorization": U[k % 25], "Accept": "text/event-stream, application/json"})
    try: O.append(urllib.request.urlopen(q, context=CTX, timeout=90))
    except urllib.error.HTTPError as e: O.append(e.code)
    except Exception as e: O.append(type(e).__name__)
with ThreadPoolExecutor(50) as ex: list(ex.map(hold, range(400)))
op = sum(not isinstance(x, (int, str)) for x in O); L = []
for _ in range(20): t = time.time(); s = call("GET", "/api/view-problems", N)[0]; L.append((s, time.time() - t))
check(f"With {op} live streams open the site stays quick", all(x[0] == 200 for x in L) and max(x[1] for x in L) < 2, f"slowest {max(x[1] for x in L):.2f} s; refused {[x for x in O if isinstance(x, (int, str))][:3]}")
check("The API is healthy after all of this", call("GET", "/api/health")[0] == 200, sh("docker inspect -f '{{.Name}} {{.RestartCount}}' divzero-api-1").stdout.strip()); print(f"FUZZ TOTAL {common.ok} passed, {common.bad} failed")
