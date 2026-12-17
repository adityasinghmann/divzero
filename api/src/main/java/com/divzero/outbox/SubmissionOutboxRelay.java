package com.divzero.outbox;

import com.divzero.config.AppProperties;
import com.divzero.dto.JudgeResult;
import com.divzero.entity.SubmissionOutboxEntity;
import com.divzero.event.KafkaPublishException;
import com.divzero.event.SubmissionCompletedEvent;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.event.SubmissionEventPublisher;
import com.divzero.event.SubmissionQueuedEvent;
import com.divzero.repository.SubmissionOutboxRepository;
import com.divzero.service.SubmissionService;
import com.divzero.service.VerdictService;
import com.divzero.util.PostgresText;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicBoolean;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.SmartLifecycle;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionPhase;
import org.springframework.transaction.event.TransactionalEventListener;
import org.springframework.transaction.support.TransactionTemplate;

/**
 * Publishes the SubmissionCreated outbox to Kafka. The outbox is the only path a submission takes
 * to the judge, so this is also the only retry mechanism for that publication.
 *
 * <p><b>Guarantees.</b> A submission that committed is published at least once, as long as some
 * instance runs the relay and the broker comes back within the retry budget; restarts lose
 * nothing because pending rows live in PostgreSQL. A row is marked published only after the
 * broker acknowledged it. Persisting and publishing are still two systems, not one atomic step:
 * <ul>
 *   <li>A send that timed out may have been delivered anyway, and a crash after the
 *       acknowledgement but before the commit re-sends the row. Duplicates are therefore
 *       possible; the judge skips a submission that is already terminal, and completion handling
 *       keeps the first verdict, so they cost at most a wasted lookup.</li>
 *   <li>After {@code maxAttempts} failures the row is abandoned and the submission made
 *       INTERNAL_ERROR in the same transaction. If an "unsuccessful" send did arrive, the state
 *       machine (see SubmissionStatus.canTransitionTo) keeps INTERNAL_ERROR final, so the caller
 *       is never shown two different outcomes.</li>
 * </ul>
 *
 * <p><b>Concurrency.</b> Each pass claims due rows with {@code FOR UPDATE SKIP LOCKED} and holds
 * them until it commits, so relays on several instances never send the same row concurrently.
 * Within an instance, passes run on one thread.
 *
 * <p><b>Batching.</b> A pass hands its whole batch to the producer and then waits for all the
 * acknowledgements together, so throughput is not bounded by one broker round trip per row.
 *
 * <p><b>Backoff.</b> A failed row waits {@code initialBackoffMs}, doubling per failure up to
 * {@code maxBackoffMs}. A failed send usually means the broker is unreachable, so a pass counts
 * only its first failure (the other unacknowledged rows simply stay due), and passes then probe
 * with a single row until one is acknowledged. An outage therefore costs one send attempt per
 * pass, not one per pending row.
 */
@Slf4j
@Component
public class SubmissionOutboxRelay implements SmartLifecycle {

    private static final long PURGE_INTERVAL_MS = 60_000L;
    private static final int PURGE_BATCH_SIZE = 500;
    private static final int MAX_ERROR_LENGTH = 2000;
    /** Lets the producer's own delivery timeout, which explains the failure, fire first. */
    private static final long ACK_GRACE_MS = 1_000L;

    private final AppProperties appProperties;
    private final SubmissionOutboxRepository outboxRepository;
    private final SubmissionOutbox outbox;
    private final SubmissionEventPublisher eventPublisher;
    private final SubmissionService submissionService;
    private final VerdictService verdictService;
    private final TransactionTemplate transactionTemplate;
    private final Clock clock;

    private final Counter publishedCounter;
    private final Counter failedCounter;
    private final Counter abandonedCounter;

    private final Object lifecycleLock = new Object();
    private final AtomicBoolean wakeUpQueued = new AtomicBoolean();
    private volatile ScheduledExecutorService executor;
    private volatile Instant lastPurge = Instant.EPOCH;
    /** Only touched on the relay thread, like the two below. */
    private int consecutivePassFailures;
    /** The last pass had a failed send: claim one row at a time until one gets through. */
    private boolean probing;
    /** The last pass published everything it was allowed to claim, so more rows are probably due. */
    private boolean moreLikely;

    /** A row and the outcome of its send, in claim order. */
    private record Send(SubmissionOutboxEntity row, CompletableFuture<Void> acknowledged) {
    }

    public SubmissionOutboxRelay(
        AppProperties appProperties,
        SubmissionOutboxRepository outboxRepository,
        SubmissionOutbox outbox,
        SubmissionEventPublisher eventPublisher,
        SubmissionService submissionService,
        VerdictService verdictService,
        TransactionTemplate transactionTemplate,
        Clock clock,
        MeterRegistry meterRegistry
    ) {
        this.appProperties = appProperties;
        this.outboxRepository = outboxRepository;
        this.outbox = outbox;
        this.eventPublisher = eventPublisher;
        this.submissionService = submissionService;
        this.verdictService = verdictService;
        this.transactionTemplate = transactionTemplate;
        this.clock = clock;
        this.publishedCounter = meterRegistry.counter("divzero.outbox.published");
        this.failedCounter = meterRegistry.counter("divzero.outbox.publish.failures");
        this.abandonedCounter = meterRegistry.counter("divzero.outbox.abandoned");
    }

    // ── lifecycle ────────────────────────────────────────────────────────────

    /** Starts polling once the context is up (after the Kafka infrastructure), unless disabled. */
    @Override
    public void start() {
        synchronized (lifecycleLock) {
            if (executor != null || !appProperties.getOutbox().isRelayEnabled()) {
                return;
            }
            ScheduledExecutorService started = Executors.newSingleThreadScheduledExecutor(runnable -> {
                Thread thread = new Thread(runnable, "outbox-relay");
                thread.setDaemon(true);
                return thread;
            });
            started.scheduleWithFixedDelay(
                this::drain,
                0L,
                appProperties.getOutbox().getPollIntervalMs(),
                TimeUnit.MILLISECONDS
            );
            executor = started;
        }
    }

    /** Lets a pass in progress finish (bounded by the publish timeout) so its outcome is recorded. */
    @Override
    public void stop() {
        ScheduledExecutorService stopping;
        synchronized (lifecycleLock) {
            stopping = executor;
            executor = null;
        }
        if (stopping == null) {
            return;
        }
        stopping.shutdown();
        try {
            if (!stopping.awaitTermination(2 * appProperties.getKafka().getPublishTimeoutMs() + 5_000L, TimeUnit.MILLISECONDS)) {
                stopping.shutdownNow();
            }
        } catch (InterruptedException interrupted) {
            stopping.shutdownNow();
            Thread.currentThread().interrupt();
        }
    }

    @Override
    public boolean isRunning() {
        return executor != null;
    }

    /** A submission just committed: publish now rather than at the next poll. */
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT, fallbackExecution = true)
    public void onSubmissionQueued(SubmissionQueuedEvent event) {
        wakeUp();
    }

    /** Schedules an immediate pass. Requests that arrive while one is already queued coalesce. */
    public void wakeUp() {
        ScheduledExecutorService current = executor;
        if (current == null || !wakeUpQueued.compareAndSet(false, true)) {
            return;
        }
        try {
            current.execute(() -> {
                wakeUpQueued.set(false);
                drain();
            });
        } catch (RejectedExecutionException shuttingDown) {
            wakeUpQueued.set(false);
        }
    }

    /** Passes until a pass comes back short, so a backlog drains without a poll interval per batch. */
    private void drain() {
        try {
            do {
                publishPending();
            } while (executor != null && moreLikely);
            if (consecutivePassFailures > 0) {
                log.info("Outbox relay recovered after {} failed passes", consecutivePassFailures);
                consecutivePassFailures = 0;
            }
        } catch (RuntimeException error) {
            // Typically the database is unreachable. Nothing was marked, so the next pass retries.
            // The stack trace is logged once per outage, not once per poll.
            if (consecutivePassFailures++ == 0) {
                log.error("Outbox relay pass failed", error);
            } else {
                log.warn("Outbox relay pass failed again consecutiveFailures={} error={}", consecutivePassFailures, error.toString());
            }
        }
    }

    // ── one pass ─────────────────────────────────────────────────────────────

    /**
     * Claims the due rows, sends them in order and records the outcomes, all in one transaction.
     * Returns how many rows were published. Public so tests can drive passes deterministically.
     */
    public int publishPending() {
        Integer published = transactionTemplate.execute(status -> publishBatch());
        purgeIfDue();
        return published == null ? 0 : published;
    }

    private int publishBatch() {
        int limit = probing ? 1 : appProperties.getOutbox().getBatchSize();
        List<SubmissionOutboxEntity> batch = outboxRepository.claimDue(clock.instant(), limit);

        List<Send> sends = new ArrayList<>(batch.size());
        for (SubmissionOutboxEntity row : batch) {
            SubmissionCreatedEvent event;
            try {
                event = outbox.eventOf(row);
            } catch (RuntimeException unreadable) {
                // This row's own problem, not the broker's: the rest of the batch still goes out.
                recordFailure(row, unreadable);
                continue;
            }
            CompletableFuture<Void> acknowledged = send(event);
            sends.add(new Send(row, acknowledged));
            if (acknowledged.isCompletedExceptionally()) {
                // Failed on the spot. Each further send could block for the full timeout as well.
                break;
            }
        }

        // Only a row whose record the broker acknowledged is marked. One deadline for all of them:
        // they were sent together.
        long deadline = System.nanoTime()
            + TimeUnit.MILLISECONDS.toNanos(appProperties.getKafka().getPublishTimeoutMs() + ACK_GRACE_MS);
        int published = 0;
        boolean failed = false;
        for (Send send : sends) {
            RuntimeException error = awaitAcknowledgement(send.acknowledged(), deadline);
            if (error == null) {
                send.row().setPublishedAt(clock.instant());
                published++;
                publishedCounter.increment();
            } else if (!failed) {
                failed = true;
                recordFailure(send.row(), error);
            }
        }
        probing = failed || (probing && published == 0);
        moreLikely = !failed && published > 0 && batch.size() == limit;
        return published;
    }

    private CompletableFuture<Void> send(SubmissionCreatedEvent event) {
        try {
            return eventPublisher.publishSubmissionCreated(event);
        } catch (RuntimeException error) {
            return CompletableFuture.failedFuture(error);
        }
    }

    /** Null once acknowledged; otherwise why it was not. */
    private RuntimeException awaitAcknowledgement(CompletableFuture<Void> acknowledged, long deadlineNanos) {
        try {
            acknowledged.get(Math.max(0L, deadlineNanos - System.nanoTime()), TimeUnit.NANOSECONDS);
            return null;
        } catch (ExecutionException failure) {
            return failure.getCause() instanceof RuntimeException cause
                ? cause
                : new KafkaPublishException("Publishing failed", failure.getCause());
        } catch (TimeoutException timeout) {
            return new KafkaPublishException("The broker did not acknowledge the record in time", timeout);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            return new KafkaPublishException("Interrupted while waiting for the broker", interrupted);
        }
    }

    private void recordFailure(SubmissionOutboxEntity row, RuntimeException error) {
        int attempts = row.getAttempts() + 1;
        int maxAttempts = appProperties.getOutbox().getMaxAttempts();
        row.setAttempts(attempts);
        row.setLastError(describe(error));
        failedCounter.increment();

        if (attempts >= maxAttempts) {
            abandon(row, error);
            return;
        }
        Duration backoff = backoff(attempts);
        row.setNextAttemptAt(clock.instant().plus(backoff));
        log.warn(
            "Outbox publish failed submissionId={} attempt={}/{} retryInMs={} error={}",
            row.getSubmissionId(),
            attempts,
            maxAttempts,
            backoff.toMillis(),
            row.getLastError()
        );
    }

    /**
     * Gives up on a row and makes its submission INTERNAL_ERROR, atomically (same transaction), so
     * a submission is never left QUEUED with nothing left to publish it. The status transition
     * takes the submission's row lock and leaves an already-terminal submission alone.
     */
    private void abandon(SubmissionOutboxEntity row, RuntimeException error) {
        row.setAbandonedAt(clock.instant());
        abandonedCounter.increment();
        log.error(
            "Outbox publish abandoned submissionId={} attempts={}; marking the submission INTERNAL_ERROR",
            row.getSubmissionId(),
            row.getAttempts(),
            error
        );
        JudgeResult result = verdictService.internalError(null, List.of(), error);
        submissionService.handleSubmissionCompleted(
            SubmissionCompletedEvent.fromJudgeResult(row.getSubmissionId(), result)
        );
    }

    /** initialBackoffMs, doubled per earlier failure, capped at maxBackoffMs. */
    Duration backoff(int attempts) {
        AppProperties.Outbox config = appProperties.getOutbox();
        long delay = Math.min(config.getInitialBackoffMs(), config.getMaxBackoffMs());
        for (int i = 1; i < attempts && delay < config.getMaxBackoffMs(); i++) {
            delay = Math.min(delay * 2, config.getMaxBackoffMs());
        }
        return Duration.ofMillis(delay);
    }

    private void purgeIfDue() {
        Instant now = clock.instant();
        if (Duration.between(lastPurge, now).toMillis() < PURGE_INTERVAL_MS) {
            return;
        }
        lastPurge = now;
        try {
            Instant cutoff = now.minusMillis(appProperties.getOutbox().getRetentionMs());
            Integer purged = transactionTemplate.execute(status ->
                outboxRepository.purgeFinishedBefore(cutoff, PURGE_BATCH_SIZE)
            );
            if (purged != null && purged > 0) {
                log.info("Purged finished outbox rows count={}", purged);
            }
        } catch (RuntimeException error) {
            log.warn("Outbox purge failed", error);
        }
    }

    private static String describe(Throwable error) {
        StringBuilder text = new StringBuilder();
        for (Throwable current = error; current != null && text.length() < MAX_ERROR_LENGTH; current = current.getCause()) {
            if (!text.isEmpty()) {
                text.append(" <- ");
            }
            text.append(current.getClass().getSimpleName());
            if (current.getMessage() != null) {
                text.append(": ").append(current.getMessage());
            }
            if (current.getCause() == current) {
                break;
            }
        }
        String described = text.length() > MAX_ERROR_LENGTH ? text.substring(0, MAX_ERROR_LENGTH) : text.toString();
        return PostgresText.clean(described);
    }
}
