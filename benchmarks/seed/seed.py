"""Seeds the benchmark stack through the real API (stdlib only; runs inside the compose network).

  python seed/seed.py users      -> 1 admin + 200 users via POST /api/signup, tokens in .state/
  python seed/seed.py problems   -> 50 problems x 10 tests via the admin endpoints

Problems come in 5 families with known C++ solutions (programs/solutions/<family>.cpp). Each has
3 small sample tests and 7 larger hidden tests. Everything is generated from a fixed seed, so a
re-seed produces the same data.
"""
import json
import random
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "http://api:3000/api"
STATE = "/bench/.state"
USERS = 200
PASSWORD = "bench-password-123"
FAMILIES = ["array-sum", "array-max", "sort-numbers", "reverse-string", "pair-sums"]
PER_FAMILY = 10
TESTS = 10
SAMPLES = 3

LOREM = (
    "You are given the input described below. Read it from standard input and print the answer to "
    "standard output. Your program is run once per test case; every test has its own input file. "
    "Values fit in a signed 64-bit integer unless stated otherwise. Be careful with the input size "
    "of the hidden tests: an algorithm that is quadratic in n will not finish in time. "
)


def call(method, path, body=None, token=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}")


def signup(username, name):
    status, body = call("POST", "/signup", {"username": username, "name": name, "password": PASSWORD})
    if status == 409:  # already seeded: sign in instead
        status, body = call("POST", "/signin", {"username": username, "password": PASSWORD})
    if status not in (200, 201):
        raise SystemExit(f"signup {username} failed: {status} {body}")
    return body["token"]


def seed_users():
    admin = signup("bench_admin", "Bench Admin")
    names = [(f"bench_user_{i:03d}", f"Bench User {i:03d}") for i in range(1, USERS + 1)]
    with ThreadPoolExecutor(8) as pool:
        tokens = list(pool.map(lambda n: signup(*n), names))
    users = [{"username": u, "token": t} for (u, _), t in zip(names, tokens)]
    with open(f"{STATE}/tokens.json", "w") as f:
        json.dump({"admin": admin, "users": users}, f)
    print(f"users: {len(users)} + admin")


def gen_case(family, rng, size):
    if family in ("array-sum", "array-max", "sort-numbers"):
        xs = [rng.randint(-10**9, 10**9) for _ in range(size)]
        inp = f"{size}\n{' '.join(map(str, xs))}\n"
        if family == "array-sum":
            out = str(sum(xs))
        elif family == "array-max":
            out = str(max(xs))
        else:
            out = " ".join(map(str, sorted(xs)))
        return inp, out
    if family == "reverse-string":
        s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(size))
        return s + "\n", s[::-1]
    pairs = [(rng.randint(-10**12, 10**12), rng.randint(-10**12, 10**12)) for _ in range(size)]
    inp = f"{size}\n" + "".join(f"{a} {b}\n" for a, b in pairs)
    return inp, "\n".join(str(a + b) for a, b in pairs)


def seed_problems():
    tokens = json.load(open(f"{STATE}/tokens.json"))
    admin = tokens["admin"]
    rng = random.Random(20261018)
    problems = []
    for k in range(PER_FAMILY):
        for family in FAMILIES:
            title = f"{family.replace('-', ' ').title()} #{k + 1:02d}"
            description = f"## {title}\n\n" + LOREM * rng.randint(2, 5)
            status, body = call("POST", "/create-problem", {
                "title": title,
                "description": description,
                "timeLimitMs": 2000,
                "memoryLimitMb": 256,
                "difficulty": rng.choice(["EASY", "MEDIUM", "HARD"]),
            }, admin)
            if status != 201:
                raise SystemExit(f"create-problem failed: {status} {body}")
            pid = body["response"]["id"]
            for t in range(TESTS):
                size = rng.randint(3, 8) if t < SAMPLES else rng.randint(500, 2000)
                inp, out = gen_case(family, rng, size)
                status, body = call("POST", "/create-test", {
                    "problemId": pid, "input": inp, "correctOutput": out, "sample": t < SAMPLES,
                }, admin)
                if status not in (200, 201):
                    raise SystemExit(f"create-test failed: {status} {body}")
            problems.append({"id": pid, "title": title, "family": family})
    with open(f"{STATE}/problems.json", "w") as f:
        json.dump(problems, f, indent=1)
    print(f"problems: {len(problems)} x {TESTS} tests")


if __name__ == "__main__":
    {"users": seed_users, "problems": seed_problems}[sys.argv[1]]()
