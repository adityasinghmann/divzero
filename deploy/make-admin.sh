#!/usr/bin/env bash
# Promote an existing account to ADMIN:   bash deploy/make-admin.sh <username>
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# -eq 1 ]] || { echo "usage: $0 <username>" >&2; exit 1; }
# The username is passed as a psql variable (:'u'), never spliced into the SQL text.
echo "UPDATE \"User\" SET \"role\" = 'ADMIN' WHERE \"username\" = :'u';" |
  docker compose -f docker-compose.prod.yml --env-file .env.production \
    exec -T postgres psql -U divzero -d divzero -v ON_ERROR_STOP=1 -v u="$1"
echo "Sign out and back in as $1 to pick up the new role."
