# DivZero benchmark results: before and after the judge redesign (2026-12-17)

Old and new `api/` code, measured with the same harness on GitHub-hosted runners.

- **Before:** commit `1653ead`. One container per test, 500-record Kafka polls, an outbox relay that
  waited for each acknowledgement in turn.
- **After:** commit `3e00add`. One sandbox per submission, one record per poll, a batched relay.
- **Run:** [GitHub Actions 50048196230](https://github.com/adityasinghmann/divzero/actions/runs/50048196230).
  Raw outputs: [`results-cloud/`](results-cloud/). Generated tables:
  [comparison](results-cloud/COMPARISON.md), [before](results-cloud/baseline/TABLES.md),
  [after](results-cloud/current/TABLES.md).

Every number was measured. The laptop run that first found these problems is in [RESULTS.md](RESULTS.md).

## Method

Hosted runners have 4 vCPUs and about 16 GB of RAM, but the CPU model varies from job to job. Each
scenario therefore measured both versions **on the same runner**, one after the other (before first),
each on a freshly seeded stack. Compare the two columns of a row, not one row with another.

| Scenario | CPU (both versions) |
|---|---|
| Submit to verdict, Kafka outage | AMD EPYC 9V74 |
| Judge throughput | AMD EPYC 7763 |
| Submit path and outbox relay | Intel Xeon Platinum 8573C |
| Read endpoints | AMD EPYC 9V45 |

Heaps, seed data, rate limit, cache TTLs and the 3 Kafka partitions are identical for both. Values are
the median of 3 runs unless stated otherwise.

## Results

| | Before | After | Gain |
|---|---:|---:|---:|
| **Submit to live verdict**, 10 tests, p50 (n = 15) | 2,764 ms | **610 ms** | **4.5×** |
| of which container overhead, p50 | 1,636 ms | 111 ms | 14.7× |
| **Correct verdicts/min**, 1 judge thread | 20.1 | **82.3** | **4.1×** |
| Correct verdicts/min, 2 threads | 26.9 | 107.1 | 4.0× |
| Correct verdicts/min, 4 threads (3 working) | 40.5 | **136.9** | 3.4× |
| **Judged twice**, 2 threads | 134 of 600 | **0 of 600** | |
| **Correct solutions recorded as Compilation Error**, 2 threads | 14 of 600 | **0 of 600** | |
| **Outbox relay lag** under load, p50 / max | 53.5 s / 113.5 s | **0.53 s / 4.5 s** | 101× / 25× |
| `POST /submit-code`, 50 VUs | 1,113 req/s, p95 80.7 ms | 1,353 req/s, p95 70.7 ms | 1.2× |
| SQL statements per submission | 9 | 7 | |
| `GET view-problem`, cached, 50 VUs | 2,038 req/s, p95 54.7 ms | **4,314 req/s, p95 24.9 ms** | 2.1× |
| `GET view-problems`, cached, 50 VUs | 2,788 req/s | 2,932 req/s | 1.1× |
| `GET leaderboard`, cached, 50 VUs | 3,972 req/s | 3,993 req/s | none |
| Kafka down 63 s, 100 submissions: last verdict after it returned | 283 s | 68 s | 4.2× |
| of which lost / duplicated | 0 / 0 | 0 / 0 | |

Checks on the new code only:

| | |
|---|---|
| Redis cache on the leaderboard, off → on | p95 173.0 → 23.2 ms (**7.5×**), 560 → 3,993 req/s (**7.1×**), 1 → 0 SQL statements |
| Redis cache on `view-problem`, off → on (interleaved) | p95 66.3 → 24.9 ms (2.7×), 1,506 → 4,314 req/s (2.9×) |
| API tests | **168 of 168 passed**, none skipped, 128 s |
| Coverage | lines **84.5%** (1,383 / 1,637), branches 69.1% (358 / 518) |
| Two API instances, 20 submissions | verdict delivered on both, 20 / 20; skew p50 6.4 ms, max 68.9 ms |
| Forced listener failure | 3 attempts about 2 s apart, then 1 record on the dead-letter topic |
| Rate limiter | 11th submission → 429; 30 at once → exactly 10 accepted |

## What changed, and why it helped

- **One sandbox per submission.** Ten tests used to cost eleven container lifecycles. Now there are two
  containers, and the execution sandbox starts while g++ is running. The compiler also gets 1 CPU
  instead of 0.5 (compile p50 580 → 326 ms), which is part of the gain.
- **One record per poll.** A backlog polled 500 at a time outlasted `max.poll.interval.ms`; the
  consumer was evicted mid-judgement and another thread repeated the work. Evictions went from 2 in
  most runs to 0 in every run.
- **Container names per attempt.** Overlapping attempts shared a name, Docker refused the second, and
  the refusal was reported to the user as a Compilation Error.
- **Batched acknowledgements in the relay.** The old relay published 826 events/s while submissions
  arrived faster, so its backlog grew to nearly two minutes. The new one stays within seconds: in two of
  the three 50-user runs a small backlog (490 and 2,167 rows) was left when the load stopped.
- **A separate cache entry without the hidden tests** for `view-problem`. The old entry carried all ten
  tests to every reader and then dropped seven.

## Limits of these numbers

- **The host is now the bottleneck.** At 3 working threads the CPU is 91% busy. Doubling the partitions
  did not help: 126.2 verdicts/min at 4 threads and 138.8 at 6, with 6 partitions.
- The submit-to-verdict figures are one submission at a time on an idle judge. With n = 15 the p95 is
  simply the slowest sample (5,371 → 879 ms), so quote the p50.
- The double judging and wrong verdicts appeared only with 2 judge threads. The old code's default was 1
  thread, where neither version produced any.
- A Time Limit Exceeded verdict gained little (2,949 → 2,534 ms), because 2,000 ms of it is the limit
  itself.
- The per-test time is measured differently: before it was the container's run time, now it is the
  judge's clock around the program. The end-to-end times are not affected.
- The "before" version always ran first, so any effect of order would not cancel out. Every scenario
  restarts and warms up its stack.
- These are 4-vCPU cloud machines with load generator, database, broker and judge on one host. They
  are not a capacity estimate for a production deployment.

## Correction to the 2026-12-14 write-up

The previous version of this file said all its scenarios ran on an AMD EPYC 9V45. The recorded
environments show three CPU models (9V45, 9V74 and 7763). Its before/after ratios within one scenario
were unaffected, but that is why both versions now share a runner. It remains in git history
(`1653ead`).

## Resume lines

- Cut submit-to-verdict latency **4.5× (2.8 s → 0.6 s p50)** and raised judge throughput **4× (20 → 82 verdicts/min per worker thread)** by redesigning the Docker sandbox from one container per test to one per submission.
- Found by load testing, and fixed, a Kafka consumer race that, with two worker threads, **judged 22% of submissions twice** and mislabelled correct solutions; **0 of 600** after the fix, with a regression test.
- Built a transactional outbox with batched Kafka publishing: **0 of 100 submissions lost or duplicated** through a 63 s broker outage, and median relay lag under load cut from **54 s to 0.5 s**.
- Cut leaderboard p95 latency **7.5× (173 → 23 ms)** and raised throughput **7× (560 → 3,993 req/s)** with a Redis cache (k6, 50 concurrent users).
- Hardened the C++ sandbox (no network, unprivileged, read-only, CPU/memory/PID limits) and tested it with real hostile programs; **168 backend tests, 84% line coverage**, run in GitHub Actions with Testcontainers.
