
### cache

| endpoint | mode | req/s | p50 | p95 | p99 | error rate | SQL data stmts/req | all SQL stmts/req | Redis hits/req |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|

Per-run p95 (ms) / req/s:

Gain (none -> redis), medians:

### submit

| VUs | req/s | p50 | p95 | p99 | max | error rate | SQL data stmts/req | all SQL stmts/req | outbox backlog at end |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|

### e2e


**AC** (n=15, verdicts: ['ACCEPTED'])

| phase | p50 | p95 | p99 | max | share of p50 total |
|---|---:|---:|---:|---:|---:|
| total | 2421 | 2723 | 2723 | 2723 | 100% |
| accept | 13 | 38 | 38 | 38 | 1% |
| queue_wait | 5 | 16 | 16 | 16 | 0% |
| judge_setup | 46 | 73 | 73 | 73 | 2% |
| container_ovh | 1426 | 1662 | 1662 | 1662 | 59% |
| compile | 548 | 698 | 698 | 698 | 23% |
| run | 331 | 382 | 382 | 382 | 14% |
| verdict_delivery | 40 | 51 | 51 | 51 | 2% |
| verdict_persist | 26 | 35 | 35 | 35 | 1% |
| verdict_publish | 13 | 18 | 18 | 18 | 1% |
| ovh_daemon_create_to_start | 844 | 973 | 973 | 973 | 35% |
| per_test_container_wall_ms | 211 | 239 | 239 | 239 | 9% |

median of per-run p50 totals: 2412 ms (runs: 2412, 2358, 2484)

**TLE** (n=15, verdicts: ['TIME_LIMIT_EXCEEDED'])

| phase | p50 | p95 | p99 | max | share of p50 total |
|---|---:|---:|---:|---:|---:|
| total | 2866 | 3188 | 3188 | 3188 | 100% |
| accept | 15 | 76 | 76 | 76 | 1% |
| queue_wait | 5 | 10 | 10 | 10 | 0% |
| judge_setup | 48 | 66 | 66 | 66 | 2% |
| container_ovh | 215 | 294 | 294 | 294 | 8% |
| compile | 502 | 710 | 710 | 710 | 18% |
| run | 2035 | 2090 | 2090 | 2090 | 71% |
| verdict_delivery | 37 | 52 | 52 | 52 | 1% |
| verdict_persist | 23 | 32 | 32 | 32 | 1% |
| verdict_publish | 12 | 20 | 20 | 20 | 0% |
| ovh_daemon_create_to_start | 151 | 195 | 195 | 195 | 5% |
| per_test_container_wall_ms | 1378 | 1532 | 1532 | 1532 | 48% |

median of per-run p50 totals: 2868 ms (runs: 2905, 2868, 2853)

### throughput

| run | verdicts/min | correct verdicts/min | steady (p10-p90) | drain s | wrong verdicts | judged twice | evictions | compile exit 125 | host-timeout TLE | sandboxes alive (mean) | useful share | create->start p50/p95 ms | VM CPU busy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| c1-p3-run1 | 18.88 | 18.88 | 19.01 | 636 | 0 {'ACCEPTED': 200} | 0 | 2 | 0 | 0 | 0.76 | 53% | 92 / 122 | 41% |
| c1-p3-run2 | 19.10 | 19.10 | 19.15 | 628 | 0 {'ACCEPTED': 200} | 0 | 2 | 0 | 0 | 0.77 | 53% | 91 / 120 | 40% |
| c1-p3-run3 | 19.81 | 19.81 | 19.97 | 606 | 0 {'ACCEPTED': 200} | 0 | 2 | 0 | 0 | 0.77 | 53% | 88 / 119 | 39% |
| c2-p3-run1 | 26.43 | 26.43 | 28.04 | 454 | 0 {'ACCEPTED': 200} | 40 | 2 | 0 | 0 | 1.21 | 53% | 103 / 144 | 61% |
| c2-p3-run2 | 37.28 | 28.89 | 34.60 | 322 | 45 {'ACCEPTED': 155, 'COMPILATION_ERROR': 45} | 45 | 2 | 45 | 0 | 1.34 | 53% | 103 / 140 | 58% |
| c2-p3-run3 | 37.31 | 28.54 | 34.61 | 322 | 47 {'COMPILATION_ERROR': 47, 'ACCEPTED': 153} | 47 | 2 | 47 | 0 | 1.32 | 53% | 103 / 139 | 57% |
| c4-p3-run1 | 37.36 | 37.36 | 39.70 | 321 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 2.05 | 53% | 124 / 176 | 75% |
| c4-p3-run2 | 37.27 | 35.97 | 38.89 | 322 | 7 {'COMPILATION_ERROR': 7, 'ACCEPTED': 193} | 9 | 2 | 7 | 0 | 2.03 | 53% | 126 / 181 | 74% |
| c4-p3-run3 | 37.90 | 37.90 | 38.97 | 317 | 0 {'ACCEPTED': 200} | 1 | 2 | 0 | 0 | 2.15 | 52% | 128 / 184 | 77% |

| config | runs | verdicts/min (median) | correct verdicts/min (median) | per run | wrong verdicts (total) | judged twice (total) | lost | duplicate SSE verdicts |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| c1-p3 | 3 | 19.10 | 19.10 | 18.88, 19.10, 19.81 | 0 | 0 | 0 | 0 |
| c2-p3 | 3 | 37.28 | 28.54 | 26.43, 37.28, 37.31 | 92 | 132 | 0 | 0 |
| c4-p3 | 3 | 37.36 | 37.36 | 37.36, 37.27, 37.90 | 7 | 10 | 0 | 0 |
