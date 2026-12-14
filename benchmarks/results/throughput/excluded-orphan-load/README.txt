EXCLUDED from RESULTS.md. These runs overlapped with an orphaned client from an aborted run
(started 04:42:24Z, ended 06:44:26Z) whose ~193 threads retried GET /api/submission-events for
deleted submissions about once a second each: ~190 extra requests/s and ~570 extra SQL queries/s
(pg_stat_statements: 648,126 User lookups in c1-p3-run2's 1,721 s, against a few thousand in a
clean run). The orphan also overwrote c1-p3-run1.json with its own summary (t0 = 04:42:24Z);
c1-p3-run1-console.txt holds the genuine run-1 summary.
  c1-p3-run1..3   fully overlapped     -> rerun cleanly
  c2-p3-run1      first ~6 of 20 min   -> one extra clean c=2 run
The correctness observations in these files (false TLE on host-side timeouts, consumer evictions,
double judging and container-name conflicts at c=2) do not depend on the extra read load and are
cited in RESULTS.md as observations, not as throughput figures.
