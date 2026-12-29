import sys; sys.path.insert(0, ".e2e")
from common import *
import common
stop = False; log = []
def poll():
    while not stop:
        t = time.time()
        try: s = call("GET", "/api/health")[0]
        except Exception: s = 0
        try: f = call("GET", "/", raw=True)[0]
        except Exception: f = 0
        log.append((t, s, f)); time.sleep(.5)
T = user("deployer"); th = threading.Thread(target=poll); th.start(); sub = submit(T, CW, "import time\nwhile True: pass", "python")[1]; sh("echo ' ' >> README.md; echo '// v2' >> client/src/main.tsx; echo '# v2' >> api/src/main/resources/application.yml"); o = sh("bash deploy/deploy.sh --no-pull"); time.sleep(5); stop = True; th.join()
def gap(i): b = [x[0] for x in log if x[i] != 200]; return (b[-1] - b[0] + .5) if b else 0
check("An update succeeds", o.returncode == 0, o.stderr[-200:] if o.returncode else ""); print(f"   downtime during an update: API {gap(1):.0f} s, pages {gap(2):.0f} s"); r, _ = wait(T, sub["submissionId"], 60); check("A submission running during the update still gets its verdict", r["status"] == "TIME_LIMIT_EXCEEDED", r["status"])
print(sh("docker system df").stdout); print(f"REDEPLOY TOTAL {common.ok} passed, {common.bad} failed")
