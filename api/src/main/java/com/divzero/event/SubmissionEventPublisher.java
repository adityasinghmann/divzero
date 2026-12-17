package com.divzero.event;

import java.util.concurrent.CompletableFuture;

public interface SubmissionEventPublisher {

    /**
     * Hands the event to the producer without waiting for the broker, so a batch of events shares
     * its round trips. The future completes once the broker has acknowledged the record, and fails
     * with a {@link KafkaPublishException} if it did not within the publish timeout. If nothing
     * could be sent at all (no broker known) it has already failed when this returns.
     */
    CompletableFuture<Void> publishSubmissionCreated(SubmissionCreatedEvent event);

    /** Returns once the broker has acknowledged the record, or throws {@link KafkaPublishException}. */
    void publishSubmissionCompleted(SubmissionCompletedEvent event);
}
