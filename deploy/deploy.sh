#!/usr/bin/env bash
# Build and (re)start the production stack. Safe to run repeatedly; use it for every update.
#   bash deploy/deploy.sh            # pull latest code, rebuild, restart
#   bash deploy/deploy.sh --no-pull  # rebuild what is checked out
set -euo pipefail
cd "$(dirname "$0")/.."

COMPOSE=(docker compose -f docker-compose.prod.yml --env-file .env.production)

if [[ ! -f .env.production ]]; then
  echo "Missing .env.production - copy .env.production.example and fill it in." >&2
  exit 1
fi

# Refuse obviously weak secrets.
# shellcheck disable=SC1091
set -a; source .env.production; set +a
for var in POSTGRES_PASSWORD REDIS_PASSWORD JWT_SECRET DOMAIN; do
  if [[ -z "${!var:-}" ]]; then echo "$var is empty in .env.production" >&2; exit 1; fi
done
if (( ${#JWT_SECRET} < 32 )); then echo "JWT_SECRET must be at least 32 characters" >&2; exit 1; fi

if [[ "${1:-}" != "--no-pull" ]]; then
  git pull --ff-only
fi

sudo mkdir -p /var/lib/divzero-workspaces
# The judge's images, one per language. Pulled now, or the first submission in each language would
# wait for a download of up to a few hundred MB.
for image in frolvlad/alpine-gxx eclipse-temurin:21-jdk-alpine python:3.13-alpine; do
  docker pull -q "$image" >/dev/null
done

"${COMPOSE[@]}" build
"${COMPOSE[@]}" up -d --remove-orphans
# Compose does not notice when only the contents of the Caddyfile changed, and the container keeps
# seeing the old file after a git pull. Its certificates live in a volume, so this takes a second.
if ! "${COMPOSE[@]}" exec -T caddy cat /etc/caddy/Caddyfile 2>/dev/null | cmp -s - deploy/Caddyfile; then
  "${COMPOSE[@]}" up -d --force-recreate --no-deps caddy
fi
# Without this every update would leave about 1 GB behind.
docker image prune -f >/dev/null
docker builder prune -f --filter until=168h >/dev/null

echo "Waiting for the API..."
for _ in $(seq 1 60); do
  if curl -fsS "https://${DOMAIN}/api/health" >/dev/null 2>&1; then
    echo "Live: https://${DOMAIN}"
    "${COMPOSE[@]}" ps
    exit 0
  fi
  sleep 5
done
echo "API did not answer on https://${DOMAIN}/api/health within 5 minutes. Check:" >&2
echo "  ${COMPOSE[*]} logs --tail=100 api caddy" >&2
exit 1
