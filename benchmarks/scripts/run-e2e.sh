#!/usr/bin/env bash
# Item 3: submit -> final verdict over SSE, split into phases (see e2e_breakdown.py).
# Judge at its production setting (one listener thread), one submission in flight at a time.
. "$(dirname "$0")/lib.sh"
out="$RESULTS/e2e"; mkdir -p "$out"
RUNS=${RUNS:-3}; PER_RUN=${PER_RUN:-5}

dc up -d judge >/dev/null 2>&1
wait_log judge "divzero-judge-workers: partitions assigned"

log "warmup (discarded): 2 AC + 1 TLE"
py scripts/e2e.py ac 2 e2e/warmup-ac.json 190 > "$out/warmup.txt" 2>&1
py scripts/e2e.py tle 1 e2e/warmup-tle.json 195 >> "$out/warmup.txt" 2>&1

for run in $(seq 1 "$RUNS"); do
  machine_state "e2e-run$run"
  since=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  samplers_start events
  log "e2e run $run: $PER_RUN AC then $PER_RUN TLE"
  py scripts/e2e.py ac "$PER_RUN" "e2e/run$run-ac.json" $((run * 20)) | tee "$out/run$run-console.txt"
  py scripts/e2e.py tle "$PER_RUN" "e2e/run$run-tle.json" $((run * 20 + 10)) | tee -a "$out/run$run-console.txt"
  sleep 2
  samplers_stop "$out/run$run"
  dc logs --no-color --since "$since" api judge > "$out/run$run-logs.txt" 2>&1
  py scripts/e2e_breakdown.py "/bench/results/e2e/run$run-breakdown.json" "/bench/results/e2e/run$run-logs.txt" \
    "/bench/results/e2e/run$run-events.jsonl" "/bench/results/e2e/run$run-ac.json" "/bench/results/e2e/run$run-tle.json" \
    | tee "$out/run$run-breakdown.txt"
done
log "e2e runs complete"
