# DivZero benchmark results

> **Re-run on clean hardware:** the same benchmarks were repeated on GitHub Actions runners on
> 2026-12-14. See [RESULTS-CLOUD.md](RESULTS-CLOUD.md) for the side-by-side comparison; quote those
> numbers where they differ.

Measured on 2026-10-19 against the working tree of branch `new_features` (HEAD `03cf110` plus 48
uncommitted files under `api/`, benchmarked as-is). Every number below was measured. Nothing is
estimated; anything that was not measured says so. Raw outputs are in [`results/`](results/), and
[README.md](README.md) explains how to reproduce them.

> **Read this before quoting any number.** The benchmark machine is a laptop with **7.3 GB RAM**
> that was under severe memory pressure for the entire session: Windows commit charge **94–99%**,
> **43–892 MB** of RAM available at the per-scenario snapshots (6–674 MB in the once-a-minute
> samples), and host paging of **1,000–51,000 pages/s** at the snapshots. Only **8–38% of the
> Docker Desktop VM's memory was resident**; the rest was paged out by Windows. Hyper-V does not
> report that to the guest as steal time, so it shows up inside the VM as ordinary CPU and latency.
> The Docker Desktop engine crashed once (one run discarded, see item 4). The owner chose to measure
> anyway rather than free memory first, so absolute numbers are pessimistic and noisy. Relative
> comparisons taken back to back on the same stack are the most trustworthy figures here.
> **Power:** on AC for everything except the end of the last single-thread throughput run, the
> clean 2-thread rerun (on battery, 97% → 70%) and the test suite.
> Per-scenario snapshots: [`results/machine-state.csv`](results/machine-state.csv); minute-by-minute
> from 05:45Z: [`results/host-memory.csv`](results/host-memory.csv).

## 0. Environment and method

| | |
|---|---|
| Host | Windows 11 Home 10.0.26200, AMD Ryzen 5 7530U (6 cores / 12 threads, 2.0 GHz base), 7.3 GB RAM, power plan "HP Optimized (Modern Standby)", on AC except as noted above |
| Docker | Docker Desktop 4.79.0, Engine 29.5.3 (API 1.54), Compose v5.1.4; WSL2 VM with 12 vCPUs, 3.74 GB RAM, kernel 6.18.33.2, cgroup v2 |
| JDK | host: Oracle JDK 17.0.12 (build, tests). Containers: Temurin JRE 17.0.20.1 (`eclipse-temurin:17-jre-jammy`), `-Xms256m -Xmx384m` |
| Infra | PostgreSQL 16.14, Kafka 3.7.0 (KRaft, single broker, heap 512 MB), Redis 7.4.9 |
| Load tools | k6 0.54.0 and Python 3.12 (stdlib), both as containers **inside the compose network**, talking to `api:3000` directly and sharing the VM clock with the application logs and docker events |
| Topology | `docker-compose.yml` as shipped: `api` (no Docker socket) + `judge` (Docker socket, `JUDGE_WORKER_ENABLED=true`), plus `api2` for test 5c. Isolated compose project `divzero-bench` |

**Configuration under test** (production defaults unless noted):

| Setting | Value |
|---|---|
| `JUDGE_MEMORY` / `JUDGE_CPUS` | `256m` / `0.5` per sandbox container; `--pids-limit 64`, `--network none`, read-only rootfs, uid 65534 |
| Problem limits | 2,000 ms / 256 MB (seeded problems) |
| Judge listener concurrency | **1**. `KafkaConfig` builds its own listener container factory and never sets a concurrency, and Boot's `spring.kafka.listener.concurrency` is not applied to a user-defined factory, so production always runs one consumer thread (confirmed in the judge log: one thread owns all 3 partitions). Item 4 changes it with a bench-only hook |
| Kafka | 3 partitions per topic, retry `FixedBackOff` 2,000 ms × 3 attempts, then `.DLT`; consumer `max.poll.records` / `max.poll.interval.ms` not set (Kafka defaults 500 / 300,000 ms) |
| Cache TTLs | problem list 300 s, problem details 300 s, leaderboard 120 s (Redis, `GenericJackson2JsonRedisSerializer`) |
| Rate limit | 10 submissions per user per 60 s fixed window (raised only during item 2) |
| Outbox relay | 1 s poll, batch 50, max 10 attempts, backoff 1 s doubling to 60 s |
| SSE | heartbeat 15 s, emitter timeout 5 min, 10 streams per user per instance |

**Data** (seeded through the real API, plus SQL for history): 200 users, 50 problems × 10 tests
(150 sample + 350 hidden; tests average 14.6 KB, 7.1 MB in total), 5,000 historical judged
submissions over 90 days with a skewed user distribution. Database 18 MB.

**Method.** Every load scenario has a warm-up that is discarded, then 3 measured runs. Tables show
the **median of the 3 runs** for each statistic, and per-run values are listed where the runs
disagree. k6 computes its own p50/p95/p99 per run. Python-side percentiles are nearest-rank over
all samples. "Median" and "p50" are the same statistic, so it appears once. SQL statements per
request come from `pg_stat_statements` (reset before each run; the outbox relay's background
polling is excluded); Redis hits come from `INFO stats`.

## 1. Cache impact (GET, 50 VUs, 60 s, no think time)

*Uncached = bench profile with `spring.cache.type=none` plus `NoOpCacheManager` (see the last
bullet). Cached = production Redis cache, warm.* The problem endpoints are from a second,
interleaved pass (mode order none/redis, redis/none, none/redis; API restarted and warmed for 60 s
before every run). The first pass ran all cached runs before all uncached runs and is biased (see
below). The leaderboard is from the first pass; its effect is far larger than that bias.

| Endpoint | Cache | req/s | p50 ms | p95 ms | p99 ms | Errors | SQL stmts / req | Redis hits / req |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `leaderboard` | none | 568 | 83.5 | 162.8 | 216.6 | 0% | 1.00 | 0 |
| `leaderboard` | Redis | **2,918** | **14.9** | **29.1** | **39.4** | 0% | **0.00** | 1.00 |
| `view-problem` | none | 902 | 49.7 | 110.5 | 156.2 | 0% | 3.00 | 0 |
| `view-problem` | Redis | **1,293** | **34.0** | **79.7** | **116.4** | 0% | **1.00** | 1.00 |
| `view-problems` | none | 1,532 | 27.9 | 67.8 | 96.6 | 0% | 2.00 | 0 |
| `view-problems` | Redis | **1,873** | **23.1** | **54.6** | **77.6** | 0% | **1.00** | 1.00 |

| Endpoint | p95 | p99 | req/s | SQL statements / request |
|---|---|---|---|---|
| `leaderboard` | 162.8 → 29.1 ms (**5.6×**) | 216.6 → 39.4 ms (5.5×) | 568 → 2,918 (**5.1×**) | 1 → 0 |
| `view-problem` | 110.5 → 79.7 ms (1.4×) | 156.2 → 116.4 ms (1.3×) | 902 → 1,293 (1.4×) | 3 → 1 |
| `view-problems` | 67.8 → 54.6 ms (1.2×) | 96.6 → 77.6 ms (1.2×) | 1,532 → 1,873 (1.2×) | 2 → 1 |

Per run (p95 ms / req/s), uncached → cached: leaderboard 162.8/568, 164.5/568, 161.3/577 →
30.2/2,860, 29.1/2,918, 28.3/3,032; view-problem 110.5/902, 97.7/1,002, 118.6/883 →
79.7/1,312, 98.1/1,055, 78.1/1,293; view-problems 69.6/1,499, 65.6/1,605, 67.8/1,532 →
56.8/1,834, 54.6/1,873, 54.0/1,911. Every cached run beat every uncached run on req/s.

- **The leaderboard gains the most** because its query aggregates every submission.
- **The problem endpoints gain much less.** Two reasons, both measured:
  1. **The cached objects are large.** `view-problem` returns **2.2 KB** (sample tests only), but its
     cache entry is **79 KB**: the cache stores all 10 tests, and the hidden ones are filtered out after
     deserialization. `view-problems` returns 71 KB with a 73 KB entry. A hit therefore still moves and
     deserializes tens of KB per request.
  2. **The cache can never remove the database from these two requests.** `JwtAuthenticationFilter`
     loads the user (`User` by id) on every authenticated request, so even a 100% Redis hit rate
     leaves 1 query per request (70,973 `User` lookups for 70,973 requests in one run).
- **The first, non-interleaved pass pointed the other way** for the problem endpoints:
  `view-problems` 1,976 req/s uncached vs 1,425 cached, and `view-problem` 1,196 vs 1,171. In that
  pass every cached run came first, right after a JVM start with a 15 s warm-up, and throughput rose
  run over run in both modes (e.g. 1,235 → 1,976 → 2,283 req/s). Interleaving the modes and warming
  each run for 60 s reversed the result, so that pass measured JIT warm-up, not the cache. Raw:
  [`results/cache/`](results/cache/) (first pass), [`results/cache-recheck/`](results/cache-recheck/).
- `spring.cache.type=none` on its own **does not disable caching** in this app. `CacheConfig`
  declares its own `CacheManager`, so Boot's cache auto-configuration (the only reader of that
  property) backs off. With only that property set, 20 requests caused 1 DB load and wrote
  `problemList::all` to Redis ([check](results/cache/spring-cache-type-none-check.txt)). The
  uncached mode therefore also installs `NoOpCacheManager` through the bench hook, which is what
  `spring.cache.type=none` would install.

## 2. Submit path: `POST /api/submit-code` alone (60 s per run)

The asynchronous accept: authenticate, Redis rate-limit `INCR`, problem and test existence
checks, then the `Submission` row and its outbox row in one transaction, answered with `202`. The
judge was stopped and the per-user limit raised for this test only. The `INCR` still ran on
every request; only its threshold changed. Source: ~0.5 KB C++.

| VUs | req/s | p50 ms | p95 ms | p99 ms | max ms | Errors | Per-run req/s |
|---:|---:|---:|---:|---:|---:|---:|---|
| 20 | 785 | 19.8 | 42.6 | 83.1 | 909 | 0% | 548 / 785 / 953 |
| 50 | 882 | 48.8 | 107.7 | 185.4 | 510 | 0% | 921 / 849 / 882 |

- Going from 20 to 50 VUs adds only ~12% throughput while p95 rises 2.5×, so the accept path
  saturates at roughly 850–950 req/s on this machine. The 20-VU runs were still warming up
  (548 → 953 req/s across the 3 runs); the later 50-VU runs were stable.
- **9 SQL statements per accepted submission.** Six are issued by the application: the `User`
  lookup **twice** (once in `JwtAuthenticationFilter`, again in `AuthService.authenticate()`),
  problem exists, tests exist, insert `Submission`, insert `SubmissionOutbox`. The other three are
  PostgreSQL's own foreign-key checks on those inserts.
- **The outbox relay could not keep up.** The 302,528 accepted submissions were published to Kafka
  in 584.9 s, an average of **517 events/s**, against ~800 accepted/s. The backlog reached 112,680
  rows by the end of the last run, and relay lag was p50 117 s, p95 155 s, max 160 s.
  None were abandoned. The relay publishes one record at a time and waits for each acknowledgement
  (`send().get()`), on a single thread.

## 3. End-to-end judging (submit → final verdict received over SSE)

One submission in flight at a time, judge at its production setting (1 listener thread). 3 runs
× 5 submissions per program, after 3 discarded warm-up submissions. Problem: array sum, 10 tests
(3 samples), 2 s / 256 MB limits. With n = 15, p99 equals the maximum.

Phases are additive (they sum exactly to the total), all on the Docker VM clock. Client timestamps
are joined to the API and judge log lines that already exist and to `docker events` (nanosecond
container `create`/`start`/`die`/`destroy`). No timing code was added.

| Phase (ms) | Accepted p50 | Accepted p95 | TLE p50 | TLE p95 |
|---|---:|---:|---:|---:|
| **Total** | **7,116** | **13,936** | **4,340** | **8,427** |
| Accept (HTTP 202) | 82 | 481 | 43 | 210 |
| Queue wait (202 → judge consumes; outbox + Kafka) | 14 | 173 | 9 | 63 |
| Judge setup (mark RUNNING, workspace, load tests) | 179 | 584 | 189 | 2,186 |
| **Container start/stop overhead** | **4,527** | **10,684** | 692 | 2,890 |
| Compile (g++ inside the sandbox) | 1,240 | 1,895 | 1,030 | 2,307 |
| Run (program inside the sandbox, all tests) | 717 | 1,657 | 2,065 | 2,182 |
| Verdict publish (persist → Kafka → API → SSE) | 175 | 424 | 110 | 175 |

*Accepted column: the 14 samples judged Accepted. TLE column: all 15 samples.*

- **Container lifecycle is 64% of an Accepted verdict's latency.** One Accepted submission starts 11
  containers (1 compile + 10 tests, one per test), and each costs two `docker` CLI processes (`run`,
  then a redundant `rm -f` after `--rm`). Per test, the program runs **72 ms** inside the container
  but the container costs **604 ms** of wall time (p50), 8.4× the work it hosts. Daemon-side
  `create → start` alone is 2,399 ms per submission (p50).
- Queueing and delivery are small. The outbox relay is woken on commit, so 202 → consumed is 14 ms
  p50, and persist → SSE is 175 ms p50.
- **One of the 15 correct submissions was judged Time Limit Exceeded (false TLE).** Its 6th test's
  container ran 4.3 s (`start` → `die`) and exited 0. The in-container `timeout 2s` never fired and
  the memory probe ran, so the program itself finished within its limit. The judge's host-side timer
  allows `timeLimit + 3,000 ms` = 5,000 ms for the whole `docker run` CLI, including container
  create/start. That CLI call took 5,211 ms, and the host recorded exit 124 → TLE. The stall is
  consistent with the host paging above, but the design lets any slow container start turn into a
  wrong verdict. See item 4 for how often this happened under load.

## 4. Throughput: 200 submissions at once

200 users each submit an Accepted solution at the same instant (problem *i* mod 50, matching
reference solution, so all 10 tests run every time) and follow their own submission over SSE.
Listener concurrency is set by the bench-only hook. The submission topic keeps its production
3 partitions, so **at most 3 listener threads can ever be busy**: at concurrency 4 the judge log
shows one thread with `partitions assigned: []`. "Correct verdicts/min" counts only Accepted
verdicts, because a wrong verdict caused by the bug below can finish in about 100 ms.

| Listener threads | Verdicts/min (median of 3) | Correct verdicts/min | Per run | vs 1 thread (correct) | Judged twice | Wrong verdicts | Lost | Duplicate SSE verdicts |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| 1 | **7.96** | **7.96** | 7.90 / 7.96 / 9.53 | 1.00× | 0 / 600 | 0 / 600 | 0 | 0 |
| 2 | **12.58** | **10.98** | 8.90 / 13.08 / 12.58 | 1.38× | 160 / 600 | 44 / 600 | 0 | 0 |
| 4 (3 working) | **17.40** | **16.49** | 16.04 / 17.40 / 17.54 | 2.07× | 117 / 600 | 31 / 600 | 0 | 0 |

Every run accepted 200/200 submissions and delivered 200/200 verdicts, each exactly once.

**Where it saturates and why** (medians per configuration; [`throughput_analysis.py`](scripts/throughput_analysis.py) over docker events, `/proc/stat` and `docker stats`):

| | 1 thread | 2 threads | 4 threads (3 working) |
|---|---:|---:|---:|
| Sandbox containers alive (mean) | 0.68 | 1.12 | 1.99 |
| Share of each container's lifetime spent compiling/running | 43% | 42% | 44% |
| Container `create → start`, p50 / p95 | 214 / 326 ms | 246 / 408 ms | 292 / 426 ms |
| Compile inside the container, p50 | 1,159 ms | 1,358 ms | 1,790 ms |
| Docker VM CPU busy, mean (peak) | 26% (88%) | 37% (90%) | 51% (89%) |
| PostgreSQL CPU | 2.5% | 4.3% | 5.2% |

- **The hard ceiling is the partition count.** With 3 partitions a fourth thread receives nothing,
  so throughput cannot grow past 3 busy threads however much concurrency is configured.
- **Below that ceiling, the limit is the per-container lifecycle, not CPU and not the database.**
  Only ~43% of every sandbox container's lifetime is the compiler or the program; the rest is
  `create`/`start`/teardown. Each listener thread keeps a sandbox alive only 60–68% of the time; the
  gaps are the two `docker` CLI processes spawned per container and the judge's own bookkeeping.
  Container start latency rises 36% and in-container compile time 54% from 1 to 3 working threads.
  Mean VM CPU never passes ~51%, though it peaks near 90%. PostgreSQL stays at 2.5–5.2% CPU, and
  its statements used 11.4 s of execution in a 690 s drain (1.65% of one core) at concurrency 4.
- **The 2-thread runs spread widely (8.90–13.08 verdicts/min).** Work was split evenly between the
  threads in all three. The slowest run (8.90) differed from the other two in two ways, and the data
  cannot separate them: it ran entirely **on battery** (97% → 70%), and it had the most consumer
  evictions (8 vs 4 and 6), each a group rebalance that pauses both threads. Host paging was *lower*
  during that run than during the single-thread runs, so memory pressure does not explain it.

**Correctness problems that only appear with more than one listener thread.** Every throughput run,
including the single-threaded ones, had its judge consumer evicted from the group 2–8 times
("consumer poll timeout has expired"). The consumer uses Kafka's defaults (`max.poll.records` 500,
`max.poll.interval.ms` 300 s), and a poll's backlog of ~7–10 s judgements runs past 300 s.
With one thread, the redelivered records only reach the `markRunning` terminal-status guard and
are skipped (0 duplicates in 600 clean single-thread submissions). With two or more threads, the
evicted thread's partitions move to another thread **while the first is still judging**.
`SubmissionStatus` permits `RUNNING → RUNNING`, so the same submission is judged twice concurrently:
**160 of 600 (2 threads) and 117 of 600 (4 threads)**. Both judgements then use the same
deterministic container names (`divzero_compile_<id>`, `divzero_run_<id>_<n>`). Docker refuses the
second `run` with exit 125 ("container name … is already in use"); the judge treats any non-zero
compile exit as a compilation failure, and the first terminal verdict wins. So **74 of 1,200
correct solutions (6.2%) were recorded as Compilation Error** across the c=2 and c=4 runs. The
database's `errorDetails` holds Docker's conflict message, not compiler output. Each judgement also
runs `docker rm -f <name>` in its `finally` block, which can remove the other judgement's live
container (7 compiles ended with exit 137 in one 2-thread run). The same thing would happen with
two judge replicas, the way the compose topology would scale.

**False Time Limit Exceeded** (see item 3) also appeared under load, once in 600 clean 4-thread
submissions. In the excluded runs below it hit 6 of 200 correct solutions in one run. Every
occurrence matched a "Docker process timed out" line: the host-side timer expired while the program
had already exited 0 inside the container.

**Excluded runs** (kept in `results/throughput/excluded-*/` with a README each):
- Three single-thread runs and the first 2-thread run overlapped an orphaned client from an aborted
  run. It sent ~190 failing SSE requests/s (≈570 extra SQL queries/s) for two hours. Those runs
  measured 5.49–8.48 verdicts/min.
- One single-thread rerun died when the Docker Desktop engine crashed under the memory pressure
  (81 of 200 verdicts).
All the numbers above come from clean reruns.

## 5. Reliability

### 5a. Kafka down: submit 100, restart Kafka

Kafka stopped at 04:49:54.8Z. 100 Accepted solutions were submitted by 100 users (15 s), Kafka was
started again at 04:51:10.7Z (**76 s outage**), and every client followed its submission over SSE.

| Check | Result |
|---|---|
| Accepted during the outage | **100 / 100** (`202`; the submit path never touches Kafka) |
| Verdicts received over SSE | **100 / 100** (all Accepted), last at 05:03:38Z, 12.5 min after Kafka returned |
| **Lost verdicts** | **0** |
| **Duplicated verdicts** | **0** at every layer that defines a verdict: each client received exactly one terminal SSE event; each submission was judged once (`Starting judge` 100 × 1) and completed once (`Submission completed` 100 × 1); `divzero.submission.completed` holds 100 keys × 1 record |
| Outbox during the outage | 36 failed publish attempts (at most 1 per row), 0 abandoned |
| Duplicates below the verdict | 8 of 100 `SubmissionCreated` events reached Kafka twice: sends that timed out during the outage were delivered from the producer buffer when the broker returned, then re-sent by the relay (the documented at-least-once behaviour). Each submission was still judged once |
| Redeliveries | The judge consumed 257 records for 100 submissions: 100 judgements plus **157 redeliveries of already-judged records**, all skipped by the `markRunning` terminal-status guard. Cause: the judge consumer was **evicted from its group twice** (04:56:40Z, 05:01:45Z, "consumer poll timeout has expired") because a 500-record poll of ~7 s submissions exceeds the 300 s `max.poll.interval.ms`; its uncommitted offsets were lost on each eviction ([evidence](results/reliability/kafka-outage/rebalance-evidence.txt)) |

Notes. The per-topic counts come from a full re-read of all three topics after the throughput runs
([`kafka-records-per-key.recount.txt`](results/reliability/kafka-outage/kafka-records-per-key.recount.txt)):
`submission.created` 92 keys × 1 and 8 keys × 2, `submission.completed` 100 keys × 1, `.DLT` 0. The
first count file also holds a block from an aborted earlier attempt (see the NOTE beside it).
This run overlapped with an orphaned client from that aborted attempt, which added ~190 failing
SSE requests/s (see item 4). That cannot create or hide a verdict, so the lost/duplicate counts
stand, but the 12.5 min drain time is pessimistic.

### 5b. Forced judge-listener failure → retries → DLT

A well-formed `SubmissionCreated` event for a submission id that does not exist was published to
`divzero.submission.created`, with the same `__TypeId__` header as the application's own records.
`JudgeWorker.markRunning` throws `IllegalArgumentException` on every delivery.

| Check | Result |
|---|---|
| Delivery attempts | **3** (1 + 2 retries = `KAFKA_RETRY_MAX_ATTEMPTS=3`) at 04:23:27.433Z, 30.193Z, 32.212Z, i.e. 2,760 ms and 2,019 ms apart (`FixedBackOff` 2,000 ms plus the redelivery itself) |
| Dead-lettered | **1 record** on `divzero.submission.created.DLT`, 873 ms after the last attempt, headers `kafka_dlt-original-topic=divzero.submission.created`, `kafka_dlt-original-consumer-group=divzero-judge-workers`, `kafka_dlt-exception-cause-fqcn=java.lang.IllegalArgumentException`, message "…Submission not found: benchdlt1792383804" |
| DLT handler | consumed it 8 ms later and logged "Dead-lettered submission does not exist" without retrying the dead letter |

Not covered: a failure *inside* the sandbox (for example, Docker unavailable) does not throw from
the listener. `JudgeServiceImpl` catches it and records an Internal Error verdict, so that path never
retries or reaches the DLT. This follows from reading the code; it was not measured.

### 5c. Two API instances: do SSE verdicts reach clients on either?

`api` and `api2` (same image, `JUDGE_WORKER_ENABLED=false`). 20 submissions, sent alternately to
each instance, and each watched over SSE **on both instances at once**.

| Check | Result |
|---|---|
| Verdicts delivered on `api` / `api2` | **20 / 20** and **20 / 20** (40 / 40 streams ended Accepted, 0 reconnects) |
| Delivered on the instance that did *not* receive the submission | **20 / 20** |
| Completion events consumed | 20 per instance, each in its own per-instance consumer group (`divzero-submission-completion-<uuid>`) |
| Delivery skew between the two instances | p50 20.7 ms, p95 76.9 ms, max 166.6 ms |

## 6. Sandbox (hostile programs)

**Not measured.** This harness does not include the hostile-program tests (fork bomb, infinite
loop, 2 GB allocation, outbound network call, write outside `/tmp`, reading `/etc/shadow`, stdout
flood), so there are no numbers for verdicts, host impact or time to kill. Two related facts that
*were* measured elsewhere: a TLE program is stopped by the in-container `timeout` with its run
phase at 2,065 ms p50 (item 3), and the sandbox flags in use are listed in section 0.

## 7. Rate limiter (production setting: 10 per user per 60 s)

| Check | Result |
|---|---|
| 15 sequential submissions, one user | attempts 1–10 → `202`, **attempt 11 → `429`**, 11–15 all `429` |
| 30 simultaneous submissions, another user | **exactly 10 `202`, 20 `429`** (the Redis `INCR` is atomic) |
| Response | `429` with `Retry-After` (56, 59, 60 s observed, i.e. seconds left in the window) and body `{"message":"Too many submissions. Try again shortly.","retryAfterSeconds":56}` |
| Next window | the first user's next submission → `202` |
| Latency | sequential `202` median 64.7 ms (52.8–187.6; the first request after an API restart took 3,323 ms and is excluded); `429` median **25.0 ms** (24.1–34.9), since a rejection returns before any database work. In the 30-request burst every response took 540–720 ms, accepted or not |

## 8. Tests and coverage

`mvn jacoco:prepare-agent test jacoco:report` with JaCoCo 0.8.12 invoked from the command line
(`pom.xml` untouched), with the benchmark stack stopped. The suite mixes unit tests with
Testcontainers integration tests against PostgreSQL 16 and Kafka 3.7.

| | |
|---|---|
| Tests | **146** in 18 classes |
| Passed / failed / errors / skipped | **146 / 0 / 0 / 0 (100% pass)** |
| Wall time | 215 s |
| Line coverage | **69.6%** (1,052 / 1,512) |
| Branch coverage | **57.8%** (253 / 438) |
| Instruction coverage | 71.0% (78 classes) |

| Package | Lines | Branches |
|---|---:|---:|
| `sse` | 98.6% | 88.9% |
| `outbox` | 93.2% | 78.0% |
| `entity` / `dto` / `config` | 92.1% / 91.8% / 90.4% | 52.3% / 50.0% / 43.8% |
| `service.impl` | 56.9% | 53.2% |
| `worker` | 47.2% | 100% (2 of 2) |

**The sandbox path is effectively untested:** `DockerProcessServiceImpl` 1.2% of lines,
`JudgeServiceImpl` 1.4%, `ExecutionServiceImpl` 3.2%, `CompilerServiceImpl` 4.0%,
`SubmissionDeadLetterListener` 3.4%, `SubmissionRateLimiterImpl` 37.5%. That is exactly where this
benchmark found defects (container-name collisions, false TLE and false Compilation Error). The
submission pipeline, SSE, outbox and verdict logic are well covered (`SubmissionServiceImpl` 87%,
`SubmissionStatusStreamServiceImpl` 95%, `VerdictServiceImpl` 97%).

The first attempt crashed: surefire's forked JVM died with "Native memory allocation (malloc)
failed" on this machine ([`results/tests/attempt1-crashed/`](results/tests/attempt1-crashed/)). The
counted run caps every Maven-launched JVM with `JAVA_TOOL_OPTIONS=-Xmx512m …` (this does not
replace the JaCoCo `argLine`). Raw: [`results/tests/`](results/tests/).

## Summary

| # | Scenario | Headline (median of 3 runs unless noted) |
|---|---|---|
| 1 | Redis cache, 50 VUs | Leaderboard **p95 162.8 → 29.1 ms (5.6×), 568 → 2,918 req/s (5.1×)**, 1 → 0 SQL/req. `view-problem` 902 → 1,293 req/s (1.4×), `view-problems` 1,532 → 1,873 req/s (1.2×). 0% errors |
| 2 | `POST /submit-code` | 20 VUs: 785 req/s, p50/p95/p99 19.8/42.6/83.1 ms. 50 VUs: 882 req/s, 48.8/107.7/185.4 ms. 0% errors. 9 SQL statements per submit |
| 3 | Submit → SSE verdict | Accepted p50 **7,116 ms** (p95 13,936): container overhead 4,527 ms (64%), compile 1,240, run 717 (10 tests), queue 14, delivery 175. TLE p50 4,340 ms |
| 4 | 200 at once | **7.96 → 12.58 → 17.40 verdicts/min** at 1 / 2 / 4 (3 working) threads; correct verdicts 7.96 → 10.98 → 16.49. Capped by 3 partitions; limited by per-container lifecycle, not CPU or DB. 19.5–26.7% double-judged and 5.2–7.3% wrong verdicts at ≥ 2 threads |
| 5a | Kafka down 76 s, 100 submits | 100/100 accepted, 100/100 verdicts, **0 lost, 0 duplicated** |
| 5b | Forced listener failure | **3 attempts** (2.0–2.8 s apart), then **1 record on `.DLT`** with original-topic/group/cause headers |
| 5c | 2 API instances | **20/20 verdicts on both instances**, inter-instance skew p95 76.9 ms |
| 6 | Hostile programs | Not measured |
| 7 | Rate limiter | **11th submission → 429** + `Retry-After`; 30 concurrent → **exactly 10** accepted; 429 in 25.0 ms (median) |
| 8 | Tests | **146/146 pass**, line **69.6%**, branch **57.8%** |

## Biggest bottlenecks

Suggested fixes only; none of them has been applied or measured.

**1. One Docker container per test case.** An Accepted submission on a 10-test problem starts 11
containers, each via two `docker` CLI processes (`run`, then a redundant `rm -f` after `--rm`).
That is **64% of verdict latency** (4,527 of 7,116 ms p50). A test costs 604 ms of container wall
time for 72 ms of program time, and only ~43% of every container's lifetime is the compiler or the
program, at every concurrency level. It is also why one judge thread does fewer than 8
verdicts/min.
*Fix:* compile once, then run every test inside one sandbox per submission (a loop with a per-test
`timeout` and output capture), or keep a small pool of pre-started sandboxes. Talk to the Docker
Engine API instead of spawning CLI processes, and drop the extra `docker rm -f`.

**2. Judge parallelism and the Kafka consumer configuration.** Listener concurrency cannot be
configured (always 1), and the topic's 3 partitions cap useful parallelism at 3 threads. The consumer
keeps Kafka's defaults (`max.poll.records` 500, `max.poll.interval.ms` 300 s) although one judgement
takes 7–10 s. So any backlog of more than ~30–40 submissions evicts the consumer (2–8 evictions per
200-submission burst, 2 during the Kafka-outage test). With two or more threads that causes
concurrent double judging (**19–27%** of submissions), container-name collisions, and **6.2% of
correct solutions recorded as Compilation Error**. Throughput gains flatten (1.38× at 2 threads,
2.07× at 3 working threads, by correct verdicts).
*Fix:* `max.poll.records=1` (or a small batch) on the judge's container factory, with
`max.poll.interval.ms` above the worst-case judge time; make concurrency configurable and set the
partition count to the target parallelism. Make a judgement single-owner: refuse `RUNNING → RUNNING`
unless a lease or attempt id has expired, add a per-attempt suffix to container names, and treat
Docker exit 125 (daemon refused the run) as an internal, retryable error rather than a compilation
error.

**3. The outbox relay's publish rate.** The relay sends one record at a time, waits for each
acknowledgement, and runs on a single thread. It published **517 events/s** while the API accepted
~800–900 submissions/s, so the backlog grew to 112,680 rows and submit → Kafka lag reached p50 117 s,
max 160 s. (The judge is far slower than either, so this only bites when the judge is scaled out or
traffic is bursty.)
*Fix:* send a claimed batch asynchronously and wait on all the futures together (letting the
producer batch with `linger.ms`). Mark rows published in bulk, and run relays on several instances
(the `FOR UPDATE SKIP LOCKED` claim already allows it).

Smaller findings:
- The judge's host-side timer counts container start-up against the time limit, which produced false
  TLEs: 1 of 15 in item 3, and 1 of 600 clean 4-thread submissions.
- Every authenticated request loads the user from PostgreSQL, twice per submit
  (`JwtAuthenticationFilter` + `AuthService.authenticate()`), so caching can never take the problem
  endpoints to zero queries.
- The problem-details cache stores 79 KB to serve 2.2 KB.
- `spring.cache.type=none` has no effect in this app.

## Resume lines

- Cut leaderboard p95 latency **162.8 → 29.1 ms (5.6×)** and raised its throughput **568 → 2,918 req/s (5.1×)** with a Redis cache, removing its database query entirely (k6, 50 concurrent users, median of 3 runs).
- Built a submission pipeline on a transactional outbox and Kafka that **lost 0 and duplicated 0 of 100 verdicts** through a 76 s Kafka outage, with retries routed to a dead-letter topic after the configured 3 attempts.
- Profiled the Docker-sandboxed judge end to end and found **64% of verdict latency** in per-test container lifecycle (604 ms of wall time per 72 ms test); scaling Kafka listeners from 1 to 3 busy threads raised correct-verdict throughput **2.1× (7.96 → 16.49/min)**.
- Load-tested the judge and traced a race (**19–27% of submissions judged twice** with ≥ 2 consumer threads, 6.2% false Compilation Errors) to Kafka poll-interval evictions and shared container names.
- Delivered verdicts over SSE across horizontally scaled API instances via per-instance Kafka consumer groups: **20/20 verdicts reached clients on both instances**, p95 77 ms apart. 146 automated tests (unit + Testcontainers), 100% passing, 69.6% line coverage.

*Caveat: all figures from a single laptop (AMD Ryzen 5 7530U, 6 cores / 12 threads, 7.3 GB RAM,
Docker Desktop on WSL2 with a 3.7 GB VM) under heavy memory pressure; absolute numbers will differ on
other hardware, while the ratios were measured back to back on the same stack.*
