#!/usr/bin/env bash
# Runs the scenarios in order, each starting from an idle judge. A failing step is logged and the
# sequence continues.
#   benchmarks/scripts/run-all.sh [steps...]
#   steps: cache ratelimit e2e dlt multi submit outage throughput recheck tests   (default: all)
. "$(dirname "$0")/lib.sh"
steps=("$@"); [ $# -gt 0 ] || steps=(cache ratelimit e2e dlt multi submit outage throughput recheck tests)
S="$BENCH_DIR/scripts"
for step in "${steps[@]}"; do
  if [ "$step" != tests ]; then wait_idle 3600 || true; fi
  log "=== step $step"
  case "$step" in
    cache)      bash "$S/run-cache.sh" ;;
    ratelimit)  bash "$S/run-ratelimit.sh" ;;
    e2e)        bash "$S/run-e2e.sh" ;;
    dlt)        bash "$S/run-dlt.sh" ;;
    multi)      bash "$S/run-multi.sh" ;;
    submit)     bash "$S/run-submit.sh" ;;
    outage)     bash "$S/run-kafka-outage.sh" ;;
    throughput) bash "$S/run-throughput.sh" ;;
    recheck)    bash "$S/run-cache-recheck.sh" ;;
    tests)      dc --profile multi stop >/dev/null 2>&1; bash "$S/run-tests.sh" ;;
    *)          log "unknown step $step" ;;
  esac || log "step $step FAILED (exit $?)"
done
log "=== all steps finished"
