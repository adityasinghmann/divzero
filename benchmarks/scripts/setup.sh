#!/usr/bin/env bash
# Builds the bench image, starts a fresh, isolated stack (compose project "divzero-bench") and
# seeds it. Safe to re-run: --fresh wipes the bench volumes first (never the dev stack's).
#   benchmarks/scripts/setup.sh [--fresh] [--no-build]
. "$(dirname "$0")/lib.sh"

fresh=0; build=1
for a in "$@"; do case "$a" in --fresh) fresh=1;; --no-build) build=0;; esac; done

if [ $build = 1 ]; then
  log "building api jar and bench image"
  (cd "$REPO_DIR/api" && MAVEN_OPTS="-Xmx512m" mvn -B -q -o -DskipTests package)
  bash "$BENCH_DIR/bench-support/build.sh"
  (cd "$REPO_DIR" && docker build -q -t divzero-bench-api:latest -f benchmarks/docker/Dockerfile.api-bench .)
fi

if [ $fresh = 1 ]; then
  log "removing previous bench stack and its volumes"
  dc --profile multi down -v --remove-orphans || true
  rm -f "$STATE"/*.json
fi

log "starting postgres, kafka, redis, api, judge"
dc up -d postgres kafka redis api judge
wait_api api
pgval 'CREATE EXTENSION IF NOT EXISTS pg_stat_statements;' >/dev/null

if [ "$(pgval "SELECT count(*) FROM \"User\" WHERE username LIKE 'bench\\_user\\_%'")" != "200" ]; then
  log "seeding users"
  py seed/seed.py users
fi
pgval "UPDATE \"User\" SET role = 'ADMIN' WHERE username = 'bench_admin';" >/dev/null

if [ "$(pgval 'SELECT count(*) FROM "Problem"')" = "0" ]; then
  log "seeding problems and tests"
  py seed/seed.py problems
fi
if [ "$(pgval "SELECT count(*) FROM \"Submission\" WHERE id LIKE 'seed%'")" = "0" ]; then
  log "seeding past submissions"
  pg < "$BENCH_DIR/seed/past_submissions.sql"
fi

pg -c "SELECT
  (SELECT count(*) FROM \"User\" WHERE role = 'USER') AS users,
  (SELECT count(*) FROM \"Problem\") AS problems,
  (SELECT count(*) FROM \"Test\") AS tests,
  (SELECT count(*) FROM \"Test\" WHERE \"isSample\") AS sample_tests,
  (SELECT count(*) FROM \"Submission\") AS submissions,
  (SELECT pg_size_pretty(pg_database_size('divzero'))) AS db_size;" | tee "$RESULTS/seed-summary.txt"
