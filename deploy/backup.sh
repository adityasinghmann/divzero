#!/usr/bin/env bash
# Nightly PostgreSQL dump, keeps 14 days. Bring one back with deploy/restore.sh. Add to crontab (crontab -e):
#   15 3 * * * /home/ubuntu/divzero/deploy/backup.sh >> /home/ubuntu/divzero-backups/backup.log 2>&1
set -euo pipefail
cd "$(dirname "$0")/.."
DEST="${BACKUP_DIR:-$HOME/divzero-backups}"
mkdir -p "$DEST"
FILE="$DEST/divzero-$(date +%Y%m%d-%H%M%S).sql.gz"
docker compose -f docker-compose.prod.yml --env-file .env.production \
  exec -T postgres pg_dump -U divzero -d divzero --no-owner | gzip > "$FILE.partial"
# Only a finished dump gets the real name, so a failed night never looks like a backup.
mv "$FILE.partial" "$FILE"
find "$DEST" -name 'divzero-*.sql.gz' -mtime +14 -delete
echo "$(date -Is) wrote $FILE"
