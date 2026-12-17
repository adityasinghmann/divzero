#!/usr/bin/env bash
# Measures two versions of api/ with the same harness on the same machine, one after the other.
#   BASELINE=<git ref> benchmarks/scripts/run-compare.sh <step>...     (steps: see run-all.sh)
# Results: benchmarks/results-compare/{baseline,current}. Needs a clean checkout with history: api/
# is switched to the baseline and back. GitHub runners differ in CPU model from job to job, so
# numbers from two separate jobs must not be compared; these may.
. "$(dirname "$0")/lib.sh"
: "${BASELINE:?set BASELINE to the git ref to compare against}"
out="$BENCH_DIR/results-compare"
rm -rf "$out" && mkdir -p "$out"

switch_api() { (cd "$REPO_DIR" && rm -rf api/src api/target && git checkout -q "$1" -- api); }

for version in baseline current; do
  if [ "$version" = baseline ]; then ref=$BASELINE; else ref=HEAD; fi
  ref=$(git -C "$REPO_DIR" rev-parse "$ref")
  log "##### $version = $ref"
  switch_api "$ref"
  rm -rf "$RESULTS" && mkdir -p "$RESULTS"
  bash "$BENCH_DIR/scripts/setup.sh" --fresh
  bash "$BENCH_DIR/scripts/record-env.sh" >/dev/null
  echo "$ref" > "$RESULTS/api-version.txt"
  bash "$BENCH_DIR/scripts/run-all.sh" "$@" 2>&1 | tee "$RESULTS/run-all.console.txt"
  if [ "$version" = current ]; then
    # Only now worth asking: with enough partitions, how far does one 4-vCPU host scale?
    case " $* " in *" throughput "*) LEVELS="4 6" PARTITIONS=6 bash "$BENCH_DIR/scripts/run-throughput.sh" ;; esac
  fi
  dc logs --no-color --timestamps > "$RESULTS/stack-logs.txt" 2>&1 || true
  mv "$RESULTS" "$out/$version"
  mkdir -p "$RESULTS"
done
