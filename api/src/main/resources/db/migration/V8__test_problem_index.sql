-- Every submission, every judgement and every problem page looks tests up by problem, and
-- PostgreSQL does not index a foreign key by itself. "id" makes the index return them in order.
CREATE INDEX IF NOT EXISTS "idx_test_problem_id" ON "Test" ("problemId", "id");
