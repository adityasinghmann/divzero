#!/usr/bin/env bash
# Replace everything in the database with a backup:   bash deploy/restore.sh <file.sql.gz>
# Works on a new server (after deploy.sh) and on a running one. It is all or nothing: if any
# statement fails, the database is left exactly as it was.
set -euo pipefail
[[ $# -eq 1 && -f "$1" ]] || { echo "usage: $0 <backup.sql.gz>" >&2; exit 1; }
FILE="$(realpath "$1")"
cd "$(dirname "$0")/.."
COMPOSE=(docker compose -f docker-compose.prod.yml --env-file .env.production)

# A backup cut short (full disk, copy interrupted) must be found now, not halfway through.
gunzip -t "$FILE" || { echo "$FILE is damaged; nothing was changed." >&2; exit 1; }
gunzip -c "$FILE" | tail -20 | grep -q "PostgreSQL database dump complete" ||
  { echo "$FILE is incomplete; nothing was changed." >&2; exit 1; }

read -r -p "This replaces ALL accounts, problems and submissions with $(basename "$FILE"). Type yes to go on: " answer
[[ "$answer" == "yes" ]] || { echo "Nothing was changed."; exit 1; }

echo "Saving what is there now first..."
bash deploy/backup.sh

"${COMPOSE[@]}" stop api judge
# Whatever happens next, the site comes back up.
trap '"${COMPOSE[@]}" up -d api judge' EXIT

# deploy.sh has already created the tables, so a plain load would clash with them. Start from an
# empty schema instead; its owner and rights are PostgreSQL's defaults.
{
  echo 'DROP SCHEMA public CASCADE;'
  echo 'CREATE SCHEMA public AUTHORIZATION pg_database_owner;'
  echo 'GRANT USAGE ON SCHEMA public TO PUBLIC;'
  gunzip -c "$FILE"
} | "${COMPOSE[@]}" exec -T postgres psql -U divzero -d divzero -q -1 -v ON_ERROR_STOP=1 >/dev/null

# Cached problem lists and the leaderboard describe the old data.
"${COMPOSE[@]}" exec -T redis sh -c 'redis-cli -a "$REDIS_PASSWORD" --no-auth-warning flushall' >/dev/null
echo "Restored $(basename "$FILE"). The site will answer again in about half a minute."
