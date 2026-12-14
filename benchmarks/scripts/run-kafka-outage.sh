#!/usr/bin/env bash
# Item 5a: stop Kafka, submit 100 solutions, restart Kafka; count lost and duplicated verdicts.
#   OUTAGE_S=60 N=100 benchmarks/scripts/run-kafka-outage.sh
# "Lost" and "duplicated" are checked at every layer: SSE (client), the Submission row, Kafka
# (records per key on both topics) and the judge (how many times each submission was judged).
. "$(dirname "$0")/lib.sh"
out="$RESULTS/reliability/kafka-outage"; mkdir -p "$out"
N=${N:-100}; OUTAGE_S=${OUTAGE_S:-60}; OFFSET=${OFFSET:-0}
since=$(date -u +%Y-%m-%dT%H:%M:%SZ)
dc up -d judge >/dev/null 2>&1
wait_log judge "divzero-judge-workers: partitions assigned"
machine_state "kafka-outage-start"

log "stopping kafka"
t_stop=$(ts); dc stop kafka >/dev/null 2>&1
py scripts/outage.py reliability/kafka-outage/client "$N" "$OFFSET" > "$out/client-console.txt" 2>&1 &
client=$!
until grep -q SUBMITTED "$out/client-console.txt" 2>/dev/null; do sleep 1; done
t_submitted=$(ts)
log "$(grep SUBMITTED "$out/client-console.txt"); kafka stays down for ${OUTAGE_S}s more"
sleep "$OUTAGE_S"
pg -c "SELECT count(*) AS outbox_pending, max(attempts) AS max_attempts, sum(attempts) AS total_failed_attempts,
              count(*) FILTER (WHERE \"abandonedAt\" IS NOT NULL) AS abandoned
       FROM \"SubmissionOutbox\" WHERE \"publishedAt\" IS NULL AND \"createdAt\" >= '$since';" > "$out/outbox-during-outage.txt"
log "starting kafka"
t_start=$(ts); dc start kafka >/dev/null 2>&1
log "waiting for every verdict"
wait "$client" || true
set +e +o pipefail   # reporting only: an empty grep must not abort it
t_done=$(ts)
machine_state "kafka-outage-end"
printf 'kafka_stopped=%s\nall_submitted=%s\nkafka_started=%s\nclient_done=%s\n' "$t_stop" "$t_submitted" "$t_start" "$t_done" > "$out/timeline.txt"

dc logs --no-color --since "$since" api judge > "$out/logs.txt" 2>&1
ids=$(py -c "import json; print(' '.join(s['submission_id'] for s in json.load(open('/bench/results/reliability/kafka-outage/client.submitted.json')) if s['submission_id']))")
echo "$ids" | tr ' ' '\n' > "$out/ids.txt"

# Kafka: records per key on both topics (from the beginning of the topic).
for topic in divzero.submission.created divzero.submission.completed divzero.submission.created.DLT; do
  kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic "$topic" \
    --from-beginning --timeout-ms 15000 --property print.key=true --property print.value=false 2>/dev/null \
    | grep -F -f "$out/ids.txt" | sort | uniq -c | awk '{print $1}' | sort -n | uniq -c \
    | awk -v t="$topic" '{print t": "$1" keys seen "$2" time(s)"}' >> "$out/kafka-records-per-key.txt"
done
# Judge: how many times each submission was judged / consumed.
for pat in "Starting judge submissionId=" "Consumed SubmissionCreated event submissionId=" "Submission completed submissionId="; do
  grep -oE "${pat}[A-Za-z0-9]+" "$out/logs.txt" | grep -F -f "$out/ids.txt" | sort | uniq -c | awk '{print $1}' | sort -n | uniq -c \
    | awk -v p="$pat" '{print p": "$1" submissions x "$2}' >> "$out/judge-executions.txt"
done
grep -E "Outbox (publish failed|publish abandoned|relay recovered)" "$out/logs.txt" | sed -E 's/^[^|]*\| //' | cut -c1-260 > "$out/outbox-relay-log.txt" || true
# Database: final state of each submission and its outbox row.
idlist=$(sed "s/.*/'&'/" "$out/ids.txt" | paste -sd,)
pg -c "SELECT s.status, count(*) AS submissions, max(o.attempts) AS max_outbox_attempts,
              count(*) FILTER (WHERE o.\"abandonedAt\" IS NOT NULL) AS abandoned
       FROM \"Submission\" s LEFT JOIN \"SubmissionOutbox\" o ON o.\"submissionId\" = s.id
       WHERE s.id IN ($idlist) GROUP BY s.status;" | tee "$out/db-final.txt"
cat "$out/kafka-records-per-key.txt" "$out/judge-executions.txt"
tail -1 "$out/client-console.txt"
