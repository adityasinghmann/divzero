package com.divzero.outbox;

import com.divzero.entity.SubmissionOutboxEntity;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.event.SubmissionQueuedEvent;
import com.divzero.repository.SubmissionOutboxRepository;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Clock;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

/**
 * Writes SubmissionCreated events to the outbox table and reads them back for the relay, so the
 * payload format is defined in one place. The event is stored as the JSON that the application's
 * ObjectMapper produces and turned back into the same record before sending, so the Kafka message
 * (body and type header, written by the existing JsonSerializer) is unchanged.
 */
@Component
@RequiredArgsConstructor
public class SubmissionOutbox {

    private static final TypeReference<Map<String, Object>> PAYLOAD_TYPE = new TypeReference<>() {
    };

    private final SubmissionOutboxRepository outboxRepository;
    private final ObjectMapper objectMapper;
    private final ApplicationEventPublisher applicationEventPublisher;
    private final Clock clock;

    /**
     * Records {@code event} for publication. MANDATORY: the row must commit or roll back together
     * with the submission it belongs to, which is the whole point of the outbox.
     */
    @Transactional(propagation = Propagation.MANDATORY)
    public void enqueue(SubmissionCreatedEvent event) {
        Map<String, Object> payload = objectMapper.convertValue(event, PAYLOAD_TYPE);
        outboxRepository.save(SubmissionOutboxEntity.pending(event.submissionId(), payload, clock.instant()));
        applicationEventPublisher.publishEvent(new SubmissionQueuedEvent(event.submissionId()));
    }

    public SubmissionCreatedEvent eventOf(SubmissionOutboxEntity row) {
        return objectMapper.convertValue(row.getPayload(), SubmissionCreatedEvent.class);
    }
}
