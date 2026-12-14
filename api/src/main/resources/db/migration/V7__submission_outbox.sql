-- Transactional outbox for the SubmissionCreated event.
--
-- A row is inserted in the same transaction as its "Submission" row, so a committed submission
-- always has a pending publication, even if the process dies before Kafka is reached (the source
-- code travels only in this event, so without the payload stored here nothing could re-send it).
-- SubmissionOutboxRelay claims due rows with FOR UPDATE SKIP LOCKED, publishes them, and sets
-- "publishedAt" only after the broker acknowledged the record. Failures are retried with
-- exponential backoff ("attempts", "nextAttemptAt", "lastError"); after the configured number of
-- attempts the row is "abandoned" and its submission is made INTERNAL_ERROR.
--
-- Delivery is at least once: a send that timed out may still have reached the broker, and a
-- crash between the acknowledgement and the commit re-sends the row. The judge and the completion
-- handling are idempotent, so a duplicate is harmless.
--
-- Finished rows are purged after a retention period; the submission row is the lasting record.
CREATE TABLE "SubmissionOutbox" (
    "submissionId" TEXT NOT NULL,
    "payload" JSONB NOT NULL,
    "createdAt" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "attempts" INTEGER NOT NULL DEFAULT 0,
    "nextAttemptAt" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "lastError" TEXT,
    "publishedAt" TIMESTAMPTZ,
    "abandonedAt" TIMESTAMPTZ,
    CONSTRAINT "SubmissionOutbox_pkey" PRIMARY KEY ("submissionId")
);

ALTER TABLE "SubmissionOutbox"
    ADD CONSTRAINT "SubmissionOutbox_submissionId_fkey"
    FOREIGN KEY ("submissionId") REFERENCES "Submission"("id")
    ON DELETE CASCADE ON UPDATE CASCADE;

-- Serves the relay's claim query (due, unfinished rows in due order) without scanning finished rows.
CREATE INDEX "SubmissionOutbox_pending_idx" ON "SubmissionOutbox" ("nextAttemptAt")
    WHERE "publishedAt" IS NULL AND "abandonedAt" IS NULL;
