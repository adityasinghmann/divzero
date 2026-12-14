#!/usr/bin/env bash
# Item 7: the rate limiter at its production setting (10 submissions per user per 60 s window).
. "$(dirname "$0")/lib.sh"
out="$RESULTS/ratelimit"; mkdir -p "$out"
dc up -d api judge >/dev/null 2>&1   # default env: RATE_LIMIT_SUBMISSIONS_PER_WINDOW=10
wait_api api
docker inspect "${PROJECT}-api-1" --format '{{range .Config.Env}}{{println .}}{{end}}' | grep RATE_LIMIT > "$out/config.txt"
machine_state "ratelimit"
py scripts/ratelimit.py ratelimit/result.json "${USER_A:-180}" "${USER_B:-181}" | tee "$out/console.txt"
