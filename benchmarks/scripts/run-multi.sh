#!/usr/bin/env bash
# Item 5c: start a second API instance and confirm SSE verdicts reach clients on either instance.
. "$(dirname "$0")/lib.sh"
out="$RESULTS/reliability/multi-instance"; mkdir -p "$out"
since=$(date -u +%Y-%m-%dT%H:%M:%SZ)
dc --profile multi up -d api2 >/dev/null 2>&1
wait_api api2
wait_log api2 "divzero-submission-completion-.*partitions assigned"
machine_state "multi-instance"
py scripts/multi_sse.py reliability/multi-instance/result.json "${N:-20}" "${OFFSET:-100}" | tee "$out/console.txt"
dc logs --no-color --since "$since" api api2 judge > "$out/logs.txt" 2>&1
# Each instance must have consumed every completion event in its own consumer group.
for svc in api api2; do
  echo "$svc: $(grep -c "^${svc}-1 .*Consumed SubmissionCompleted event" "$out/logs.txt") completion events consumed, group $(grep -m1 -oE "^${svc}-1 .*(divzero-submission-completion-[0-9a-f-]+)" "$out/logs.txt" | grep -oE 'divzero-submission-completion-[0-9a-f-]+')"
done | tee "$out/consumer-groups.txt"
dc --profile multi stop api2 >/dev/null 2>&1
