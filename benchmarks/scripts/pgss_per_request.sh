#!/usr/bin/env bash
# Prints "<data_statements> <all_statements>" executed against the divzero database since the
# last pg_stat_statements_reset(), excluding background work that requests do not cause: the
# outbox relay (its 1 s poll, publish bookkeeping and purge on SubmissionOutbox, from every
# instance) and pg_stat_statements itself. The submit path's own INSERT into SubmissionOutbox is
# part of the request and is kept. Writes the per-statement breakdown to $1 when given.
. "$(dirname "$0")/lib.sh"
filter="dbid = (SELECT oid FROM pg_database WHERE datname = 'divzero')
        AND NOT (query ~* 'SubmissionOutbox' AND query !~* '^\s*insert')
        AND query !~* 'pg_stat_statements'"
if [ -n "${1:-}" ]; then
  pg -c "SELECT calls, round(total_exec_time::numeric, 1) AS total_ms, round(mean_exec_time::numeric, 3) AS mean_ms,
                left(regexp_replace(query, '\s+', ' ', 'g'), 160) AS query
         FROM pg_stat_statements WHERE $filter ORDER BY calls DESC LIMIT 25;" > "$1"
fi
pgval "SELECT coalesce(sum(calls) FILTER (WHERE query ~* '^\s*(select|insert|update|delete|with)'), 0),
              coalesce(sum(calls), 0)
       FROM pg_stat_statements WHERE $filter;" | tr '|' ' '
