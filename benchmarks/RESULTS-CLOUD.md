# DivZero benchmark results: GitHub Actions run (2026-12-14)

The same harness, scenarios and configuration as [RESULTS.md](RESULTS.md), run on GitHub-hosted
runners instead of the laptop. The laptop run was made under severe memory pressure (Windows
commit charge 94–99%, heavy paging, one Docker engine crash), so this run checks which of its
findings come from the code and which come from the machine.

Code under test: the same source as the laptop run (no file under `api/src` changed between the
two), committed as `cceecab` on `new_features`. Raw outputs: [`results-cloud/`](results-cloud/),
tables: [`results-cloud/TABLES.md`](results-cloud/TABLES.md), run links:
[`results-cloud/SOURCE.txt`](results-cloud/SOURCE.txt). Every number below was measured; nothing
is estimated.

## Environment and method

| | Laptop (RESULTS.md) | Cloud (this file) |
|---|---|---|
| Machine | Ryzen 5 7530U, 6 cores / 12 threads, 7.3 GB RAM, Windows 11 | AMD EPYC 9V45, 4 vCPUs, 15.6 GB RAM, Ubuntu 26.04 (`ubuntu-latest` runner) |
| Docker | Docker Desktop, WSL2 VM with 12 vCPUs and 3.7 GB RAM, mostly paged out | Docker Engine 29.4.2 on the host, no VM, no swapping |
| JVM heaps, container limits, Kafka partitions, rate limit, cache TTLs | as in RESULTS.md §0 | **identical** (same `docker-compose.bench.yml`) |
| Data | 200 users, 50 problems × 10 tests, 5,000 past submissions | identical seed |

Each scenario group ran on its own fresh runner (`.github/workflows/benchmarks.yml`): reads
(cache, recheck, rate limit), submit, e2e, reliability (DLT, multi-instance, Kafka outage),
throughput, tests. Same warm-ups, 3 measured runs, medians as in RESULTS.md.

## Laptop vs cloud

| # | Scenario | Laptop | Cloud |
|---|---|---|---|
| 1 | Leaderboard, cache off → on (50 VUs) | p95 162.8 → 29.1 ms (**5.6×**), 568 → 2,918 req/s (**5.1×**) | p95 216.0 → 28.6 ms (**7.5×**), 441 → 3,058 req/s (**6.9×**) |
| 1 | `view-problem`, interleaved recheck | p95 110.5 → 79.7 ms (1.4×), 902 → 1,293 req/s (1.4×) | p95 89.7 → 59.1 ms (1.5×), 1,141 → 1,887 req/s (**1.7×**) |
| 1 | `view-problems`, interleaved recheck | p95 67.8 → 54.6 ms (1.2×), 1,532 → 1,873 req/s (1.2×) | p95 53.9 → 45.8 ms (1.2×), 1,877 → 2,209 req/s (1.2×) |
| 1 | SQL statements per request, cache on | leaderboard 0, problem 1, problems 1 | identical |
| 2 | `POST /submit-code`, 20 / 50 VUs | 785 / 882 req/s, p95 42.6 / 107.7 ms | 716 / 852 req/s, p95 54.7 / 105.9 ms |
| 2 | Outbox relay publish rate | 517 events/s, lag p50 117 s, max 160 s | 619 events/s, lag p50 65 s, max 126 s |
| 3 | Submit → SSE verdict, Accepted (n = 15) | p50 **7,116 ms**, p95 13,936 ms | p50 **2,421 ms**, p95 2,723 ms |
| 3 | …of which container start/stop | 4,527 ms (64%) | 1,426 ms (59%) |
| 3 | Container wall time per test, p50 | 604 ms | 211 ms |
| 3 | Time Limit Exceeded program (n = 15) | p50 4,340 ms | p50 2,866 ms |
| 3 | False TLE on a correct solution | 1 of 15 | 0 of 15 |
| 4 | Correct verdicts/min, 1 judge thread | 7.96 | **19.10** (2.4×) |
| 4 | Correct verdicts/min, 2 threads | 10.98 | 28.54 |
| 4 | Correct verdicts/min, 4 threads (3 working) | 16.49 | **37.36** |
| 4 | Scaling 1 → 3 working threads | 2.07× | 1.96× |
| 4 | Judged twice, 2 / 4 threads | 160 / 117 of 600 | 132 / 10 of 600 |
| 4 | Correct solutions recorded as Compilation Error, 2 / 4 threads | 44 / 31 of 600 | 92 / 7 of 600 |
| 4 | Consumer evictions per 200-submission run | 2–8 | 2 (0 in one 4-thread run), **also at 1 thread** |
| 4 | Lost verdicts / duplicate SSE verdicts | 0 / 0 | 0 / 0 |
| 5a | Kafka down, 100 submissions | 76 s outage; 100/100 accepted and delivered; 0 lost, 0 duplicated; last verdict 12.5 min after Kafka returned | 63 s outage; 100/100 accepted and delivered; **0 lost, 0 duplicated**; last verdict **3.8 min** after Kafka returned |
| 5b | Forced listener failure | 3 attempts, then 1 record on `.DLT` | 3 attempts 2.0 s apart, then 1 record on `.DLT` with the original topic, group and cause headers |
| 5c | Two API instances, 20 submissions | 20/20 on both, skew p95 76.9 ms | 20/20 on both, skew p95 **13.4 ms** |
| 7 | Rate limiter | 11th → 429; 30 concurrent → exactly 10 accepted | identical; `Retry-After: 60` |
| 8 | Test suite with JaCoCo | 146/146, 215 s (first attempt crashed out of memory) | **146/146, 108 s** |
| 8 | Coverage | lines 69.6%, branches 57.8% | lines **69.2%** (987 / 1,427), branches **58.0%** (254 / 438) |

## What changed and what did not

- **Everything that starts containers got 2.4–3× faster.** Verdict latency (7.1 → 2.4 s), per-test
  container time (604 → 211 ms) and single-thread judge throughput (7.96 → 19.10 verdicts/min)
  all moved together. On the laptop, container start-up was waiting on a Docker VM that Windows
  had mostly paged out.
- **CPU-bound HTTP paths did not.** The submit path (716–852 req/s vs 785–882) and the read
  endpoints stayed within about ±25% of the laptop, on 4 vCPUs instead of 12, some up and some
  down. These numbers were not badly distorted by the laptop's memory pressure.
- **The conclusions of RESULTS.md hold on clean hardware.** Container lifecycle is still the
  largest share of verdict latency (59%). The 3-partition cap still limits useful judge threads to
  3. The Redis cache still removes the leaderboard's database query entirely; its relative gain is
  larger here (7.5× on p95) because the uncached leaderboard ran slower on 4 vCPUs (441 vs 568
  req/s) while the cached path stayed about the same (3,058 vs 2,918).
- **The double-judging race is a code bug, not a laptop artefact.** It reproduced: 132 of 600
  submissions judged twice at 2 threads, and 92 correct solutions recorded as Compilation Error
  (every one a Docker exit 125 from a container-name collision). The consumer was evicted twice
  per run **even with one thread**, because a 500-record poll of ~3 s judgements still runs past
  `max.poll.interval.ms` (300 s). The fix in RESULTS.md (`max.poll.records`, single-owner
  judgements, per-attempt container names) is still needed.
- **The false TLE did not reproduce** (0 of 15, and 0 host-side timeouts in 1,800 throughput
  submissions). It needs a container start slow enough to push the `docker run` call past
  time limit + 3 s, which happened on the laptop under paging and not on this machine. The design flaw
  (start-up counted against the time limit) is unchanged.
- **The cache's first pass and recheck agree here.** On the laptop the first, non-interleaved
  pass pointed the wrong way for the problem endpoints because of JIT warm-up. In the cloud both
  passes show the cache winning (problem 1.7×, problems 1.2×).

## Harness fixes made for this run

The harness had only ever run under Git Bash on Windows. Four problems showed up on Linux and were
fixed:

1. Three scripts (`run-dlt.sh`, `run-kafka-outage.sh`, `run-submit.sh`) and `aggregate.py` had CRLF
   line endings, which bash on Linux cannot run. Converted, and `.gitattributes` now forces LF for
   `*.sh` and `*.py`.
2. `wait_log` piped `docker logs` into `grep -q`. Once a log is large, `grep -q` exits at the first
   match, `docker logs` dies of SIGPIPE, and under `pipefail` the wait times out although the line
   is there. It now reads the whole stream.
3. `run-dlt.sh` aborted under `set -e` on a freshly seeded stack, where the submission topic is
   still empty.
4. k6 runs as uid 12345, so on Linux it could not write `--summary-export` files into the runner's
   checkout. For this run the summaries were rebuilt from k6's text summary
   (`scripts/k6_text_to_summary.py`; each rebuilt file says `rebuilt_from`). `k6run` now runs as
   the calling user on Linux. Machine-state and environment probes also gained Linux versions.

The submit and reliability groups were re-run after fixes 1–3. Only the clean runs are counted.

## Line-count note on coverage

The two runs report the same coverage (69.2% vs 69.6% of lines) but different totals (1,427 vs
1,512 lines) for the same source. The cloud build compiles from scratch with `javac`. On the
laptop, `api/target/classes` is probably also written by VS Code's Java extension, whose compiler
emits different line tables. Quote the cloud figures.

## Resume lines (cloud figures)

- Cut leaderboard p95 latency **7.5× (216 → 29 ms)** and raised throughput **6.9× (441 → 3,058 req/s)** with a Redis cache, removing its database query entirely (k6, 50 concurrent users, median of 3 runs).
- Built a submission pipeline on a transactional outbox and Kafka that **lost 0 and duplicated 0 of 100 verdicts** through a 63 s Kafka outage; failed events retried 3× and then dead-lettered.
- Profiled the Docker-sandboxed judge end to end (**2.4 s p50** submit → live verdict over SSE) and traced **59% of it to per-test container lifecycle**; scaling Kafka consumers raised throughput **19 → 37 verdicts/min**.
- Load-tested the judge and found a race in which **22% of submissions were judged twice** with 2 consumer threads; root-caused to Kafka poll-interval evictions and shared container names, reproduced on two machines.
- Real-time verdicts across 2 API instances (**20/20 on both**, 13 ms p95 skew); **146 backend tests** (unit + Testcontainers) and 34 frontend tests in CI, 69% line coverage.
