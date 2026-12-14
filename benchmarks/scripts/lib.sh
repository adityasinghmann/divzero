#!/usr/bin/env bash
# Shared helpers for the benchmark scripts. Source it: . "$(dirname "$0")/lib.sh"
set -euo pipefail
# Git Bash would otherwise rewrite container paths such as /bench into C:/Program Files/Git/bench.
export MSYS_NO_PATHCONV=1

BENCH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$BENCH_DIR/.." && pwd)"
RESULTS="$BENCH_DIR/results"
STATE="$BENCH_DIR/.state"
PROJECT=divzero-bench
NET="${PROJECT}_default"
K6_IMAGE=grafana/k6:0.54.0
PY_IMAGE=python:3.12-alpine
mkdir -p "$RESULTS" "$STATE"

winpath() { if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else printf '%s' "$1"; fi; }
ts() { date -u +%Y-%m-%dT%H:%M:%S.%3NZ; }
log() { echo "[$(date +%H:%M:%S)] $*" >&2; }

dc() { (cd "$REPO_DIR" && docker compose -p "$PROJECT" -f docker-compose.yml -f benchmarks/docker-compose.bench.yml "$@"); }
pg() { docker exec -i "${PROJECT}-postgres-1" psql -U divzero -d divzero -v ON_ERROR_STOP=1 "$@"; }
pgval() { pg -At -c "$1"; }
kafka() { docker exec -i "${PROJECT}-kafka-1" "$@"; }
# Python and k6 run inside the compose network: they reach api:3000 directly and share the
# Docker VM's clock with the application and docker-events timestamps.
py() { docker run --rm -i --network "$NET" -v "$(winpath "$BENCH_DIR"):/bench" -w /bench -e PYTHONPATH=/bench/scripts "$PY_IMAGE" python -u "$@"; }
# On a Linux host the bind mount keeps host permissions, and k6's image runs as uid 12345, which
# cannot write --summary-export files into the checkout; run it as the calling user there.
k6user() { command -v cygpath >/dev/null 2>&1 || printf -- '--user=%s:%s' "$(id -u)" "$(id -g)"; }
k6run() { docker run --rm -i $(k6user) --network "$NET" -v "$(winpath "$BENCH_DIR"):/bench" -w /bench "$K6_IMAGE" "$@"; }

# Waits until an API instance answers /api/health from inside the network.
wait_api() {
  local host="${1:-api}" deadline=$((SECONDS + ${2:-240}))
  until py -c "import urllib.request,sys; urllib.request.urlopen('http://$host:3000/api/health', timeout=3)" >/dev/null 2>&1; do
    [ $SECONDS -lt $deadline ] || { log "$host did not become healthy"; return 1; }
    sleep 3
  done
  log "$host healthy"
}

# Waits until a service's log contains a line (e.g. partitions assigned).
wait_log() {
  local svc="$1" pattern="$2" deadline=$((SECONDS + ${3:-180}))
  # grep reads the whole stream (no -q): with -q it exits at the first match, `docker logs` dies
  # of SIGPIPE, and under pipefail the pipeline fails even though the line is there.
  until dc logs --no-color "$svc" 2>/dev/null | grep -- "$pattern" >/dev/null; do
    [ $SECONDS -lt $deadline ] || { log "timed out waiting for '$pattern' in $svc"; return 1; }
    sleep 2
  done
}

# Appends one row describing host and Docker VM memory/power to results/machine-state.csv.
machine_state() {
  local label="$1" file="$RESULTS/machine-state.csv"
  local win vm
  if ! command -v powershell.exe >/dev/null 2>&1; then
    # Linux host (e.g. a CI runner): no Docker VM in between, so host = the machine running the
    # containers. Columns: available MB, % of RAM in use, swap pages/s over 1 s, no battery.
    [ -f "$file" ] || echo "utc,label,host_avail_mb,host_mem_used_pct,host_swap_pages_per_sec,battery_pct,on_ac,vm_mem_total_mb,vm_mem_avail_mb,vm_load1" > "$file"
    local s1 s2
    s1=$(awk '/^pswp(in|out) /{s+=$2} END{print s+0}' /proc/vmstat); sleep 1
    s2=$(awk '/^pswp(in|out) /{s+=$2} END{print s+0}' /proc/vmstat)
    win=$(awk -v sw=$((s2 - s1)) '/MemTotal/{t=$2}/MemAvailable/{a=$2}END{printf "%d,%.1f,%d,,n/a", a/1024, 100*(t-a)/t, sw}' /proc/meminfo)
    vm=$(awk '/MemTotal/{t=$2}/MemAvailable/{a=$2}END{printf "%d,%d", t/1024, a/1024}' /proc/meminfo; printf ','; cut -d' ' -f1 /proc/loadavg)
    echo "$(ts),$label,$win,$vm" >> "$file"
    return 0
  fi
  [ -f "$file" ] || echo "utc,label,win_avail_mb,win_commit_pct,win_pages_per_sec,battery_pct,on_ac,vm_mem_total_mb,vm_mem_avail_mb,vm_load1" > "$file"
  win=$(powershell.exe -NoProfile -Command '
    $c = Get-Counter "\Memory\Available MBytes","\Memory\% Committed Bytes In Use","\Memory\Pages/sec" -ErrorAction SilentlyContinue
    $v = $c.CounterSamples | ForEach-Object { [math]::Round($_.CookedValue,1) }
    $b = Get-CimInstance Win32_Battery | Select-Object -First 1
    $ac = if ($b.BatteryStatus -eq 2) { "yes" } else { "no" }
    "{0},{1},{2},{3},{4}" -f $v[0],$v[1],$v[2],$b.EstimatedChargeRemaining,$ac' | tr -d '\r')
  vm=$(docker exec "${PROJECT}-postgres-1" sh -c "awk '/MemTotal/{t=\$2}/MemAvailable/{a=\$2}END{printf \"%d,%d\", t/1024, a/1024}' /proc/meminfo; printf ','; cut -d' ' -f1 /proc/loadavg" 2>/dev/null || echo ",,")
  echo "$(ts),$label,$win,$vm" >> "$file"
}

reset_pgss() { pgval "SELECT pg_stat_statements_reset();" >/dev/null; }

# Moves the (stopped) judge's consumer group to the end of the submission topic and verifies that
# the lag really is 0; a reset is refused while the group still has members.
reset_judge_offsets() {
  local i lag
  for i in $(seq 1 40); do
    kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group divzero-judge-workers \
      --reset-offsets --to-latest --topic divzero.submission.created --execute >/dev/null 2>&1
    lag=$(kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe \
      --group divzero-judge-workers 2>/dev/null | awk '/divzero.submission.created /{s += $6} END {print s + 0}')
    [ "$lag" = 0 ] && { log "judge consumer group lag 0"; return 0; }
    sleep 5
  done
  log "could not reset judge offsets (lag $lag)"; return 1
}

# Waits until no submission is QUEUED or RUNNING (the judge is idle).
wait_idle() {
  local deadline=$((SECONDS + ${1:-3600})) n
  while :; do
    n=$(pgval "SELECT count(*) FROM \"Submission\" WHERE status IN ('QUEUED','RUNNING')")
    [ "$n" = 0 ] && return 0
    [ $SECONDS -lt $deadline ] || { log "judge still busy ($n pending)"; return 1; }
    sleep 3
  done
}

# Background samplers, each a throwaway container so they can be stopped cleanly.
#   samplers_start events [cpu] [top] [stats]      samplers_stop <out-prefix>
# events: docker events (container lifecycle, ns timestamps, daemon clock)
# cpu:    /proc/stat of the Docker VM every 2 s (not namespaced, so it is VM-wide)
# top:    busybox top of every VM process every 10 s (dockerd, containerd, runc, java, g++ ...)
# stats:  docker stats every 5 s
SAMPLERS=()
samplers_start() {
  local s
  for s in "$@"; do
    docker rm -f "bench-$s" >/dev/null 2>&1 || true
    case "$s" in
      events) docker run -d --name bench-events -v /var/run/docker.sock:/var/run/docker.sock --entrypoint sh \
                divzero-bench-api:latest -c "exec docker events --filter type=container --format '{{json .}}'" >/dev/null ;;
      cpu)    docker run -d --name bench-cpu alpine sh -c \
                'while :; do echo "$(date +%s) $(head -1 /proc/stat)"; sleep 2; done' >/dev/null ;;
      top)    docker run -d --name bench-top --pid=host alpine sh -c \
                'while :; do echo "== $(date +%s)"; top -b -n 1 | head -32; sleep 10; done' >/dev/null ;;
      stats)  docker run -d --name bench-stats -v /var/run/docker.sock:/var/run/docker.sock --entrypoint sh \
                divzero-bench-api:latest -c 'while :; do d=$(date +%s); docker stats --no-stream --format "$d,{{.Name}},{{.CPUPerc}},{{.MemUsage}}"; sleep 5; done' >/dev/null ;;
    esac
    SAMPLERS+=("$s")
  done
  sleep 1
}
samplers_stop() {
  local prefix="$1" s ext
  for s in "${SAMPLERS[@]}"; do
    ext=txt; [ "$s" = events ] && ext=jsonl
    docker logs "bench-$s" > "$prefix-$s.$ext" 2>/dev/null || true
    docker rm -f "bench-$s" >/dev/null 2>&1 || true
  done
  SAMPLERS=()
}
