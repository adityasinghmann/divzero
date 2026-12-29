# DIV/ZERO

A minimal competitive programming platform. Submit C++, Java or Python code, get a verdict. No bloat.

---

## Stack

- **Backend** - Java 17, Spring Boot 4.1, Spring Security, Spring Data JPA, Flyway, PostgreSQL, Kafka, Redis
- **Frontend** - React + Vite, Tailwind CSS, Monaco Editor, React Router

---

## Structure

```text
DivZero/
+-- api/        # Spring Boot HTTP server
+-- client/     # React frontend
+-- problem-bank/ # The built-in problems and their animated solutions
+-- deploy/     # Production Caddyfile and server scripts (see DEPLOYMENT.md)
+-- benchmarks/ # Load, latency and reliability benchmarks (see benchmarks/RESULTS-CLOUD.md)
```

---

## Running It Locally

**1. Infrastructure**

PostgreSQL, Kafka and Redis are all required. The quickest way to get them is:

```bash
docker compose up -d postgres kafka redis
```

**2. API**

`JWT_SECRET` is mandatory and has no default - the API refuses to start without one of at
least 32 characters. Every other variable has a default (see
[Environment variables](api/README.md#environment-variables)).

```bash
cd api
JWT_SECRET=replace-with-a-random-32-plus-char-value mvn spring-boot:run
```

Runs on `http://localhost:3000`. Flyway applies migrations at startup.

**3. Client**

```bash
cd client
cp .env.example .env     # sets VITE_API_BASE
npm ci
npm run dev
```

Runs on `http://localhost:5173`.

---

## Docker Compose

From the repository root:

```bash
docker compose up --build
```

This starts PostgreSQL, Kafka, Redis, the public Spring Boot API (port 3000), a separate judge
worker built from the same image, and the React client served by nginx (port 5173). Only the
judge mounts the Docker socket; the API runs with `JUDGE_WORKER_ENABLED=false` and never
executes submissions.

The `JWT_SECRET` in `docker-compose.yml` is an obvious placeholder for local development only
and must be overridden in any real deployment.

`VITE_API_BASE` is passed to the client image as a **build argument**, not a runtime
environment variable. Vite inlines `import.meta.env.*` into the bundle when it builds, so
setting the variable on the running container has no effect - the value is already compiled
into the JavaScript. It must match the origin allowed by the API's `FRONTEND_URL`, or the
browser's requests will fail CORS.

---

## Deploying

A free, single-VM production setup (Oracle Cloud Always Free + Caddy + automatic HTTPS) is
described step by step in [DEPLOYMENT.md](DEPLOYMENT.md). It uses `docker-compose.prod.yml` and
the scripts in `deploy/`.

---

## API Endpoints

**16 routes**, all under `/api`. Auth is a JWT in the `Authorization` header; a `Bearer `
prefix is accepted but not required.

| Method | Route | Auth | Description |
| --- | --- | --- | --- |
| POST | `/api/signup` | Public | Register; 409 if the username is taken |
| POST | `/api/signin` | Public | Log in, returns a JWT; 401 on bad credentials |
| GET | `/api/health` | Public | Health check |
| GET | `/api/leaderboard` | Public | Global ranking, top 100 |
| GET | `/api/view-leaderboard` | User | Alias of the above, but **not** in the public list |
| GET | `/api/view-problems` | User | List all problems |
| GET | `/api/view-problem?problemId=` | User | One problem plus its test cases (samples only unless admin) |
| GET | `/api/view-tests?problemId=` | User | Test cases for a problem (samples only unless admin) |
| POST | `/api/submit-code` | User | Queue code for judging (`code`, `problemId`, and `language`: `cpp` by default, `java` or `python`); `202 Accepted` with the `submissionId` |
| GET | `/api/view-submission?submissionId=` | User | Persisted status of one of the caller's submissions |
| GET | `/api/submission-events?submissionId=` | User | Server-sent events for one of the caller's submissions |
| GET | `/api/view-submissions?problemId=` | User | The caller's own submissions |
| POST | `/api/create-problem` | Admin | Create a problem |
| POST | `/api/create-test` | Admin | Add a test case |
| GET | `/api/view-users` | Admin | List users |
| GET | `/api/me` | User | The caller's own profile and role |

Authorization is enforced by the Spring Security filter chain (`anyRequest().authenticated()`)
and by `@PreAuthorize("hasRole('ADMIN')")` on the three admin routes. Unauthenticated requests
get a JSON 401, forbidden ones a JSON 403 - never an HTML error page.

Two identity rules worth stating explicitly:

- `POST /api/submit-code` takes **no** `userId`. The submission is always attributed to the
  authenticated principal.
- `GET /api/view-submissions` ignores any `userId` query parameter and always returns the
  caller's own submissions.
- `GET /api/view-submission` and `GET /api/submission-events` answer only the submission's
  owner. Another user's submission id gets the same `404` as a non-existent one, so ids cannot be
  probed.

---

## Architecture

### Kafka pipeline

| | |
| --- | --- |
| **Topics** | `divzero.submission.created`, `divzero.submission.completed` |
| **Dead-letter topics** | `divzero.submission.created.DLT`, `divzero.submission.completed.DLT` |
| **Partitions / replicas** | 3 / 1 (created at startup by `KafkaConfig`) |
| **Retry before DLT** | 3 attempts, 2000 ms fixed backoff |

Consumer groups:

| Listener | Group ID | Delivery |
| --- | --- | --- |
| `JudgeWorker` | `divzero-judge-workers` (shared) | Each submission is judged by exactly one instance |
| `SubmissionCompletedListener` | `divzero-submission-completion-<random UUID>` (per instance) | Every instance sees every completion event |
| `SubmissionDeadLetterListener` | `divzero-dead-letter-handler` (shared) | A DLT message is handled once |

The completion group ID is made unique per process at startup by
`CompletionGroupIdEnvironmentPostProcessor`. This is deliberate. A client's SSE stream is held
by whichever API instance it connected to; with a shared group, a completion event delivered to
instance B would never reach a stream held by instance A. Broadcasting the topic to every
instance fixes that without any extra infrastructure.

**The idempotency guard.** Because every instance consumes every completion event,
`SubmissionServiceImpl.handleSubmissionCompleted` runs N times for N instances, and Kafka
redelivery can repeat it again. The method is intentionally idempotent: a terminal-status check
is the very first thing it does, ahead of any database write or cache eviction, and returns
early on a duplicate. It still announces the status change on that path, because the instance
seeing the duplicate may be the one holding the client's stream; the announcement only triggers
a read of the committed row and has no side effects of its own.

The completion listener uses `auto.offset.reset=latest`, so a starting instance does not replay
the topic's history. That is safe because the completion topic is a notification, not the
record: the judge persists every verdict itself, in its own transaction, before it publishes the
event, so the listener's database write is only an idempotent re-confirmation. An instance that
was down when an event was sent holds no stream that could miss it, and streams opened later read
the verdict from PostgreSQL.

### Redis cache layer

| Cache | Key | TTL | Invalidated by |
| --- | --- | --- | --- |
| `problemList` | `'all'` | 300 s | Creating a problem |
| `problemDetails` | problem ID (all tests, admins), problem ID + `:samples` (everyone else) | 300 s | Adding a test case to that problem |
| `leaderboard` | `'global'` | 120 s | A user's **first** accepted submission for a problem |

Leaderboard eviction is deliberately narrow. A non-accepted verdict cannot change the
standings, and neither can re-solving an already-solved problem, so neither evicts - otherwise
the 120 s TTL would never survive any real submission load. The "already solved?" probe runs
*before* the new terminal status is written, because Hibernate flushes pending changes ahead of
a query against the same table and the row being written would otherwise match the probe
itself.

A cache hit is served without opening a transaction or taking a database connection. Non-admins
read a separate entry that never contained the hidden tests, so those are neither transferred nor
filtered on every page view.

Cache errors are logged and swallowed (`LoggingCacheErrorHandler`), so Redis being down
degrades reads rather than failing them.

Redis also backs the submission rate limiter: a fixed-window counter at
`ratelimit:submit:<userId>:<epochSecond / windowSeconds>`, defaulting to 10 submissions per
60 s, answering 429 with a `Retry-After` header. It **fails open** - if Redis is unavailable
the request is allowed and a warning is logged, on the grounds that judging availability
matters more than perfect throttling. A user may also have at most 3 submissions waiting or
running at once, so one person's endless loops cannot hold up everyone else's queue.

Sign-in and sign-up use the same counters, keyed by the browser's address (Caddy passes it in
`X-Forwarded-For`). The tight limit is one username from one address, 10 tries a minute. It is not
per username alone, or anyone could lock another person out. The per-address limits (100 sign-ins,
30 sign-ups) are loose because a whole campus can share one address.

---

## How Judging Works

A submission is persisted as `QUEUED` together with its `SubmissionCreated` event (a transactional
outbox), and the outbox relay publishes the event to Kafka. The worker marks it `RUNNING`,
compiles and runs it, persists the verdict, then publishes `SubmissionCompleted` to tell every API
instance. The client follows it over server-sent events; see
[Submission lifecycle and live updates](#submission-lifecycle-and-live-updates).

The worker writes the source to a per-submission workspace and starts two containers of the
language's image: one compiles, the other is the execution sandbox, which comes up while the compiler is running. Every
test of the submission then runs in that one sandbox, driven by a small supervisor script
(`api/src/main/resources/judge/supervisor.sh`) over the container's stdin and stdout. Between tests
the supervisor kills every process the program left behind and empties `/tmp`, so tests cannot
influence each other. The clock starts when the sandbox is up and waiting, so container start-up is
never counted against a time limit. The sandbox is removed after the verdict has been returned.

Each container is started with:

`--rm --init --network none --memory <limit> --cpus <limit> --pids-limit 64
--security-opt no-new-privileges --user 65534:65534 --read-only
--tmpfs /tmp:rw,noexec,nosuid,size=<bytes>` and the workspace bind-mounted at `/code`, read-only
for the submitted program. (Were it writable, a program could plant a symlink where the judge later
writes the next test's input.) Container names are unique per attempt, so two attempts at the same
submission cannot collide.

`--init` is load-bearing, not decoration: without an init process the shell execs `timeout` into
PID 1, where the SIGTERM it sends to the submitted program has no effect and the in-container
time limit silently never fires.

Time and memory limits are **per problem** (`timeLimitMs`, `memoryLimitMb` on the `Problem`
table), read by the worker at judge time. The `app.judge.*` values are used only as fallbacks
when a problem row has no value. Compilation always uses the global `JUDGE_MEMORY` budget rather
than the problem's execution limit, because a compiler needs far more headroom than a submitted
program and a low per-problem limit would otherwise turn every submission into a compile failure.

Everything that differs between the languages is in `Toolchain`:

| | C++ | Java | Python |
|---|---|---|---|
| Image | `frolvlad/alpine-gxx` | `eclipse-temurin:21-jdk-alpine` | `python:3.13-alpine` |
| Compilation Error | from `g++` | from `javac`, or no class `Main` | syntax errors only |
| Time limit | the problem's | 2 times | 3 times |
| Memory limit | the problem's | the heap gets the problem's limit, the sandbox 128 MB more for the JVM | the problem's |

A Java program must have a class named `Main` and no package. It gets a 64 MB stack, so that deep
recursion works as it does in C++. An uncaught `OutOfMemoryError` is a Memory Limit Exceeded. Only
the standard libraries are available. To add a language, extend `Language` and `Toolchain` on the
server and `client/src/lib/languages.ts`, and add its image to the deploy scripts and to CI.

Peak memory is the sandbox's cgroup `memory.peak`, read from inside it after each test; it is the
highest value over the tests run so far, and is `null` when it cannot be read - never a sentinel value.

Output comparison normalises line endings, strips trailing whitespace from each line and drops
trailing blank lines. Leading whitespace is **not** stripped, since indentation can be part of a
correct answer.

Verdicts are **Accepted**, **Wrong Answer**, **Compilation Error**, **Runtime Error**,
**Time Limit Exceeded**, **Memory Limit Exceeded**, **Output Limit Exceeded** and **Internal Error**.
Memory Limit Exceeded is an OOM kill (exit 137) by the container's memory limit; swap is pinned to the same value
(`--memory-swap`), so the limit is the problem's declared `memoryLimitMb`, not twice it.

A submission to a problem with no test cases is rejected with `409` rather than judged, and
the worker treats an empty suite as an internal error, so no code can be Accepted by vacuity.

Each test is either a **sample** or **hidden** (`isSample` on the `Test` table; admins choose when
creating it). Non-admins only ever receive sample tests, and a Wrong Answer or Runtime Error on a
hidden test reports only the verdict and the test id: no input, expected output, program output or
stderr, since a submission could echo the input back through any of them.

A program's output is limited to `JUDGE_OUTPUT_LIMIT_BYTES` (1 MB); reaching it is an Output Limit
Exceeded. What a result shows of any output is limited to its first 16 KB, and the judge log to
100 KB, so that a result always fits into a Kafka message.

**A Docker failure is not a verdict.** If a container cannot be started or is lost, nothing is known
about the submitted code, so the worker throws: Kafka's error handler retries the submission, and
only after `KAFKA_RETRY_MAX_ATTEMPTS` does it reach the dead-letter topic and become
`INTERNAL_ERROR`. It is never reported as a Compilation Error.

**Parallelism.** `JUDGE_CONCURRENCY` sets how many submissions one worker judges at once (up to the
number of topic partitions). Each consumer thread polls one record at a time: with Kafka's default
of 500, a backlog outlasted `max.poll.interval.ms`, the consumer was evicted mid-judgement, and
another thread judged the same submissions again.

Docker must be installed and reachable by the judge process for submissions to work.

---

## Submission Lifecycle and Live Updates

```text
browser                API instance(s)                Kafka                 judge worker
  | POST /submit-code      |                              |                       |
  |----------------------->| auth, rate limit, validate   |                       |
  |                        | one transaction: INSERT      |                       |
  |                        | Submission (QUEUED) + outbox |                       |
  |<-- 202 {submissionId} -|                              |                       |
  |                        | outbox relay (after commit) ->| SubmissionCreated --->| RUNNING, compile, run,
  | GET /submission-events |                              |                       | persist the verdict
  |----------------------->| register stream, then read   |                       |
  |<-- snapshot (QUEUED) --| the row and send it          |<-- SubmissionCompleted|
  |                        | every instance: re-confirm   |                       |
  |                        | (idempotent), re-read the row|                       |
  |<-- verdict, close -----| and push to its streams      |                       |
```

1. `POST /api/submit-code` checks auth, the rate limit and the problem, then writes the row as
   `QUEUED` **and** its `SubmissionCreated` event to the `SubmissionOutbox` table in one transaction.
   It returns **`202 Accepted`** without touching Kafka or waiting for the judge. The body is a
   submission status (below) and `Location` points at the status endpoint. If the transaction
   fails, nothing was stored and the caller gets an error.
2. **The outbox relay** (`SubmissionOutboxRelay`, on every API instance) is woken by the commit and
   also polls every `OUTBOX_POLL_INTERVAL_MS`. It claims due rows with
   `FOR UPDATE SKIP LOCKED` (so instances never send the same row concurrently), hands the batch to
   the producer, waits for all acknowledgements together, and marks only acknowledged rows
   published. A failure is retried with exponential backoff (`OUTBOX_INITIAL_BACKOFF_MS` doubling to
   `OUTBOX_MAX_BACKOFF_MS`). After a failed pass the relay probes with a single row until one gets
   through, so an outage costs one send per pass rather than one per pending row. After `OUTBOX_MAX_ATTEMPTS` failures the row is abandoned
   and, in the same transaction, the submission becomes `INTERNAL_ERROR`. Rows live in
   PostgreSQL, so a crash or restart loses nothing; finished rows are purged after
   `OUTBOX_RETENTION_MS`.
3. **Delivery is at least once, not exactly once.** A send that timed out may still have reached
   Kafka, and a crash between the acknowledgement and the commit re-sends a row. Duplicates are
   harmless: status changes follow one state machine (`SubmissionStatus.canTransitionTo`:
   `QUEUED → RUNNING`, `RUNNING → RUNNING` for a re-run after a crash, either to any verdict, and
   a verdict is final), and every transition reads the row with `SELECT … FOR UPDATE`. So a
   duplicate of a judged submission is skipped by the judge, the first verdict to commit wins, and
   a late verdict cannot replace an `INTERNAL_ERROR` from an abandoned row (or vice versa).
   `SubmissionStatusRaceIntegrationTest`, `SubmissionOutboxIntegrationTest` and
   `SubmissionPipelineIntegrationTest` force these orders against real PostgreSQL and Kafka.
3. The client opens `GET /api/submission-events?submissionId=…`. The first event is always the
   current **persisted** status; after that, every status change is pushed, and the stream closes
   itself after the terminal verdict.
4. When the completion transaction commits, each instance re-reads the row and pushes it to the
   streams it holds (`@TransactionalEventListener(AFTER_COMMIT)`). Clients are never told about a
   state that could still roll back, and payloads always come from PostgreSQL, never from the
   Kafka event.

### The SSE endpoint

| | |
| --- | --- |
| **Route** | `GET /api/submission-events?submissionId=<id>` |
| **Auth** | The usual `Authorization` header. Only the submission's owner may subscribe; anyone else gets `404` |
| **Accept** | Send `text/event-stream, application/json`: errors before the stream starts (`401`, `404`, `429`) are JSON |
| **Event name** | `submission-status` (`id:` is `<submissionId>:<STATUS>`) |
| **Heartbeat** | An SSE comment (`:heartbeat`) every `SSE_HEARTBEAT_INTERVAL_MS` (15 s) |
| **Lifetime** | Closes after the terminal verdict, or after `SSE_EMITTER_TIMEOUT_MS` (5 min) |
| **Limit** | `SSE_MAX_STREAMS_PER_USER` (10) concurrent streams per user per instance; past it, `429` |

Payload, shared by the SSE events, the 202 submit response and `GET /api/view-submission`:

```json
{
  "submissionId": "cm1...",
  "problemId": "cm0...",
  "status": "WRONG_ANSWER",
  "verdict": "Wrong Answer",
  "terminal": true,
  "compileTimeMs": 812,
  "executionTimeMs": 14,
  "memoryUsageKb": 3120,
  "submittedAt": "2026-10-13T08:15:30Z",
  "result": { "message": "Failed on test cm2... (Wrong Answer)", "input": "1 2", "correctOutput": "3", "userOutput": "4" }
}
```

`status` is one of `QUEUED`, `RUNNING`, `ACCEPTED`, `WRONG_ANSWER`, `COMPILATION_ERROR`,
`RUNTIME_ERROR`, `TIME_LIMIT_EXCEEDED`, `MEMORY_LIMIT_EXCEEDED`, `INTERNAL_ERROR`. `result` is
`null` until the submission is terminal. It holds the same sanitised body the judge has always
built for the caller: compiler output, and input/expected/actual output or stderr **only for a
sample test**. `judgeLogs` (which can contain hidden-test data and internal exception text) is
never part of any payload.

### Authentication

Native `EventSource` cannot send an `Authorization` header, and putting the JWT in the URL would
leak it into logs. The client therefore reads the stream with `fetch()` (`client/src/lib/sse.ts`),
which sends the bearer token exactly like every other request. The server needs no special case
beyond one rule: Spring Security permits the servlet `ASYNC` dispatch that finishes an
already-authorized stream.

### Missed events, reconnects and fallback

SSE is a notification channel, not the source of truth.

- **The connect race.** The server registers the stream *before* reading the snapshot. A verdict
  committed before that read is in the snapshot; one committed after it finds the stream
  registered and is pushed. Each stream only ever moves forwards (`QUEUED` → `RUNNING` →
  terminal), so the two paths cannot deliver out of order.
- **Server-side reconciliation.** Each heartbeat also re-reads, in one query, the status of every
  submission with an open stream on that instance. A notification lost for any reason (a
  dead-letter verdict handled by another instance, `RUNNING` set by a separate judge process, a
  failed listener) still arrives within one heartbeat interval.
- **Client reconnects** (`client/src/lib/submissions.ts`). If a stream ends without a verdict, the
  client reads `GET /api/view-submission`, stops if the verdict is already there, and otherwise
  opens a new stream with exponential backoff (1 s up to 10 s). `401`, `403` and `404` stop
  immediately instead of retrying. Only after five consecutive failed stream attempts does it fall
  back to polling the status endpoint every 2 s for 60 s, then tries streaming again. A healthy
  stream that reaches its 5-minute server timeout simply reconnects. The whole watch is bounded at
  30 minutes, after which the dialog says the submission is still being judged (not an error).
- **Cleanup.** Streams are removed on completion, timeout, error and failed writes, and the
  heartbeat closes any stream older than its timeout even if no container callback fired. No
  events are queued for disconnected clients. On the client, leaving the page or starting a new submission
  aborts the stream, and events for any other submission id are ignored.

### Multiple API instances

Supported without new infrastructure. Streams live in a per-process registry, but every instance
consumes every completion event (per-instance consumer group, above), and the database write is
idempotent, so whichever instance holds a stream pushes the verdict to it. `RUNNING` is pushed
immediately only when the judge runs in the same process (e.g. `mvn spring-boot:run`); with a
separate judge, API instances pick it up on the next heartbeat. A load balancer needs no sticky
sessions, but it must not buffer `text/event-stream` responses, and its idle timeout must be longer
than the heartbeat interval. The API sets `Cache-Control: no-cache` and `X-Accel-Buffering: no` on
the stream.

---

## Leaderboard Scoring

Ranking is by **distinct problems solved**, so solving the same problem five times scores 1, not
5. Ties break on total execution time ascending, then total submissions ascending, then username.

The execution-time tiebreaker sums the **best** (minimum) accepted run per problem, so repeated
accepted attempts neither inflate nor deflate it.

---

## Roles

Accounts are `USER` by default. To promote one, update the database directly:

```sql
UPDATE "User" SET "role" = 'ADMIN' WHERE "username" = 'yourname';
```

Admins get the `/admin` dashboard for creating problems and test cases.

---

## Problem bank

The app starts with 192 DSA problems in 21 topics and 108 patterns, each with sample and hidden
tests. The Problems page groups them by topic, then by pattern.

They are defined in `problem-bank/bank_*.py`: statement, input format, constraints, reference
solution, samples and test generator. After changing or adding one, run

```bash
python3 problem-bank/build.py
```

It checks every sample against the reference solution, compares 80 of the problems with a
brute-force solution on small inputs, and writes the SQL that Flyway loads at the next start. Keep a
problem's title when editing it: its id is derived from the title.

### Animated solutions

A problem can have an animated solution: the optimal program in C++, Java and Python, an explanation
for every block of lines, and an animation for a normal example and its edge cases. The Problems page
marks these problems, and "Show solution" on the problem page opens the player. All 192 problems have
one: 29 in Dynamic Programming, 23 in Graphs, 17 in Arrays & Hashing, 15 in Binary Trees, 11 in Binary
Search, 11 in Linked List, 10 in Backtracking, 10 in Stack, 8 in Sliding Window, 7 in Two Pointers, 6 in
Greedy, 6 in Heap & Priority Queue, 6 in Range Queries, 5 in Binary Search Trees, 5 in Bit Manipulation,
5 in Intervals, 5 in Math & Number Theory, 4 in Tries, 3 in Data Structure Design, 3 in Sorting & Divide
and Conquer and 3 in String Algorithms.

A dynamic programming solution opens with "Why DP?": the plain recursion as a tree, with the questions
it asks again and again. Then come the five parts of the recipe (what a box means, the choice, the
start, the order, the answer) and the table, filled box by box from a real run, with arrows from the
boxes that are read. "Quiz me" covers the next value and asks for it; every wrong answer says which
mistake leads to it.

A graph solution opens with "The key insight", a small picture of the one thing that makes the method
work. Its recipe answers five other questions: what the points and links are, what is remembered,
what one step does, why that is enough, and where the answer is. The network is drawn next to what
the program keeps (queue, heap, stack or table), one step for each point that is taken.

Everything else opens with "The key insight", too. In a recursive solution every call is recorded, so
each node shows what its children told it and what it tells its parent. Where a program swaps
something, the nodes or boxes glide to their new places (not for people who asked for less motion).
Linked lists show every arrow as the program left it, and the names of the variables under their nodes.

- `problem-bank/explanations/solutions/<slug>/` holds the three programs. Comments such as `//@ loop`
  name the blocks, and all three programs use the same names, so one animation serves every language.
- `problem-bank/explanations/<topic>.py` holds the texts, the inputs to animate, and how each block is
  drawn. `engine.py` describes the format, `board.py` the tables, networks, arrows and questions.

```bash
python3 problem-bank/build_explanations.py                          # needs g++ and a JDK
python3 problem-bank/build_explanations.py --fast --only coin-change  # one problem, no judging
```

The script runs every program on all of the problem's tests, records the steps from a real run of the
Python program, and writes one JSON file per problem to `client/src/explanations/`. Commit those
files; CI fails if they are out of date. Each becomes a separate chunk of 3 to 6 KB (compressed) that
is downloaded only when its solution is opened. The API and the judge are not involved.

To add a topic, write its programs and its topic file, and import the file in `build_explanations.py`.


---

## Tests

```bash
cd api && mvn test
cd client && npm test
```

The repository, pipeline and security tests use Testcontainers and require Docker; the other
API suites (including the submission and SSE unit tests) run without it. See
[api/README.md](api/README.md#tests) for what each suite covers. The client tests (Vitest, no
browser needed) cover the SSE parser, the reconnect and reconciliation logic, the verdict mapping,
and every step of the animated solutions.

To check the whole flow by hand: start the stack, sign in, open a problem and submit. The
browser's network tab should show `POST /api/submit-code` answered `202` immediately, then a
`GET /api/submission-events` fetch request that streams `QUEUED` (and `RUNNING`) followed by the
verdict, and then closes. From a terminal:

```bash
TOKEN=$(curl -s localhost:3000/api/signin -H 'Content-Type: application/json' \
  -d '{"username":"you","password":"..."}' | jq -r .token)
ID=$(curl -s localhost:3000/api/submit-code -H "Authorization: $TOKEN" -H 'Content-Type: application/json' \
  -d '{"problemId":"<id>","code":"int main(){}"}' | jq -r .submissionId)
curl -N "localhost:3000/api/submission-events?submissionId=$ID" \
  -H "Authorization: $TOKEN" -H 'Accept: text/event-stream, application/json'
curl -s "localhost:3000/api/view-submission?submissionId=$ID" -H "Authorization: $TOKEN"
```

---

## Known Limitations

Stated plainly, because each one matters if you deploy this:

- **The judge is not a hard security boundary.** The judge worker mounts the host Docker socket
  and shells out to `docker run`. Anything able to reach that socket has effective root on the
  host. Compose keeps the socket out of the internet-facing API (which runs with
  `JUDGE_WORKER_ENABLED=false`) and gives it only to a judge service that publishes no ports and
  only consumes Kafka, so a compromised API no longer means a compromised host. The container
  flags above (no network, read-only rootfs, unprivileged user, PID and memory caps) raise the
  cost of escaping a *submission*, but a submission that does escape, or a compromise of the judge
  process itself, still reaches the socket. For real isolation run the judge on a dedicated host
  or VM, or under a sandboxed runtime such as gVisor. Do not run this on a host you care about
  without further isolation.
- **Limits are written for C++.** Java and Python get a fixed multiple of the time limit, not limits
  set per problem, so a slow approach in Python can still time out where the same one in C++ passes.
- **Publication is at least once, and bounded.** The outbox makes "stored" imply "will be
  published", not "published atomically": duplicates are possible (and harmless, see above), and
  if Kafka stays unreachable for the whole retry budget (about 4 minutes with the defaults) the
  submission is failed as `INTERNAL_ERROR` rather than left queued. At least one instance must
  run the relay (`OUTBOX_RELAY_ENABLED`). Source code is kept in the outbox until the row is purged.
- **Completion notifications are best effort.** If the judge cannot publish `SubmissionCompleted`
  after persisting a verdict, open streams get it from their next heartbeat (15 s) instead.
- **SSE streams are per process.** If an API instance restarts, its streams drop. The client
  reconciles from the status endpoint and reconnects to any instance; nothing is lost because
  the status lives in PostgreSQL.
- **Rate limiting fails open.** With Redis unavailable, submissions are not throttled at all.
- **Admin promotion is a manual SQL statement.** There is no endpoint or UI for changing a role.
