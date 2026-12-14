#!/usr/bin/env bash
# Item 2: latency of POST /api/submit-code alone (asynchronous accept) at 20 and 50 VUs.
# The judge is stopped so nothing downstream competes for the machine, and the per-user limit is
# raised for this test only (the Redis INCR still runs on every request; only its threshold
# changes). Afterwards the benchmark's QUEUED rows are deleted and the judge's consumer group is
# moved past them, so later scenarios start from the seeded state.
. "$(dirname "$0")/lib.sh"
out="$RESULTS/submit"; mkdir -p "$out"
LEVELS=${LEVELS:-"20 50"}; RUNS=${RUNS:-3}; DURATION=${DURATION:-60s}; WARMUP=${WARMUP:-10s}

log "stopping judge; raising the rate limit on api for this test"
dc stop judge >/dev/null 2>&1
RATE_LIMIT_SUBMISSIONS_PER_WINDOW=1000000000 dc up -d api >/dev/null 2>&1
wait_api api
start_utc=$(pgval "SELECT now()::timestamp(3)")
echo "$start_utc" > "$out/start-utc.txt"

for vus in $LEVELS; do
  machine_state "submit-$vus"
  k6run run -q -e VUS=$vus -e DURATION=$WARMUP k6/submit.js > "$out/vus$vus-warmup.txt" 2>&1
  for run in $(seq 1 "$RUNS"); do
    reset_pgss
    log "submit vus=$vus run=$run"
    k6run run -e VUS=$vus -e DURATION=$DURATION --summary-export "results/submit/vus$vus-run$run.json" k6/submit.js \
      > "$out/vus$vus-run$run.txt" 2>&1
    read -r data all < <(bash "$BENCH_DIR/scripts/pgss_per_request.sh" "$out/vus$vus-run$run-pgss.txt")
    pending=$(pgval "SELECT count(*) FROM \"SubmissionOutbox\" WHERE \"publishedAt\" IS NULL AND \"abandonedAt\" IS NULL")
    echo "{\"vus\":$vus,\"run\":$run,\"data_statements\":$data,\"all_statements\":$all,\"outbox_pending_at_end\":$pending}" \
      > "$out/vus$vus-run$run-db.json"
    sleep 5
  done
done
machine_state "submit-done"

log "waiting for the outbox relay to drain"
for i in $(seq 1 600); do
  pending=$(pgval "SELECT count(*) FROM \"SubmissionOutbox\" WHERE \"publishedAt\" IS NULL AND \"abandonedAt\" IS NULL")
  [ "$pending" = 0 ] && break
  sleep 2
done
# Relay throughput while the load ran: published rows per second, per minute bucket.
pg -c "SELECT count(*) AS rows, min(\"createdAt\") AS first_created, max(\"publishedAt\") AS last_published,
              round(extract(epoch FROM max(\"publishedAt\") - min(\"createdAt\"))::numeric, 1) AS span_s,
              round(percentile_cont(0.5) WITHIN GROUP (ORDER BY extract(epoch FROM \"publishedAt\" - \"createdAt\")) ::numeric * 1000, 1) AS p50_relay_lag_ms,
              round(percentile_cont(0.95) WITHIN GROUP (ORDER BY extract(epoch FROM \"publishedAt\" - \"createdAt\")) ::numeric * 1000, 1) AS p95_relay_lag_ms,
              round(max(extract(epoch FROM \"publishedAt\" - \"createdAt\"))::numeric * 1000, 1) AS max_relay_lag_ms,
              count(*) FILTER (WHERE \"abandonedAt\" IS NOT NULL) AS abandoned
       FROM \"SubmissionOutbox\" WHERE \"createdAt\" >= '$start_utc'::timestamp AT TIME ZONE 'UTC';" | tee "$out/outbox-relay.txt"

log "cleaning up benchmark submissions"
set +e +o pipefail   # cleanup must always reach the judge restart
pg -c "DELETE FROM \"Submission\" WHERE \"time\" >= '$start_utc' AND status = 'QUEUED' AND id NOT LIKE 'seed%';" | tee "$out/cleanup.txt"
pg -c 'VACUUM ANALYZE "Submission";'     # VACUUM cannot share a transaction block: one per call
pg -c 'VACUUM ANALYZE "SubmissionOutbox";'
reset_judge_offsets 2>&1 | tee -a "$out/cleanup.txt"   # the judge was stopped at the start

log "restoring api defaults and restarting judge"
dc up -d api >/dev/null 2>&1
dc start judge >/dev/null 2>&1
wait_api api
log "submit runs complete"
