package com.divzero.outbox;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;

import com.divzero.entity.SubmissionOutboxEntity;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.event.SubmissionQueuedEvent;
import com.divzero.repository.SubmissionOutboxRepository;
import com.divzero.support.MutableClock;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Instant;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.http.converter.json.Jackson2ObjectMapperBuilder;

class SubmissionOutboxTest {

    /** Configured like Spring Boot's own ObjectMapper (java.time module, ISO dates). */
    private final ObjectMapper objectMapper = Jackson2ObjectMapperBuilder.json().build();
    private final SubmissionOutboxRepository repository = mock(SubmissionOutboxRepository.class);
    private final ApplicationEventPublisher events = mock(ApplicationEventPublisher.class);
    private final MutableClock clock = new MutableClock(Instant.parse("2026-10-15T08:00:00Z"));
    private final SubmissionOutbox outbox = new SubmissionOutbox(repository, objectMapper, events, clock);

    @Test
    @DisplayName("the stored payload turns back into exactly the event that was enqueued")
    void payloadRoundTrip() {
        SubmissionCreatedEvent event = new SubmissionCreatedEvent(
            "s1", "u1", "p1", "#include <cstdio>\nint main(){ puts(\"\\u00e9 \\\"q\\\"\"); }\n", "cpp",
            Instant.parse("2026-10-15T07:59:59.123456Z")
        );

        outbox.enqueue(event);

        ArgumentCaptor<SubmissionOutboxEntity> saved = ArgumentCaptor.forClass(SubmissionOutboxEntity.class);
        verify(repository).save(saved.capture());
        SubmissionOutboxEntity row = saved.getValue();
        assertThat(row.getSubmissionId()).isEqualTo("s1");
        assertThat(row.isNew()).isTrue();
        assertThat(row.getAttempts()).isZero();
        assertThat(row.getCreatedAt()).isEqualTo(clock.instant());
        assertThat(row.getNextAttemptAt()).isEqualTo(clock.instant());
        assertThat(row.getPublishedAt()).isNull();
        assertThat(row.getPayload()).containsEntry("code", event.code());

        assertThat(outbox.eventOf(row)).isEqualTo(event);
    }

    @Test
    @DisplayName("enqueueing announces the submission so the relay can be woken after commit")
    void announcesQueuedSubmission() {
        outbox.enqueue(new SubmissionCreatedEvent("s2", "u1", "p1", "int main(){}", "cpp", Instant.now()));

        verify(events).publishEvent(new SubmissionQueuedEvent("s2"));
        verify(repository).save(any(SubmissionOutboxEntity.class));
    }
}
