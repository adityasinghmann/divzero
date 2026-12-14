-- The client-facing result of a judged submission: the same sanitised body the judge builds for
-- the caller (compiler output, and for a failed *sample* test its input/expected/actual output).
-- Hidden-test data is never part of it; that stays in "judgeLogs", which is never sent to clients.
-- Persisted so a client that connects or reconnects after the verdict was published can still be
-- shown the full result, rather than only the verdict string. NULL for submissions judged before
-- this column existed and for submissions that are not yet terminal.
ALTER TABLE "Submission"
    ADD COLUMN "resultDetails" JSONB;
