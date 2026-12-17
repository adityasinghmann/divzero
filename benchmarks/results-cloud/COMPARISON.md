| Metric (median) | Baseline | Current | Gain |
|---|---:|---:|---:|
| Submit to live verdict, Accepted, p50 | 2,764 ms | 610 ms | 4.5x |
| Submit to live verdict, Accepted, p95 | 5,371 ms | 879 ms | 6.1x |
| Submit to live verdict, Time Limit Exceeded, p50 | 2,949 ms | 2,534 ms | 1.2x |
| Submit to live verdict, Time Limit Exceeded, p95 | 3,162 ms | 2,703 ms | 1.2x |
| - Accepted p50, phase `judge_setup` | 53 ms | 67 ms | 0.8x |
| - Accepted p50, phase `compile` | 580 ms | 326 ms | 1.8x |
| - Accepted p50, phase `container_ovh` | 1,636 ms | 111 ms | 14.7x |
| - Accepted p50, phase `run` | 371 ms | 30 ms | 12.4x |
| - Accepted p50, phase `verdict_delivery` | 37 ms | 21 ms | 1.8x |
| Correct verdicts/min, c1-p3 | 20.1 | 82.3 | 4.1x |
| - wrong verdicts of 600 / 600, c1-p3 | 0 | 0 |  |
| - judged twice of 600 / 600, c1-p3 | 0 | 0 |  |
| Correct verdicts/min, c2-p3 | 26.9 | 107.1 | 4.0x |
| - wrong verdicts of 600 / 600, c2-p3 | 14 | 0 |  |
| - judged twice of 600 / 600, c2-p3 | 134 | 0 |  |
| Correct verdicts/min, c4-p3 | 40.5 | 136.9 | 3.4x |
| - wrong verdicts of 600 / 600, c4-p3 | 0 | 0 |  |
| - judged twice of 600 / 600, c4-p3 | 0 | 0 |  |
| POST /submit-code, 20 VUs, req/s | 1,052 | 1,212 | 1.2x |
| - p95, 20 VUs | 35.3 ms | 32.8 ms | 1.1x |
| - SQL statements per request, 20 VUs | 9.00 | 7.00 | 1.3x |
| POST /submit-code, 50 VUs, req/s | 1,113 | 1,353 | 1.2x |
| - p95, 50 VUs | 80.7 ms | 70.7 ms | 1.1x |
| - SQL statements per request, 50 VUs | 9.00 | 7.00 | 1.3x |
| Outbox relay, events/s | 826 | 1,110 | 1.3x |
| - relay lag p50 | 53,527 ms | 529 ms | 101.1x |
| - relay lag max | 113,541 ms | 4,457 ms | 25.5x |
| GET problem (cached), req/s | 2,038 | 4,314 | 2.1x |
| - p95, problem | 54.7 ms | 24.9 ms | 2.2x |
| GET problems (cached), req/s | 2,788 | 2,932 | 1.1x |
| - p95, problems | 36.7 ms | 34.5 ms | 1.1x |
| GET leaderboard (cached), req/s | 3,972 | 3,993 | 1.0x |
| - p95, leaderboard | 23.2 ms | 23.2 ms | 1.0x |
| Kafka outage: last of 100 verdicts after the broker returned | 283.0 s | 68.2 s | 4.2x |

Kafka outage, baseline: {'submitted': 100, 'accepted_202': 100, 'verdict_received': 100, 'no_verdict': 0, 'more_than_one_terminal_event': 0, 'verdict_counts': {'ACCEPTED': 100}}

Kafka outage, current: {'submitted': 100, 'accepted_202': 100, 'verdict_received': 100, 'no_verdict': 0, 'more_than_one_terminal_event': 0, 'verdict_counts': {'ACCEPTED': 100}}
