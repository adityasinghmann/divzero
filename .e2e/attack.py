import sys; sys.path.insert(0, ".e2e")
from common import *
import common
def psql(q): return sh(COMPOSE + "exec -T postgres psql -U divzero -d divzero -At -c " + json.dumps(q).replace("$", "\\$"))
def apimem(): return sh("docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' | grep api").stdout.strip()
def timed(f): t = time.time(); r = f(); return r, time.time() - t
print("### Sign-in and sign-up abuse")
A = user("victim")
with ThreadPoolExecutor(20) as ex: codes = [x[0] for x in ex.map(lambda i: call("POST", "/api/signin", body=dict(username="victim", password=f"guess-number-{i}")), range(120))]
check("Guessing one password 120 times is slowed down", 429 in codes, {c: codes.count(c) for c in set(codes)})
with ThreadPoolExecutor(20) as ex: codes = [x[0] for x in ex.map(lambda i: call("POST", "/api/signup", body=dict(username=f"flood{i}", name="f", password=PW)), range(120))]
check("Creating 120 accounts from one address is slowed down", 429 in codes, {c: codes.count(c) for c in set(codes)})
K = sh(COMPOSE + "exec -T redis sh -c 'redis-cli -a \"$REDIS_PASSWORD\" --no-auth-warning --scan --pattern \"ratelimit:signup:*\"'").stdout.split(); caddy = sh("docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' divzero-caddy-1").stdout.strip(); check("The limit is on the visitor's address, not Caddy's", K and all(caddy not in k for k in K), (K[:2], "caddy", caddy))
def spoof(i):
    q = urllib.request.Request(B + "/api/signin", method="POST", data=json.dumps(dict(username="victim", password=f"no-{i}")).encode(), headers={"Content-Type": "application/json", "X-Forwarded-For": f"8.8.{i}.1"})
    try: return urllib.request.urlopen(q, context=CTX).status
    except urllib.error.HTTPError as e: return e.code
codes = [spoof(i) for i in range(30)]; check("Pretending to be other addresses does not get around it", 429 in codes, {c: codes.count(c) for c in set(codes)})
sh(COMPOSE + "exec -T redis sh -c 'redis-cli -a \"$REDIS_PASSWORD\" --no-auth-warning --scan --pattern \"ratelimit:*\" | xargs -r redis-cli -a \"$REDIS_PASSWORD\" --no-auth-warning del'")
with ThreadPoolExecutor(20) as ex: codes = [x[0] for x in ex.map(lambda i: call("POST", "/api/signup", body=dict(username="samename", name="f", password=PW)), range(5))]
check("The same name at the same moment gives one account", codes.count(201) == 1 and set(codes) <= {201, 409, 429}, codes)
print("### Oversized and malformed requests")
def big(path, mb):
    try: return call("POST", path, body=dict(username="victim", password="x" * (mb << 20)))[0]
    except Exception as e: return type(e).__name__
m = apimem(); r = [big("/api/signin", n) for n in (1, 15, 60)]; check("A huge sign-in request is refused early", all(x in (413, 400, "URLError", "ConnectionResetError", "BrokenPipeError") for x in r) and r[2] != 401, (r, m, apimem()))
for n, b in (("array", []), ("null", None), ("nested", {"username": {"a": 1}, "password": 1}), ("no fields", {})):
    s, x = call("POST", "/api/signin", body=b if b is not None else {}); check(f"Malformed sign-in ({n}) gives 400", s == 400, s)
req = urllib.request.Request(B + "/api/signin", method="POST", data=b"{not json", headers={"Content-Type": "application/json"})
try: s = urllib.request.urlopen(req, context=CTX).status
except urllib.error.HTTPError as e: s = e.code
check("Broken JSON gives 400", s == 400, s)
print("### Injection and tokens")
for q in ("' OR '1'='1", "x'; DROP TABLE \"User\"; --", "../../etc/passwd", "%00", "a" * 5000):
    s, b = call("GET", "/api/view-problem?problemId=" + urllib.parse.quote(q), A); check(f"problemId {q[:24]!r} is harmless", s in (400, 404, 414, 431), s)
import base64
b64 = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode(); me = call("GET", "/api/me", A)[1]
check("An unsigned token (alg none) is refused", call("GET", "/api/me", b64(dict(alg="none", typ="JWT")) + "." + b64(dict(sub=me.get("id"), id=me.get("id"), exp=9999999999)) + ".")[0] == 401)
h, p, sig = A.split("."); check("A token with a changed user is refused", call("GET", "/api/me", h + "." + b64(dict(sub="someone", exp=9999999999)) + "." + sig)[0] == 401)
req = urllib.request.Request(B + "/api/view-problems", headers={"Origin": "https://evil.example", "Authorization": A})
try: x = urllib.request.urlopen(req, context=CTX); check("Other websites cannot read the API", x.headers.get("Access-Control-Allow-Origin") is None, x.headers.get("Access-Control-Allow-Origin"))
except urllib.error.HTTPError as e: check("Other websites cannot read the API", e.code == 403, e.code)
print("### Cheating the judge")
H = "#include <bits/stdc++.h>\n#include <unistd.h>\n#include <fcntl.h>\n#include <sys/stat.h>\nusing namespace std;\n"; D = user("cheater")
r, t = judge(D, CW, H + r'''int main(){ string fake="RESULT 0 1000\n3\n0\n49\n"; for(int p=1;p<40;p++) for(int f=1;f<12;f++){ string n="/proc/"+to_string(p)+"/fd/"+to_string(f); int d=open(n.c_str(),O_WRONLY); if(d>=0&&p!=getpid()){ write(d,fake.data(),fake.size()); } } sleep(1); }'''); check("Forged results do not get a wrong program accepted", r["status"] not in ("ACCEPTED", "NO VERDICT"), r["status"])
r, t = judge(D, CW, H + r'''int main(){ for(char**e=environ;*e;e++) cout<<*e<<"\n"; ifstream c("/proc/1/cmdline"); string s((istreambuf_iterator<char>(c)),{}); cout<<s<<endl; ifstream m("/proc/mounts"); string l; while(getline(m,l)) if(l.find("/code")!=string::npos) cout<<l<<"\n"; }'''); o = json.dumps(r["result"]); check("No secrets in the sandbox's environment", r["status"] == "WRONG_ANSWER" and not any(x in o.upper() for x in ("PASSWORD", "SECRET", "JWT")), (r["result"] or {}).get("userOutput", "")[:300])
r, t = judge(D, CW, H + r'''int main(){ const char* w[]={"/code/main","/code/supervisor.sh","/code/input_1.txt","/etc/passwd"}; int n=0; for(auto f:w){ int d=open(f,O_WRONLY); if(d>=0) n++; if(unlink(f)==0) n++; if(chmod(f,0777)==0) n++; } cout<<"changed="<<n; }''' .replace("#include <fcntl.h>", "#include <fcntl.h>\n#include <sys/stat.h>")); check("A program cannot change the judge's files", "changed=0" in json.dumps(r["result"]), (r["result"] or {}).get("userOutput", r["status"]))
for n, c, l in (("reads /etc/shadow at compile time", '#include "/etc/shadow"\nint main(){}', "cpp"), ("includes an endless file", '#include "/dev/zero"\nint main(){}', "cpp"), ("2 GB program file", "char a[2000000000]={1};\nint main(){return a[5];}", "cpp"),
                ("template explosion", "template<int A,int B> struct X{ static const long v=X<A-1,B*2>::v+X<A-1,B*2+1>::v; }; template<int B> struct X<0,B>{ static const long v=B; }; int main(){ return X<27,0>::v; }", "cpp"),
                ("very slow compile", "#include <bits/stdc++.h>\nconstexpr long f(long n){ long s=0; for(long i=0;i<n;i++) s+=i%7; return s; }\n" + "\n".join(f"template<int N> struct S{i}{{ static constexpr long v=f(8000000+N); }}; constexpr long x{i}=S{i}<{i}>::v;" for i in range(300)) + "\nint main(){ return x0; }", "cpp")):
    r, t = judge(D, CW, c, l); check(f"C++ that {n}" if "reads" in n or "includes" in n else f"C++ with a {n}", r["status"] in ("COMPILATION_ERROR",) and t < 45, f"{r['status']} after {t:.1f} s: {str((r['result'] or {}).get('errorDetails'))[:90]!r}"); time.sleep(6)
print("disk used by workspaces now:", sh("sudo du -sh /var/lib/divzero-workspaces").stdout.strip())
print("### Unusual but valid code"); o = sh("bash deploy/make-admin.sh victim"); AD = call("POST", "/api/signin", body=dict(username="victim", password=PW))[1].get("token", A)
s, b = call("POST", "/api/create-problem", AD, dict(title="Echo <b>bold</b> <script>alert(1)</script>", description="Print the line.")); check("An admin can create a problem", s in (200, 201), (s, str(b)[:150]))
pid = b.get("id") or (b.get("problem") or {}).get("id") or b.get("problemId") if isinstance(b, dict) else None
if not pid: pid = next((p["id"] for p in call("GET", "/api/view-problems", AD)[1] if p["title"].startswith("Echo")), None)
text = "नमस्ते दुनिया 🙂 ñ"; s, b = call("POST", "/api/create-test", AD, dict(problemId=pid, input=text, correctOutput=text, sample=True)); check("and add a test in Hindi with an emoji", s in (200, 201), s); U = user("unicode")
for l, c in (("cpp", H + "int main(){ string s; getline(cin,s); cout<<s<<endl; }"), ("python", "print(input())"), ("java", "import java.util.*;\npublic class Main { public static void main(String[] a){ System.out.println(new Scanner(System.in).nextLine()); } }"), ("java", "import java.io.*;\npublic class Main { public static void main(String[] a) throws IOException { System.out.println(new BufferedReader(new InputStreamReader(System.in)).readLine()); } }"),
             ("python", "# टिप्पणी\nनाम = input()\nprint(नाम)"), ("java", "public class Main { /* टिप्पणी */ public static void main(String[] a){ System.out.println(\"" + text + "\"); } }"), ("cpp", "\ufeff" + H + "int main(){ string s; getline(cin,s); cout<<s; }"), ("python", "\ufeffprint(input())"), ("java", "\ufeffpublic class Main { public static void main(String[] a){ System.out.println(new java.util.Scanner(System.in).nextLine()); } }"), ("python", "x = input()\r\nif x:\r\n    print(x)\r\n")):
    r, t = judge(U, pid, c, l); check(f"{l}: {c[:34]!r}... handles any text", r["status"] == "ACCEPTED", (r["status"], str(r["result"])[:260]) if r["status"] != "ACCEPTED" else ""); time.sleep(5)
print("### Fairness"); F1, F2 = user("hog"), user("patient"); [submit(F1, CW, "while True: pass", "python") for _ in range(10)]; time.sleep(1); r, t = judge(F2, CW, SOL[CW]["cpp"]["source"]); check("One user's endless loops do not hold up others", r["status"] == "ACCEPTED" and t < 20, f"{t:.0f} s"); print(f"INFO  one user queues 10 endless loops; another user's correct answer then takes {t:.0f} s ({r['status']})")
print("### Much data"); uid = call("GET", "/api/me", F2)[1]["id"]
q = psql(f"""INSERT INTO "Submission" SELECT * FROM (SELECT 1) x WHERE false""" ); cols = psql("""select string_agg('"'||column_name||'"', ',' order by ordinal_position) from information_schema.columns where table_name='Submission'""").stdout.strip()
sel = ",".join({'"id"': "'bulk'||g", '"judgeLogs"': "repeat('log line ', 10000)", '"code"': "repeat('x', 60000)"}.get(c, "s." + c) for c in cols.split(",")); z = psql(f"""INSERT INTO "Submission" ({cols}) SELECT {sel} FROM (SELECT * FROM "Submission" WHERE "userId"='{uid}' LIMIT 1) s, generate_series(1,3000) g"""); print("   ", z.stdout.strip() or z.stderr[-300:])
(r, t) = timed(lambda: call("GET", "/api/view-submissions?problemId=" + CW, F2)); print("   one history request:", r[0], f"{t:.2f} s,", len(r[1]) if isinstance(r[1], list) else r[1], "rows")
with ThreadPoolExecutor(10) as ex: X = list(ex.map(lambda i: timed(lambda: call("GET", "/api/view-submissions?problemId=" + CW, F2)[0]), range(200)))
check("A long history stays fast and does not exhaust memory", all(x[0] == 200 for x in X) and max(x[1] for x in X) < 2, f"statuses {sorted({x[0] for x in X})}, slowest {max(x[1] for x in X):.1f} s, {apimem()}")
z = psql("""INSERT INTO "User" ("id","name","username","password") SELECT 'bulk'||g, 'Bulk User '||g, 'bulkuser'||g, 'x' FROM generate_series(1,20000) g"""); sh(COMPOSE + "exec -T redis sh -c 'redis-cli -a \"$REDIS_PASSWORD\" --no-auth-warning flushall'")
(r, t) = timed(lambda: call("GET", "/api/leaderboard", raw=True)); (r2, t2) = timed(lambda: call("GET", "/api/leaderboard", raw=True)); check("The leaderboard stays small with 20000 users", len(r[1]) < 300_000 and t < 2, f"{len(r[1])/1e6:.2f} MB, {t:.2f} s, cached {t2:.2f} s")
check("The API is healthy after all of this", call("GET", "/api/health")[0] == 200, apimem()); print(f"ATTACK TOTAL {common.ok} passed, {common.bad} failed")
