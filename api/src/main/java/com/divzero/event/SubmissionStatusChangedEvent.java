package com.divzero.event;

/**
 * In-process Spring application event, not a Kafka message: "this submission's row may have
 * changed". Raised inside the transaction that writes (or re-confirms) the status and consumed
 * after that transaction commits, so listeners re-read committed state from the database rather
 * than trusting anything carried here.
 */
public record SubmissionStatusChangedEvent(String submissionId) {
}
