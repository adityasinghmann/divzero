#!/usr/bin/env bash
# Item 5b: force a judge-listener failure and confirm FixedBackOff retries it the configured number
# of times (KAFKA_RETRY_MAX_ATTEMPTS=3 attempts, 2000 ms apart) before it lands in the .DLT topic.
# The failure: a well-formed SubmissionCreated event whose submission id does not exist, so
# JudgeWorker -> markRunning throws IllegalArgumentException on every attempt.
. "$(dirname "$0")/lib.sh"
out="$RESULTS/reliability/dlt"; mkdir -p "$out"
dc up -d judge >/dev/null 2>&1
wait_log judge "divzero-judge-workers: partitions assigned"
since=$(date -u +%Y-%m-%dT%H:%M:%SZ)

# Copy the type header from a real record so the forged one deserialises exactly like the app's own.
kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic divzero.submission.created \
  --from-beginning --max-messages 1 --timeout-ms 15000 --property print.headers=true --property print.key=true \
  2>/dev/null > "$out/sample-record.txt" || true
type_header=$(grep -oE '__TypeId__:[A-Za-z0-9_.$]+' "$out/sample-record.txt" | head -1)
[ -n "$type_header" ] || type_header="__TypeId__:com.divzero.event.SubmissionCreatedEvent"

sid="benchdlt$(date +%s)"
problem=$(pgval 'SELECT id FROM "Problem" ORDER BY title LIMIT 1')
user=$(pgval "SELECT id FROM \"User\" WHERE username = 'bench_user_001'")
value="{\"submissionId\":\"$sid\",\"userId\":\"$user\",\"problemId\":\"$problem\",\"code\":\"int main(){return 0;}\",\"language\":\"cpp\",\"createdAt\":$(date +%s).0}"
echo "forged record: header=$type_header key=$sid value=$value" > "$out/forged-record.txt"
t_sent=$(ts)
printf '%s\t%s\t%s\n' "$type_header" "$sid" "$value" | kafka /opt/kafka/bin/kafka-console-producer.sh \
  --bootstrap-server localhost:9092 --topic divzero.submission.created \
  --property parse.headers=true --property parse.key=true >/dev/null 2>&1
echo "sent_at=$t_sent" >> "$out/forged-record.txt"

log "waiting for the dead-letter handler"
for i in $(seq 1 60); do
  dc logs --no-color --since "$since" api judge 2>&1 | grep -q "Dead-lettered submission does not exist submissionId=$sid" && break
  sleep 2
done
dc logs --no-color --since "$since" api judge > "$out/logs.txt" 2>&1

set +e +o pipefail   # reporting only
{
  echo "## listener attempts (judge log: Consumed SubmissionCreated event submissionId=$sid)"
  grep "Consumed SubmissionCreated event submissionId=$sid" "$out/logs.txt" | sed -E 's/^([a-z0-9-]+)\s*\| ([0-9T:.-]+Z).*/\1 \2/'
  echo; echo "## error-handler log lines mentioning the record"
  grep -E "Backoff|FixedBackOff|exhausted|DeadLetterPublishingRecoverer|Submission not found: $sid" "$out/logs.txt" \
    | sed -E 's/^[^|]*\| //' | cut -c1-220 | sort -u | head -12
  echo; echo "## dead-letter handler"
  grep -E "reached DLT submissionId=$sid|Dead-lettered submission does not exist submissionId=$sid" "$out/logs.txt" \
    | sed -E 's/^([a-z0-9-]+)\s*\| ([0-9T:.-]+Z).*(SubmissionCreated event reached DLT|Dead-lettered submission does not exist).*/\1 \2 \3/'
  echo; echo "## record on divzero.submission.created.DLT (headers added by DeadLetterPublishingRecoverer)"
  # The stack-trace header spans many lines, so the dump is parsed as one blob.
  kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic divzero.submission.created.DLT     --from-beginning --timeout-ms 60000 --property print.headers=true --property print.key=true 2>/dev/null > "$out/dlt-topic-dump.txt"
  py - "$sid" <<'PY'
import re, sys
sid = sys.argv[1]
blob = open("/bench/results/reliability/dlt/dlt-topic-dump.txt", encoding="utf-8", errors="replace").read()
print("records for", sid, ":", blob.count(sid + chr(9) + "{"))
for key in ("original-topic", "original-consumer-group", "exception-fqcn", "exception-cause-fqcn"):
    m = re.search(r"kafka_dlt-" + key + r":([^,\n]*)", blob)
    print(f"kafka_dlt-{key}: {m.group(1)[:120] if m else '(absent)'}")
m = re.search(r"Submission not found: " + re.escape(sid), blob)
print("kafka_dlt-exception-message contains:", m.group(0) if m else "(absent)")
PY
  echo; echo "## submission row (expected: none)"
  pgval "SELECT count(*) FROM \"Submission\" WHERE id = '$sid'"
} | tee "$out/summary.txt"
