
### cache

| endpoint | mode | req/s | p50 | p95 | p99 | error rate | SQL data stmts/req | all SQL stmts/req | Redis hits/req |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| problems | none | 2440 | 17.8 | 42.4 | 58.3 | 0.00% | 2.00 | 2.00 | 0.00 |
| problems | redis | 2918 | 14.9 | 35.5 | 50.2 | 0.00% | 1.00 | 1.00 | 1.00 |
| problem | none | 1612 | 28.6 | 61.8 | 82.0 | 0.00% | 3.00 | 3.00 | 0.00 |
| problem | redis | 2171 | 19.8 | 51.5 | 72.3 | 0.00% | 1.00 | 1.00 | 1.00 |
| leaderboard | none | 581 | 81.9 | 167.7 | 227.7 | 0.00% | 1.00 | 1.00 | 0.00 |
| leaderboard | redis | 3972 | 11.1 | 23.2 | 31.8 | 0.00% | 0.00 | 0.00 | 1.00 |

Per-run p95 (ms) / req/s:
- problems/none: 69.6 / 1634, 42.4 / 2440, 40.9 / 2520
- problems/redis: 39.0 / 2748, 35.4 / 2918, 35.5 / 2931
- problem/none: 61.3 / 1612, 61.8 / 1613, 62.9 / 1584
- problem/redis: 53.1 / 2125, 51.5 / 2171, 50.5 / 2205
- leaderboard/none: 163.6 / 585, 167.7 / 581, 173.8 / 559
- leaderboard/redis: 22.2 / 4163, 23.2 / 3972, 23.4 / 3922

Gain (none -> redis), medians:
- problems: p95 42.4 -> 35.5 ms (1.2x), p99 58.3 -> 50.2 ms (1.2x), req/s 2440 -> 2918 (1.2x), data stmts/req 2.00 -> 1.00
- problem: p95 61.8 -> 51.5 ms (1.2x), p99 82.0 -> 72.3 ms (1.1x), req/s 1612 -> 2171 (1.3x), data stmts/req 3.00 -> 1.00
- leaderboard: p95 167.7 -> 23.2 ms (7.2x), p99 227.7 -> 31.8 ms (7.2x), req/s 581 -> 3972 (6.8x), data stmts/req 1.00 -> 0.00

### recheck

| endpoint | mode | req/s | p50 | p95 | p99 | error rate | SQL data stmts/req | all SQL stmts/req | Redis hits/req |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| problems | none | 2339 | 18.6 | 44.3 | 60.5 | 0.00% | 2.00 | 2.00 | 0.00 |
| problems | redis | 2788 | 15.7 | 36.7 | 50.3 | 0.00% | 1.00 | 1.00 | 1.00 |
| problem | none | 1443 | 31.7 | 69.8 | 92.8 | 0.00% | 3.00 | 3.00 | 0.00 |
| problem | redis | 2038 | 21.2 | 54.7 | 76.3 | 0.00% | 1.00 | 1.00 | 1.00 |

Per-run p95 (ms) / req/s:
- problems/none: 42.1 / 2448, 44.8 / 2305, 44.3 / 2339
- problems/redis: 36.2 / 2830, 36.7 / 2788, 40.0 / 2566
- problem/none: 72.1 / 1413, 69.8 / 1443, 69.3 / 1452
- problem/redis: 54.7 / 2038, 54.0 / 2073, 55.2 / 2024

Gain (none -> redis), medians:
- problems: p95 44.3 -> 36.7 ms (1.2x), p99 60.5 -> 50.3 ms (1.2x), req/s 2339 -> 2788 (1.2x), data stmts/req 2.00 -> 1.00
- problem: p95 69.8 -> 54.7 ms (1.3x), p99 92.8 -> 76.3 ms (1.2x), req/s 1443 -> 2038 (1.4x), data stmts/req 3.00 -> 1.00

### submit

| VUs | req/s | p50 | p95 | p99 | max | error rate | SQL data stmts/req | all SQL stmts/req | outbox backlog at end |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 | 1052 | 16.6 | 35.3 | 50.1 | 272 | 0.00% | 9.00 | 9.00 | 16869, 28692, 37393 |
|  | runs p95: 63.1, 35.3, 33.6 | | | | | | | | |
| 50 | 1113 | 41.3 | 80.7 | 113.0 | 426 | 0.00% | 9.00 | 9.00 | 66098, 92170, 118548 |
|  | runs p95: 81.0, 80.7, 80.0 | | | | | | | | |

### e2e


**AC** (n=15, verdicts: ['ACCEPTED'])

| phase | p50 | p95 | p99 | max | share of p50 total |
|---|---:|---:|---:|---:|---:|
| total | 2764 | 5371 | 5371 | 5371 | 100% |
| accept | 11 | 47 | 47 | 47 | 0% |
| queue_wait | 6 | 10 | 10 | 10 | 0% |
| judge_setup | 53 | 310 | 310 | 310 | 2% |
| container_ovh | 1636 | 3576 | 3576 | 3576 | 59% |
| compile | 580 | 630 | 630 | 630 | 21% |
| run | 371 | 897 | 897 | 897 | 13% |
| verdict_delivery | 37 | 131 | 131 | 131 | 1% |
| verdict_persist | 24 | 26 | 26 | 26 | 1% |
| verdict_publish | 13 | 109 | 109 | 109 | 0% |
| ovh_daemon_create_to_start | 972 | 1749 | 1749 | 1749 | 35% |
| per_test_container_wall_ms | 236 | 458 | 458 | 458 | 9% |

median of per-run p50 totals: 2696 ms (runs: 2602, 3344, 2696)

**TLE** (n=15, verdicts: ['TIME_LIMIT_EXCEEDED'])

| phase | p50 | p95 | p99 | max | share of p50 total |
|---|---:|---:|---:|---:|---:|
| total | 2949 | 3162 | 3162 | 3162 | 100% |
| accept | 11 | 44 | 44 | 44 | 0% |
| queue_wait | 5 | 6 | 6 | 6 | 0% |
| judge_setup | 51 | 162 | 162 | 162 | 2% |
| container_ovh | 232 | 262 | 262 | 262 | 8% |
| compile | 537 | 820 | 820 | 820 | 18% |
| run | 2041 | 2076 | 2076 | 2076 | 69% |
| verdict_delivery | 32 | 50 | 50 | 50 | 1% |
| verdict_persist | 21 | 31 | 31 | 31 | 1% |
| verdict_publish | 11 | 20 | 20 | 20 | 0% |
| ovh_daemon_create_to_start | 158 | 198 | 198 | 198 | 5% |
| per_test_container_wall_ms | 1416 | 1537 | 1537 | 1537 | 48% |

median of per-run p50 totals: 2949 ms (runs: 2918, 2986, 2949)

### throughput

| run | verdicts/min | correct verdicts/min | steady (p10-p90) | drain s | wrong verdicts | judged twice | evictions | compile exit 125 | host-timeout TLE | sandboxes alive (mean) | useful share | create->start p50/p95 ms | VM CPU busy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| c1-p3-run1 | 19.94 | 19.94 | 20.15 | 602 | 0 {'ACCEPTED': 200} | 0 | 2 | 0 | 0 | 0.77 | 53% | 86 / 116 | 40% |
| c1-p3-run2 | 20.13 | 20.13 | 20.20 | 596 | 0 {'ACCEPTED': 200} | 0 | 2 | 0 | 0 | 0.77 | 53% | 86 / 116 | 39% |
| c1-p3-run3 | 20.23 | 20.23 | 20.36 | 593 | 0 {'ACCEPTED': 200} | 0 | 2 | 0 | 0 | 0.77 | 53% | 86 / 115 | 39% |
| c2-p3-run1 | 28.98 | 27.09 | 27.61 | 414 | 13 {'ACCEPTED': 187, 'COMPILATION_ERROR': 13} | 41 | 2 | 13 | 0 | 1.23 | 54% | 101 / 139 | 60% |
| c2-p3-run2 | 26.88 | 26.88 | 28.64 | 446 | 0 {'ACCEPTED': 200} | 38 | 2 | 0 | 0 | 1.23 | 55% | 99 / 134 | 60% |
| c2-p3-run3 | 23.77 | 23.65 | 24.20 | 505 | 1 {'COMPILATION_ERROR': 1, 'ACCEPTED': 199} | 55 | 2 | 1 | 0 | 1.05 | 54% | 100 / 136 | 56% |
| c4-p3-run1 | 36.13 | 36.13 | 40.14 | 332 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 1.91 | 52% | 121 / 181 | 70% |
| c4-p3-run2 | 40.62 | 40.62 | 40.73 | 295 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 2.20 | 52% | 123 / 182 | 77% |
| c4-p3-run3 | 40.53 | 40.53 | 40.98 | 296 | 0 {'ACCEPTED': 200} | 0 | 0 | 0 | 0 | 2.19 | 52% | 122 / 176 | 76% |

| config | runs | verdicts/min (median) | correct verdicts/min (median) | per run | wrong verdicts (total) | judged twice (total) | lost | duplicate SSE verdicts |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| c1-p3 | 3 | 20.13 | 20.13 | 19.94, 20.13, 20.23 | 0 | 0 | 0 | 0 |
| c2-p3 | 3 | 26.88 | 26.88 | 28.98, 26.88, 23.77 | 14 | 134 | 0 | 0 |
| c4-p3 | 3 | 40.53 | 40.53 | 36.13, 40.62, 40.53 | 0 | 0 | 0 | 0 |
