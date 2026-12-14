#!/usr/bin/env bash
# Item 4: verdicts per minute for 200 simultaneous submissions at judge listener concurrency
# 1, 2 and 4 (bench.judge-listener-concurrency). The submission topic has 3 partitions (the
# production default), so at most 3 listener threads can be busy; set PARTITIONS to change it.
#   LEVELS="1 2 4" RUNS=3 N=200 [PARTITIONS=3] benchmarks/scripts/run-throughput.sh
. "$(dirname "$0")/lib.sh"
out="$RESULTS/throughput"; mkdir -p "$out"
LEVELS=${LEVELS:-"1 2 4"}; RUNS=${RUNS:-3}; N=${N:-200}; PARTITIONS=${PARTITIONS:-3}
tag="p$PARTITIONS"

for c in $LEVELS; do
  log "judge concurrency=$c partitions=$PARTITIONS"
  KAFKA_TOPIC_PARTITIONS=$PARTITIONS BENCH_JUDGE_LISTENER_CONCURRENCY=$c dc up -d judge >/dev/null 2>&1
  [ "$PARTITIONS" = 3 ] || KAFKA_TOPIC_PARTITIONS=$PARTITIONS dc up -d api >/dev/null 2>&1
  wait_api api
  sleep 5
  wait_log judge "divzero-judge-workers: partitions assigned"
  sleep 10  # let every listener thread join the group
  dc logs --no-color judge 2>&1 | grep -E '\[bench\]|divzero-judge-workers: partitions (assigned|revoked)' \
    | sed -E 's/^[^|]*\| //' | tail -12 > "$out/c$c-$tag-assignment.txt"
  for run in $(seq 1 "$RUNS"); do
    name="c$c-$tag-run$run"
    # The Docker Desktop engine crashed once mid-run on this machine; never start against a dead one.
    docker version --format '{{.Server.Version}}' >/dev/null 2>&1 || { log "docker engine unavailable; aborting"; exit 1; }
    machine_state "throughput-$name"
    since=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    reset_pgss
    samplers_start events cpu stats
    log "throughput $name: $N submissions at once"
    py scripts/throughput.py "throughput/$name.json" "$N" | tee "$out/$name-console.txt"
    samplers_stop "$out/$name"
    pg -c "SELECT calls, round(total_exec_time::numeric) AS total_ms, round(mean_exec_time::numeric, 2) AS mean_ms,
                  left(regexp_replace(query, '\s+', ' ', 'g'), 120) AS query
           FROM pg_stat_statements WHERE dbid = (SELECT oid FROM pg_database WHERE datname = 'divzero')
           ORDER BY total_exec_time DESC LIMIT 15;" > "$out/$name-pgss.txt"
    dc logs --no-color --since "$since" judge > "$out/$name-judge-logs.txt" 2>&1
    machine_state "throughput-$name-end"
    got=$(py -c "import json; s=json.load(open('/bench/results/throughput/$name.json'))['summary']; print(s['verdicts'] == s['n'])" 2>/dev/null)
    if [ "$got" != True ]; then
      log "$name did not receive every verdict; renaming it INCOMPLETE"
      for f in "$out/$name"*; do mv "$f" "${f/$name/$name-INCOMPLETE}"; done
    fi
    sleep 10
  done
done
log "throughput runs complete"
