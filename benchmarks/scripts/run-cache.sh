#!/usr/bin/env bash
# Item 1: cache impact on GET view-problems, view-problem and leaderboard.
#   benchmarks/scripts/run-cache.sh [modes...]     (default: redis none)
# redis = production behaviour, cache warm; none = bench.cache-mode=none (NoOpCacheManager).
. "$(dirname "$0")/lib.sh"
if [ $# -gt 0 ]; then modes=("$@"); else modes=(redis none); fi
VUS=${VUS:-50}; DURATION=${DURATION:-60s}; WARMUP=${WARMUP:-15s}; RUNS=${RUNS:-3}
out="$RESULTS/cache"; mkdir -p "$out"

redis_stat() { docker exec "${PROJECT}-redis-1" redis-cli INFO stats | tr -d '\r' | awk -F: -v k="$1" '$1==k{print $2}'; }

for mode in "${modes[@]}"; do
  log "mode=$mode: restarting api"
  # none: spring.cache.type=none as requested, plus the bench hook that actually installs
  # NoOpCacheManager (spring.cache.type alone is ignored; see results/cache/spring-cache-type-none-check.txt).
  sct=redis; [ "$mode" = none ] && sct=none
  BENCH_CACHE_MODE=$mode BENCH_SPRING_CACHE_TYPE=$sct dc up -d api >/dev/null 2>&1
  wait_api api
  docker exec "${PROJECT}-redis-1" redis-cli FLUSHDB >/dev/null   # cache keys only live in db 0
  dc logs --no-color api 2>&1 | grep -E '\[bench\]|profile is active' | sed -E 's/^[^|]*\| //' > "$out/$mode-api-startup.txt" || true
  for endpoint in problems problem leaderboard; do
    machine_state "cache-$mode-$endpoint"
    log "mode=$mode endpoint=$endpoint: warmup $WARMUP"
    k6run run -q -e ENDPOINT=$endpoint -e VUS=$VUS -e DURATION=$WARMUP k6/reads.js > "$out/$mode-$endpoint-warmup.txt" 2>&1
    for run in $(seq 1 "$RUNS"); do
      reset_pgss
      h0=$(redis_stat keyspace_hits); m0=$(redis_stat keyspace_misses)
      log "mode=$mode endpoint=$endpoint run=$run"
      k6run run -e ENDPOINT=$endpoint -e VUS=$VUS -e DURATION=$DURATION \
        --summary-export "results/cache/$mode-$endpoint-run$run.json" k6/reads.js > "$out/$mode-$endpoint-run$run.txt" 2>&1
      read -r data all < <(bash "$BENCH_DIR/scripts/pgss_per_request.sh" "$out/$mode-$endpoint-run$run-pgss.txt")
      h1=$(redis_stat keyspace_hits); m1=$(redis_stat keyspace_misses)
      echo "{\"mode\":\"$mode\",\"endpoint\":\"$endpoint\",\"run\":$run,\"data_statements\":$data,\"all_statements\":$all,\"redis_hits\":$((h1-h0)),\"redis_misses\":$((m1-m0))}" \
        > "$out/$mode-$endpoint-run$run-db.json"
      sleep 5
    done
  done
done
machine_state "cache-done"
log "cache runs complete"
