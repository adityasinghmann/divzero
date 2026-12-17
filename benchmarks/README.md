# DivZero benchmarks

Everything needed to reproduce [RESULTS.md](RESULTS.md). Nothing under `api/` is modified: the
benchmark builds the jar from the working tree and runs it with an extra, opt-in Spring profile.

## Layout

| Path | What it is |
|---|---|
| `docker-compose.bench.yml` | Overlay on the repo's `docker-compose.yml`: isolated project `divzero-bench`, bench image, capped heaps, `pg_stat_statements`, optional second API instance (`--profile multi`) |
| `config/application-bench.yml` | The `bench` Spring profile (loaded via `spring.config.additional-location`) |
| `bench-support/` | Bench-only Spring hooks, compiled separately and added with `-Dloader.path` (listener concurrency, cache off). Inert without the `bench` profile |
| `docker/Dockerfile.api-bench` | Same runtime as `api/Dockerfile`, started through `PropertiesLauncher` |
| `seed/` | 200 users and 50 problems × 10 tests through the real API, 5,000 historical submissions in SQL |
| `programs/` | C++ sources that get submitted (reference solutions, TLE, compile error) |
| `k6/` | Load scripts for the read endpoints and `submit-code` |
| `scripts/` | Scenario runners, Python clients (stdlib only) and analysers |
| `results/` | Raw outputs of every run |

## Running

Requirements: Docker (Compose v2.24+), JDK 17, Maven, Git Bash on Windows (or any POSIX shell).
k6 and Python run as containers (`grafana/k6:0.54.0`, `python:3.12-alpine`) inside the compose
network, so they reach `api:3000` directly and share the Docker VM's clock with the application
logs and docker events.

```bash
benchmarks/scripts/setup.sh --fresh          # build jar + image, start the stack, seed
benchmarks/scripts/record-env.sh             # results/environment.txt
benchmarks/scripts/run-all.sh                # every scenario in order (several hours)
benchmarks/scripts/run-all.sh e2e throughput # or a subset
python benchmarks/scripts/aggregate.py       # tables for RESULTS.md
```

Steps: `cache` and `recheck` (item 1; `recheck` interleaves the modes with 60 s warm-ups), `submit` (2),
`e2e` (3), `throughput` (4), `outage`, `dlt`, `multi` (5a–c), `ratelimit` (7), `tests` (8). Item 6
(hostile-program sandbox tests) is not part of this harness.

Before re-running a scenario, make sure no client container from an interrupted run is still alive
(`docker ps --filter ancestor=python:3.12-alpine`). Stopping the shell does not stop the container,
and an orphan invalidated four throughput runs in the original session.

`results/` is about 77 MB, mostly docker-events and judge-log captures (`*-events.jsonl`,
`*-judge-logs.txt`, `logs.txt`). Keep or drop them as you see fit before committing; the tables in
RESULTS.md only need the `*.json` summaries.

Tear down: `docker compose -p divzero-bench -f docker-compose.yml -f benchmarks/docker-compose.bench.yml --profile multi down -v`.
This only removes the `divzero-bench` containers and volumes, never the dev stack's.

## Running on GitHub Actions

`.github/workflows/benchmarks.yml` runs everything on GitHub-hosted runners, one per scenario. Push a
branch named `bench/<anything>`, or start it from the Actions tab.

- **compare** jobs run `scripts/run-compare.sh`: the baseline's `api/` (a git ref, `1653ead` by default)
  and the branch's, one after the other on the same runner. Runners differ in CPU model, so numbers
  from two separate jobs are not comparable.
- **checks** jobs run the pass/fail scenarios and the test suite on the branch only.
- **collect** builds the tables (`scripts/aggregate.py`, `scripts/compare.py`) and commits them to
  `results-cloud/` on the same branch. Raw logs and docker-event captures stay in the run's artifacts
  for 30 days.

Latest results: [RESULTS-CLOUD.md](RESULTS-CLOUD.md).

## Bench-only switches

| Variable | Effect | Production value |
|---|---|---|
| `BENCH_CACHE_MODE=none` | Replaces the app's `RedisCacheManager` with `NoOpCacheManager` | `redis` |
| `BENCH_SPRING_CACHE_TYPE=none` | Sets `spring.cache.type=none`. Has **no effect** on its own: `CacheConfig` declares its own `CacheManager`, so Boot never reads the property (see `results/cache/spring-cache-type-none-check.txt`) | `redis` |
| `BENCH_JUDGE_LISTENER_CONCURRENCY=N` | Consumer threads for the judge listener. Overrides `JUDGE_CONCURRENCY`, and also works on versions that predate it | unset (`JUDGE_CONCURRENCY`, default 1) |
| `RATE_LIMIT_SUBMISSIONS_PER_WINDOW` | Raised only during the submit-path test | 10 |
| `KAFKA_TOPIC_PARTITIONS` | Topic partitions (caps useful listener concurrency) | 3 |
