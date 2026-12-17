package com.divzero.outbox;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.divzero.config.AppProperties;
import com.divzero.entity.SubmissionOutboxEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.event.KafkaPublishException;
import com.divzero.event.SubmissionCompletedEvent;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.event.SubmissionEventPublisher;
import com.divzero.repository.SubmissionOutboxRepository;
import com.divzero.service.SubmissionService;
import com.divzero.service.impl.VerdictServiceImpl;
import com.divzero.support.MutableClock;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.http.converter.json.Jackson2ObjectMapperBuilder;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

/**
 * The relay's decisions with every collaborator faked: what is published, in what order, what a
 * failure costs, and when a row is given up. SubmissionOutboxIntegrationTest covers claiming and
 * persistence against real PostgreSQL.
 */
class SubmissionOutboxRelayTest {

    private static final Instant T0 = Instant.parse("2026-10-15T08:00:00Z");

    private final AppProperties appProperties = new AppProperties();
    private final SubmissionOutboxRepository repository = mock(SubmissionOutboxRepository.class);
    private final SubmissionOutbox outbox = new SubmissionOutbox(
        repository, Jackson2ObjectMapperBuilder.json().build(), event -> { }, new MutableClock(T0)
    );
    private final SubmissionEventPublisher publisher = mock(SubmissionEventPublisher.class);
    private final SubmissionService submissionService = mock(SubmissionService.class);
    private final MutableClock clock = new MutableClock(T0);
    private final SimpleMeterRegistry meters = new SimpleMeterRegistry();

    /** The rows the relay sees as due, in claim order. */
    private final List<SubmissionOutboxEntity> due = new ArrayList<>();
    private final List<String> sent = new ArrayList<>();
    /** Nothing can be sent: the send itself fails. */
    private final Set<String> failing = new HashSet<>();
    /** Sent, but the broker never acknowledges it. */
    private final Set<String> unacknowledged = new HashSet<>();

    private SubmissionOutboxRelay relay;

    @BeforeEach
    void setUp() {
        appProperties.getOutbox().setInitialBackoffMs(1000);
        appProperties.getOutbox().setMaxBackoffMs(8000);
        appProperties.getOutbox().setMaxAttempts(5);
        relay = new SubmissionOutboxRelay(
            appProperties,
            repository,
            outbox,
            publisher,
            submissionService,
            new VerdictServiceImpl(),
            new TransactionTemplate(mock(PlatformTransactionManager.class)),
            clock,
            meters
        );
        when(repository.claimDue(any(), anyInt())).thenAnswer(invocation -> due.stream()
            .filter(row -> row.getPublishedAt() == null && row.getAbandonedAt() == null)
            .filter(row -> !row.getNextAttemptAt().isAfter(invocation.getArgument(0)))
            .limit(invocation.<Integer>getArgument(1))
            .toList());
        doAnswer(invocation -> {
            String id = invocation.<SubmissionCreatedEvent>getArgument(0).submissionId();
            if (failing.contains(id)) {
                throw new KafkaPublishException("Failed to publish", new TimeoutException("broker unreachable"));
            }
            sent.add(id);
            return unacknowledged.contains(id)
                ? failsLater(new KafkaPublishException("Failed to publish", new TimeoutException("no ack")))
                : CompletableFuture.completedFuture(null);
        }).when(publisher).publishSubmissionCreated(any());
    }

    /** Still undecided when the send returns; the failure only shows up when it is waited for. */
    private static CompletableFuture<Void> failsLater(RuntimeException error) {
        return new CompletableFuture<>() {
            @Override
            public Void get(long timeout, TimeUnit unit) throws ExecutionException {
                throw new ExecutionException(error);
            }
        };
    }

    private SubmissionOutboxEntity pending(String submissionId) {
        SubmissionCreatedEvent event = new SubmissionCreatedEvent(submissionId, "u1", "p1", "int main(){}", "cpp", T0);
        SubmissionOutboxEntity row = SubmissionOutboxEntity.pending(
            submissionId,
            Jackson2ObjectMapperBuilder.json().build().convertValue(event, Map.class),
            clock.instant()
        );
        due.add(row);
        return row;
    }

    @Test
    @DisplayName("due rows are sent in order and marked published only after each acknowledged send")
    void publishesInOrder() {
        SubmissionOutboxEntity a = pending("a");
        SubmissionOutboxEntity b = pending("b");
        clock.advance(Duration.ofMillis(5));

        assertThat(relay.publishPending()).isEqualTo(2);

        assertThat(sent).containsExactly("a", "b");
        assertThat(a.getPublishedAt()).isEqualTo(clock.instant());
        assertThat(b.getPublishedAt()).isEqualTo(clock.instant());
        assertThat(a.getAttempts()).isZero();
        assertThat(meters.counter("divzero.outbox.published").count()).isEqualTo(2.0);

        // Nothing is due any more, so the next pass sends nothing (no duplicate from the relay itself).
        assertThat(relay.publishPending()).isZero();
        assertThat(sent).containsExactly("a", "b");
    }

    @Test
    @DisplayName("a failed send is recorded with backoff, and the pass stops instead of timing out on every row")
    void failureStopsThePass() {
        SubmissionOutboxEntity a = pending("a");
        SubmissionOutboxEntity b = pending("b");
        failing.add("a");

        assertThat(relay.publishPending()).isZero();

        assertThat(a.getPublishedAt()).isNull();
        assertThat(a.getAttempts()).isEqualTo(1);
        assertThat(a.getNextAttemptAt()).isEqualTo(T0.plusMillis(1000));
        assertThat(a.getLastError()).contains("KafkaPublishException").contains("broker unreachable");
        // b was never tried: it keeps its attempt count and stays due for the next pass.
        assertThat(b.getAttempts()).isZero();
        assertThat(b.getNextAttemptAt()).isEqualTo(T0);
        assertThat(sent).isEmpty();

        // a is backing off, so the next pass reaches b.
        assertThat(relay.publishPending()).isEqualTo(1);
        assertThat(sent).containsExactly("b");
        assertThat(meters.counter("divzero.outbox.publish.failures").count()).isEqualTo(1.0);
    }

    @Test
    @DisplayName("a batch shares its wait: rows acknowledged around a failed one are published, and only one failure is counted")
    void partialFailureWithinABatch() {
        SubmissionOutboxEntity a = pending("a");
        SubmissionOutboxEntity b = pending("b");
        SubmissionOutboxEntity c = pending("c");
        SubmissionOutboxEntity d = pending("d");
        unacknowledged.add("b");
        unacknowledged.add("d");

        assertThat(relay.publishPending()).isEqualTo(2);

        assertThat(sent).as("all handed to the producer before waiting").containsExactly("a", "b", "c", "d");
        assertThat(a.getPublishedAt()).isNotNull();
        assertThat(c.getPublishedAt()).isNotNull();
        assertThat(b.getPublishedAt()).isNull();
        assertThat(b.getAttempts()).isEqualTo(1);
        // Same outage, same pass: d loses no attempt and stays due.
        assertThat(d.getPublishedAt()).isNull();
        assertThat(d.getAttempts()).isZero();
        assertThat(d.getNextAttemptAt()).isEqualTo(T0);
    }

    @Test
    @DisplayName("after a failure the relay probes with one row per pass, and resumes full batches once one gets through")
    void outageIsProbedOneRowAtATime() {
        for (String id : List.of("a", "b", "c", "d", "e")) {
            pending(id);
        }
        unacknowledged.addAll(List.of("a", "b", "c", "d", "e"));

        relay.publishPending();
        assertThat(sent).containsExactly("a", "b", "c", "d", "e");

        // Broker still down: one send per pass, not one per pending row.
        sent.clear();
        relay.publishPending();
        assertThat(sent).containsExactly("b");
        relay.publishPending();
        assertThat(sent).containsExactly("b", "c");

        // Broker back: the probe succeeds, and the next pass takes everything that is due.
        unacknowledged.clear();
        sent.clear();
        assertThat(relay.publishPending()).isEqualTo(1);
        assertThat(sent).containsExactly("d");
        clock.advance(Duration.ofSeconds(1));
        assertThat(relay.publishPending()).isEqualTo(4);
        assertThat(sent).containsExactly("d", "a", "b", "c", "e");
    }

    @Test
    @DisplayName("a row is retried once its backoff expires and published when the broker is back")
    void retriedAfterBackoff() {
        SubmissionOutboxEntity a = pending("a");
        failing.add("a");
        relay.publishPending();

        clock.advance(Duration.ofMillis(999));
        relay.publishPending();
        assertThat(a.getAttempts()).as("not due yet").isEqualTo(1);

        clock.advance(Duration.ofMillis(1));
        relay.publishPending();
        assertThat(a.getAttempts()).isEqualTo(2);
        assertThat(a.getNextAttemptAt()).isEqualTo(clock.instant().plusMillis(2000));

        failing.clear();
        clock.advance(Duration.ofMillis(2000));
        assertThat(relay.publishPending()).isEqualTo(1);
        assertThat(a.getPublishedAt()).isNotNull();
        assertThat(sent).containsExactly("a");
        verify(submissionService, never()).handleSubmissionCompleted(any());
    }

    @Test
    @DisplayName("backoff doubles per failure and is capped")
    void backoffIsExponentialAndCapped() {
        assertThat(relay.backoff(1)).isEqualTo(Duration.ofMillis(1000));
        assertThat(relay.backoff(2)).isEqualTo(Duration.ofMillis(2000));
        assertThat(relay.backoff(3)).isEqualTo(Duration.ofMillis(4000));
        assertThat(relay.backoff(4)).isEqualTo(Duration.ofMillis(8000));
        assertThat(relay.backoff(5)).isEqualTo(Duration.ofMillis(8000));
        assertThat(relay.backoff(1000)).isEqualTo(Duration.ofMillis(8000));
    }

    @Test
    @DisplayName("after maxAttempts the row is abandoned and its submission made INTERNAL_ERROR, without leaking the cause")
    void abandonsAfterMaxAttempts() {
        SubmissionOutboxEntity a = pending("a");
        failing.add("a");

        for (int attempt = 1; attempt <= 5; attempt++) {
            relay.publishPending();
            clock.advance(Duration.ofMinutes(1));
        }

        assertThat(a.getAttempts()).isEqualTo(5);
        assertThat(a.getAbandonedAt()).isNotNull();
        assertThat(a.getPublishedAt()).isNull();
        ArgumentCaptor<SubmissionCompletedEvent> failed = ArgumentCaptor.forClass(SubmissionCompletedEvent.class);
        verify(submissionService).handleSubmissionCompleted(failed.capture());
        assertThat(failed.getValue().submissionId()).isEqualTo("a");
        assertThat(failed.getValue().status()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        assertThat(failed.getValue().responseBody()).containsEntry("message", "Error while submitting code");
        assertThat(failed.getValue().responseBody().toString()).doesNotContain("broker unreachable");
        // The failure stays server-side: in judgeLogs, and with its full cause chain in lastError.
        assertThat(failed.getValue().judgeLogs()).contains("KafkaPublishException");
        assertThat(a.getLastError()).contains("broker unreachable");

        // Abandoned rows are never sent again.
        failing.clear();
        clock.advance(Duration.ofHours(1));
        assertThat(relay.publishPending()).isZero();
        assertThat(sent).isEmpty();
        assertThat(meters.counter("divzero.outbox.abandoned").count()).isEqualTo(1.0);
    }

    @Test
    @DisplayName("an unreadable payload is a failure of that row, not of the relay")
    void malformedPayload() {
        SubmissionOutboxEntity broken = pending("broken");
        broken.setPayload(Map.of("createdAt", "not-a-date"));
        SubmissionOutboxEntity healthy = pending("healthy");

        assertThat(relay.publishPending()).isEqualTo(1);

        assertThat(broken.getAttempts()).isEqualTo(1);
        assertThat(broken.getLastError()).isNotBlank();
        assertThat(healthy.getPublishedAt()).isNotNull();
        assertThat(sent).containsExactly("healthy");
    }

    @Test
    @DisplayName("the stored error is bounded and free of NUL characters")
    void lastErrorIsBounded() {
        SubmissionOutboxEntity a = pending("a");
        doAnswer(invocation -> {
            throw new KafkaPublishException("x".repeat(5000) + "\u0000", null);
        }).when(publisher).publishSubmissionCreated(any());

        relay.publishPending();

        assertThat(a.getLastError()).hasSizeLessThanOrEqualTo(2000).doesNotContain("\u0000");
    }

    @Test
    @DisplayName("a disabled relay never starts, and waking it is a no-op")
    void disabledRelayDoesNothing() {
        appProperties.getOutbox().setRelayEnabled(false);
        pending("a");

        relay.start();
        relay.wakeUp();

        assertThat(relay.isRunning()).isFalse();
        verify(repository, never()).claimDue(any(), anyInt());
    }
}
