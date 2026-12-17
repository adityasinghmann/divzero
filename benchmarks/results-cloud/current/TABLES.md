
### cache

| endpoint | mode | req/s | p50 | p95 | p99 | error rate | SQL data stmts/req | all SQL stmts/req | Redis hits/req |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| problems | none | 2450 | 17.7 | 42.2 | 57.1 | 0.00% | 2.00 | 2.00 | 0.00 |
| problems | redis | 2946 | 14.5 | 34.2 | 47.7 | 0.00% | 1.00 | 1.00 | 1.00 |
| problem | none | 1435 | 31.7 | 70.4 | 93.3 | 0.00% | 3.00 | 3.00 | 0.00 |
| problem | redis | 4635 | 8.5 | 22.7 | 32.0 | 0.00% | 1.00 | 1.00 | 1.00 |
| leaderboard | none | 560 | 84.3 | 173.0 | 232.5 | 0.00% | 1.00 | 1.00 | 0.00 |
| leaderboard | redis | 3993 | 11.1 | 23.2 | 32.2 | 0.00% | 0.00 | 0.00 | 1.00 |

Per-run p95 (ms) / req/s:
- problems/none: 62.0 / 1834, 41.8 / 2463, 42.2 / 2450
- problems/redis: 48.8 / 2162, 34.2 / 2946, 33.8 / 2955
- problem/none: 72.4 / 1414, 70.4 / 1435, 69.5 / 1448
- problem/redis: 22.7 / 4635, 22.8 / 4604, 22.4 / 4711
- leaderboard/none: 174.6 / 551, 172.0 / 560, 173.0 / 563
- leaderboard/redis: 22.5 / 4063, 23.5 / 3905, 23.2 / 3993

Gain (none -> redis), medians:
- problems: p95 42.2 -> 34.2 ms (1.2x), p99 57.1 -> 47.7 ms (1.2x), req/s 2450 -> 2946 (1.2x), data stmts/req 2.00 -> 1.00
- problem: p95 70.4 -> 22.7 ms (3.1x), p99 93.3 -> 32.0 ms (2.9x), req/s 1435 -> 4635 (3.2x), data stmts/req 3.00 -> 1.00
- leaderboard: p95 173.0 -> 23.2 ms (7.5x), p99 232.5 -> 32.2 ms (7.2x), req/s 560 -> 3993 (7.1x), data stmts/req 1.00 -> 0.00

### recheck

| endpoint | mode | req/s | p50 | p95 | p99 | error rate | SQL data stmts/req | all SQL stmts/req | Redis hits/req |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| problems | none | 2473 | 17.7 | 41.2 | 55.9 | 0.00% | 2.00 | 2.00 | 0.00 |
| problems | redis | 2932 | 14.6 | 34.5 | 48.2 | 0.00% | 1.00 | 1.00 | 1.00 |
| problem | none | 1506 | 30.5 | 66.3 | 87.5 | 0.00% | 3.00 | 3.00 | 0.00 |
| problem | redis | 4314 | 9.1 | 24.9 | 36.3 | 0.00% | 1.00 | 1.00 | 1.00 |

Per-run p95 (ms) / req/s:
- problems/none: 41.2 / 2473, 41.0 / 2518, 42.1 / 2458
- problems/redis: 34.0 / 2940, 34.6 / 2881, 34.5 / 2932
- problem/none: 67.1 / 1494, 64.7 / 1536, 66.3 / 1506
- problem/redis: 24.3 / 4351, 24.9 / 4314, 25.3 / 4279

Gain (none -> redis), medians:
- problems: p95 41.2 -> 34.5 ms (1.2x), p99 55.9 -> 48.2 ms (1.2x), req/s 2473 -> 2932 (1.2x), data stmts/req 2.00 -> 1.00
- problem: p95 66.3 -> 24.9 ms (2.7x), p99 87.5 -> 36.3 ms (2.4x), req/s 1506 -> 4314 (2.9x), data stmts/req 3.00 -> 1.00

### submit

| VUs | req/s | p50 | p95 | p99 | max | error rate | SQL data stmts/req | all SQL stmts/req | outbox backlog at end |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 | 1212 | 13.7 | 32.8 | 48.5 | 464 | 0.00% | 7.00 | 7.00 | 0, 0, 0 |
|  | runs p95: 52.1, 32.8, 27.2 | | | | | | | | |
| 50 | 1353 | 32.9 | 70.7 | 108.2 | 672 | 0.00% | 7.00 | 7.00 | 0, 490, 2167 |
|  | runs p95: 71.4, 70.7, 67.2 | | | | | | | | |

### e2e


**AC** (n=15, verdicts: ['ACCEPTED'])

| phase | p50 | p95 | p99 | max | share of p50 total |
|---|---:|---:|---:|---:|---:|
| total | 610 | 879 | 879 | 879 | 100% |
| accept | 12 | 32 | 32 | 32 | 2% |
| queue_wait | 5 | 28 | 28 | 28 | 1% |
| judge_setup | 67 | 345 | 345 | 345 | 11% |
| container_ovh | 111 | 207 | 207 | 207 | 18% |
| compile | 326 | 487 | 487 | 487 | 54% |
| run | 30 | 38 | 38 | 38 | 5% |
| verdict_delivery | 21 | 42 | 42 | 42 | 3% |
| verdict_persist | 5 | 9 | 9 | 9 | 1% |
| verdict_publish | 16 | 37 | 37 | 37 | 3% |
| ovh_daemon_create_to_start | 177 | 376 | 376 | 376 | 29% |
| per_test_container_wall_ms | 3 | 4 | 4 | 4 | 0% |

median of per-run p50 totals: 597 ms (runs: 597, 713, 566)

**TLE** (n=15, verdicts: ['TIME_LIMIT_EXCEEDED'])

| phase | p50 | p95 | p99 | max | share of p50 total |
|---|---:|---:|---:|---:|---:|
| total | 2534 | 2703 | 2703 | 2703 | 100% |
| accept | 9 | 33 | 33 | 33 | 0% |
| queue_wait | 5 | 7 | 7 | 7 | 0% |
| judge_setup | 56 | 82 | 82 | 82 | 2% |
| container_ovh | 110 | 138 | 138 | 138 | 4% |
| compile | 312 | 411 | 411 | 411 | 12% |
| run | 2004 | 2046 | 2046 | 2046 | 79% |
| verdict_delivery | 20 | 31 | 31 | 31 | 1% |
| verdict_persist | 5 | 7 | 7 | 7 | 0% |
| verdict_publish | 15 | 25 | 25 | 25 | 1% |
| ovh_daemon_create_to_start | 190 | 250 | 250 | 250 | 7% |
| per_test_container_wall_ms | 2004 | 2046 | 2046 | 2046 | 79% |

median of per-run p50 totals: 2534 ms (runs: 2530, 2544, 2534)

### throughput

| run | verdicts/min | correct verdicts/min | steady (p10-p90) | drain s | wrong verdicts | judged twice | evictions | compile exit 125 | host-timeout TLE | sandboxes alive (mean) | useful share | create->start p50/p95 ms | VM CPU busy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| c1-p3-run1 | 79.98 | 79.98 | 82.14 | 150 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 1.73 | n/a | 106 / 149 | 51% |
| c1-p3-run2 | 82.26 | 82.26 | 83.83 | 146 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 1.76 | n/a | 106 / 142 | 49% |
| c1-p3-run3 | 82.99 | 82.99 | 84.45 | 145 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 1.77 | n/a | 105 / 150 | 49% |
| c2-p3-run1 | 104.82 | 104.82 | 111.37 | 114 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 2.70 | n/a | 125 / 196 | 66% |
| c2-p3-run2 | 107.57 | 107.57 | 112.93 | 112 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 2.77 | n/a | 126 / 198 | 66% |
| c2-p3-run3 | 107.05 | 107.05 | 112.62 | 112 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 2.69 | n/a | 125 / 199 | 64% |
| c4-p3-run1 | 134.45 | 134.45 | 142.57 | 89 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 4.86 | n/a | 184 / 301 | 91% |
| c4-p3-run2 | 136.94 | 136.94 | 144.49 | 88 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 5.04 | n/a | 176 / 339 | 93% |
| c4-p3-run3 | 139.81 | 139.81 | 147.18 | 86 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 4.97 | n/a | 175 / 288 | 91% |
| c4-p6-run1 | 125.50 | 125.50 | 137.31 | 96 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 5.44 | n/a | 234 / 417 | 92% |
| c4-p6-run2 | 126.22 | 126.22 | 141.43 | 95 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 5.39 | n/a | 248 / 418 | 89% |
| c4-p6-run3 | 128.72 | 128.72 | 141.07 | 93 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 5.34 | n/a | 231 / 412 | 88% |
| c6-p6-run1 | 133.78 | 133.78 | 142.42 | 90 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 9.31 | n/a | 451 / 689 | 98% |
| c6-p6-run2 | 138.78 | 138.78 | 147.66 | 86 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 8.79 | n/a | 400 / 695 | 98% |
| c6-p6-run3 | 139.10 | 139.10 | 147.55 | 86 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 9.71 | n/a | 446 / 660 | 98% |

| config | runs | verdicts/min (median) | correct verdicts/min (median) | per run | wrong verdicts (total) | judged twice (total) | lost | duplicate SSE verdicts |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| c1-p3 | 3 | 82.26 | 82.26 | 79.98, 82.26, 82.99 | 0 | 0 | 0 | 0 |
| c2-p3 | 3 | 107.05 | 107.05 | 104.82, 107.57, 107.05 | 0 | 0 | 0 | 0 |
| c4-p3 | 3 | 136.94 | 136.94 | 134.45, 136.94, 139.81 | 0 | 0 | 0 | 0 |
| c4-p6 | 3 | 126.22 | 126.22 | 125.50, 126.22, 128.72 | 0 | 0 | 0 | 0 |
| c6-p6 | 3 | 138.78 | 138.78 | 133.78, 138.78, 139.10 | 0 | 0 | 0 | 0 |
