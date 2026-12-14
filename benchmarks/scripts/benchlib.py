"""Shared client code for the benchmark scenarios (stdlib only, runs inside the compose network).

All timestamps are time.time() in the Docker VM, the same clock as the application logs and
docker events, so client-side and server-side timestamps can be subtracted directly.
"""
import http.client
import json
import math
import os
import statistics
import threading
import time
import urllib.request

BENCH = "/bench"
STATE = f"{BENCH}/.state"
RESULTS = f"{BENCH}/results"
FAMILY_SOLUTION = {
    "array-sum": "array-sum.cpp",
    "array-max": "array-max.cpp",
    "sort-numbers": "sort-numbers.cpp",
    "reverse-string": "reverse-string.cpp",
    "pair-sums": "pair-sums.cpp",
}


def tokens():
    return json.load(open(f"{STATE}/tokens.json"))


def problems():
    return json.load(open(f"{STATE}/problems.json"))


def program(path):
    return open(f"{BENCH}/programs/{path}").read()


def solution_for(problem):
    return program("solutions/" + FAMILY_SOLUTION[problem["family"]])


def request(method, host, path, token=None, body=None, timeout=30):
    """Returns (status, headers, parsed body, t_sent, t_done)."""
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(f"http://{host}:3000/api{path}", data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw, status, headers = resp.read(), resp.status, dict(resp.headers)
    except urllib.error.HTTPError as err:
        raw, status, headers = err.read(), err.code, dict(err.headers)
    t1 = time.time()
    try:
        parsed = json.loads(raw or b"{}")
    except ValueError:
        parsed = {"raw": raw[:200].decode(errors="replace")}
    return status, headers, parsed, t0, t1


def submit(token, problem_id, code, host="api"):
    status, headers, body, t0, t1 = request("POST", host, "/submit-code", token,
                                            {"code": code, "problemId": problem_id})
    return {"status": status, "body": body, "headers": headers, "t_send": t0, "t_accepted": t1,
            "submission_id": body.get("submissionId") if isinstance(body, dict) else None}


def watch(token, submission_id, host="api", deadline_s=1800, on_event=None):
    """Follows GET /api/submission-events until a terminal event, reconnecting the way the web
    client does when a stream ends without one (emitter timeout). Returns the list of events as
    dicts {t, status, terminal, connection} and the number of connections used."""
    events, connection, give_up = [], 0, time.time() + deadline_s
    while time.time() < give_up:
        connection += 1
        conn = http.client.HTTPConnection(host, 3000, timeout=deadline_s)
        try:
            conn.request("GET", f"/api/submission-events?submissionId={submission_id}", headers={
                "Authorization": "Bearer " + token, "Accept": "text/event-stream, application/json"})
            resp = conn.getresponse()
            if resp.status != 200:
                events.append({"t": time.time(), "status": f"HTTP {resp.status}", "terminal": False,
                               "connection": connection, "body": resp.read()[:200].decode(errors="replace")})
                time.sleep(1)
                continue
            data_lines = []
            while True:
                line = resp.readline()  # de-chunks (the stream is Transfer-Encoding: chunked)
                if not line:
                    break  # stream closed by the server
                line = line.decode().rstrip("\r\n")
                if line.startswith("data:"):
                    data_lines.append(line[5:])
                elif line == "" and data_lines:
                    payload = json.loads("\n".join(data_lines))
                    data_lines = []
                    ev = {"t": time.time(), "status": payload["status"], "terminal": payload["terminal"],
                          "connection": connection, "verdict": payload.get("verdict"),
                          "result": payload.get("result"), "compileTimeMs": payload.get("compileTimeMs"),
                          "executionTimeMs": payload.get("executionTimeMs"),
                          "memoryUsageKb": payload.get("memoryUsageKb")}
                    events.append(ev)
                    if on_event:
                        on_event(ev)
            if any(e["terminal"] for e in events):
                return events, connection
        except (OSError, http.client.HTTPException) as err:
            events.append({"t": time.time(), "status": f"error {err!r}", "terminal": False, "connection": connection})
            time.sleep(1)
        finally:
            conn.close()
    return events, connection


def pct(values, p):
    """Nearest-rank percentile (same definition for every table in RESULTS.md)."""
    if not values:
        return None
    ordered = sorted(values)
    k = max(0, min(len(ordered) - 1, math.ceil(p / 100.0 * len(ordered)) - 1))
    return ordered[k]


def summary(values):
    if not values:
        return {"n": 0}
    return {"n": len(values), "min": min(values), "p50": pct(values, 50), "p95": pct(values, 95),
            "p99": pct(values, 99), "max": max(values), "mean": statistics.fmean(values)}


def save(name, obj):
    os.makedirs(os.path.dirname(f"{RESULTS}/{name}"), exist_ok=True)
    with open(f"{RESULTS}/{name}", "w") as f:
        json.dump(obj, f, indent=1, default=str)


def parallel(fn, items, workers):
    """Runs fn over items on `workers` threads; returns results in input order."""
    results = [None] * len(items)
    lock = threading.Lock()
    idx = iter(range(len(items)))

    def worker():
        while True:
            with lock:
                i = next(idx, None)
            if i is None:
                return
            results[i] = fn(items[i])

    threads = [threading.Thread(target=worker) for _ in range(min(workers, len(items)))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results
