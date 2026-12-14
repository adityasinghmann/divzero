package com.divzero.event;

/**
 * In-process Spring application event, not a Kafka message: a submission and its outbox row were
 * written. Raised inside that transaction and acted on after it commits, to wake the outbox relay
 * instead of leaving the row until its next poll.
 */
public record SubmissionQueuedEvent(String submissionId) {
}
