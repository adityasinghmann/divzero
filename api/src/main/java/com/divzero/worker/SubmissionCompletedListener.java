package com.divzero.worker;

import com.divzero.event.SubmissionCompletedEvent;
import com.divzero.service.SubmissionService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.messaging.handler.annotation.Payload;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RequiredArgsConstructor
public class SubmissionCompletedListener {

    private final SubmissionService submissionService;

    /**
     * Per-instance group id (see CompletionGroupIdEnvironmentPostProcessor): every API instance
     * must observe every completion event, because the client's SSE stream may live on any of
     * them.
     *
     * <p>{@code latest}: each process starts a brand-new group, and with {@code earliest} it would
     * replay the whole retained topic on every start. Nothing needs that history. The judge
     * persists every verdict before it sends the event (the outbox relay and the dead-letter
     * handler persist theirs and send none), so this listener's database write is only an
     * idempotent re-confirmation, and a process that was not running when an event was sent holds
     * no stream that could miss it.
     */
    @KafkaListener(
        topics = "${app.kafka.topics.submission-completed}",
        groupId = "${app.kafka.completion-group-id-instance}",
        properties = "auto.offset.reset=latest"
    )
    public void handleSubmissionCompleted(@Payload SubmissionCompletedEvent event) {
        log.info(
            "Consumed SubmissionCompleted event submissionId={} status={}",
            event.submissionId(),
            event.status()
        );
        submissionService.handleSubmissionCompleted(event);
    }
}
