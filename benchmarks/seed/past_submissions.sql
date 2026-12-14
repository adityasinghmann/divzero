-- 5,000 historical, already-judged submissions spread over the last 90 days.
-- Deterministic (setseed). Users are skewed (a few very active users, a long tail), problems are
-- uniform, and the verdict mix is roughly what a public judge sees.
-- Rows are marked by their id prefix 'seed' so they can be told apart from benchmark traffic.
SELECT setseed(0.42);

INSERT INTO "Submission"
    ("id", "time", "userId", "problemId", "verdict", "status", "compileTimeMs",
     "executionTimeMs", "memoryUsageKb", "language", "judgeLogs", "resultDetails")
SELECT
    'seed' || lpad(g.i::text, 6, '0'),
    (now() - g.r_time * interval '90 days')::timestamp(3),
    u.ids[1 + floor(power(g.r_user, 1.6) * array_length(u.ids, 1))::int],
    p.ids[1 + floor(g.r_problem * array_length(p.ids, 1))::int],
    v.verdict,
    v.status,
    600 + floor(g.r_compile * 1400)::bigint,
    CASE v.status
        WHEN 'COMPILATION_ERROR' THEN 0
        WHEN 'TIME_LIMIT_EXCEEDED' THEN 2000 + floor(g.r_exec * 400)::bigint
        ELSE 5 + floor(g.r_exec * 400)::bigint
    END,
    CASE WHEN v.status = 'COMPILATION_ERROR' THEN NULL ELSE 900 + floor(g.r_exec * 15000)::bigint END,
    'cpp',
    '',
    jsonb_build_object('message', v.verdict)
FROM (
    SELECT i, random() AS r_time, random() AS r_user, random() AS r_problem,
           random() AS r_status, random() AS r_compile, random() AS r_exec
    FROM generate_series(1, 5000) AS i
) g
CROSS JOIN (SELECT array_agg("id" ORDER BY "username") AS ids FROM "User" WHERE "username" LIKE 'bench\_user\_%') u
CROSS JOIN (SELECT array_agg("id" ORDER BY "title") AS ids FROM "Problem") p
CROSS JOIN LATERAL (
    SELECT CASE
        WHEN g.r_status < 0.45 THEN 'ACCEPTED'
        WHEN g.r_status < 0.75 THEN 'WRONG_ANSWER'
        WHEN g.r_status < 0.85 THEN 'TIME_LIMIT_EXCEEDED'
        WHEN g.r_status < 0.93 THEN 'COMPILATION_ERROR'
        WHEN g.r_status < 0.98 THEN 'RUNTIME_ERROR'
        ELSE 'MEMORY_LIMIT_EXCEEDED'
    END AS status
) s
CROSS JOIN LATERAL (
    SELECT s.status AS status, CASE s.status
        WHEN 'ACCEPTED' THEN 'Accepted'
        WHEN 'WRONG_ANSWER' THEN 'Wrong Answer'
        WHEN 'TIME_LIMIT_EXCEEDED' THEN 'Time Limit Exceeded'
        WHEN 'COMPILATION_ERROR' THEN 'Compilation Error'
        WHEN 'RUNTIME_ERROR' THEN 'Runtime Error'
        ELSE 'Memory Limit Exceeded'
    END AS verdict
) v;

ANALYZE "Submission";
