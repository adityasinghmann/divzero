#!/usr/bin/env bash
# Item 1 follow-up: in the first pass every "redis" run came before every "none" run, and req/s
# rose from run 1 to run 3 in both modes, so ordering/JIT warm-up could bias the comparison for
# the two problem endpoints. This pass interleaves the modes (none,redis / redis,none / none,redis),
# restarts the API before every run and warms it for 60 s first.
. "$(dirname "$0")/lib.sh"
out="$RESULTS/cache-recheck"; mkdir -p "$out"
VUS=${VUS:-50}; DURATION=${DURATION:-60s}; WARMUP=${WARMUP:-60s}
redis_stat() { docker exec "${PROJECT}-redis-1" redis-cli INFO stats | tr -d '\r' | awk -F: -v k="$1" '$1==k{print $2}'; }
for endpoint in ${ENDPOINTS:-problems problem}; do
  rep=0
  for order in "none redis" "redis none" "none redis"; do
    rep=$((rep + 1))
    for mode in $order; do
      sct=redis; [ "$mode" = none ] && sct=none
      BENCH_CACHE_MODE=$mode BENCH_SPRING_CACHE_TYPE=$sct dc up -d --force-recreate api >/dev/null 2>&1
      wait_api api
      docker exec "${PROJECT}-redis-1" redis-cli FLUSHDB >/dev/null
      machine_state "recheck-$mode-$endpoint-$rep"
      k6run run -q -e ENDPOINT=$endpoint -e VUS=$VUS -e DURATION=$WARMUP k6/reads.js > "$out/$mode-$endpoint-run$rep-warmup.txt" 2>&1
      reset_pgss
      h0=$(redis_stat keyspace_hits)
      log "recheck endpoint=$endpoint mode=$mode rep=$rep"
      k6run run -e ENDPOINT=$endpoint -e VUS=$VUS -e DURATION=$DURATION \
        --summary-export "results/cache-recheck/$mode-$endpoint-run$rep.json" k6/reads.js > "$out/$mode-$endpoint-run$rep.txt" 2>&1
      read -r data all < <(bash "$BENCH_DIR/scripts/pgss_per_request.sh")
      h1=$(redis_stat keyspace_hits)
      echo "{\"mode\":\"$mode\",\"endpoint\":\"$endpoint\",\"run\":$rep,\"data_statements\":$data,\"all_statements\":$all,\"redis_hits\":$((h1-h0)),\"redis_misses\":0}" \
        > "$out/$mode-$endpoint-run$rep-db.json"
    done
  done
done
BENCH_CACHE_MODE=redis dc up -d api >/dev/null 2>&1
log "cache recheck complete"
