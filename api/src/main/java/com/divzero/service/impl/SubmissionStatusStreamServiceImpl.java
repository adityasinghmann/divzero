package com.divzero.service.impl;

import com.divzero.config.AppProperties;
import com.divzero.dto.SubmissionStatusResponse;
import com.divzero.event.SubmissionStatusChangedEvent;
import com.divzero.exception.ApiException;
import com.divzero.repository.SubmissionRepository;
import com.divzero.security.AuthenticatedUser;
import com.divzero.service.AuthService;
import com.divzero.service.SubmissionService;
import com.divzero.service.SubmissionStatusStreamService;
import com.divzero.sse.SseEmitterFactory;
import com.divzero.sse.SubmissionStream;
import com.divzero.sse.SubmissionStreamRegistry;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.event.TransactionPhase;
import org.springframework.transaction.event.TransactionalEventListener;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/**
 * Submission status over SSE. The database is the source of truth throughout; a stream is only a
 * notification channel, and every payload is built from a committed row.
 *
 * <p><b>Missed-update window.</b> {@link #subscribe} registers the stream <em>before</em> it reads
 * the snapshot. A completion that commits before that read is visible to it; one that commits
 * after it finds the stream already registered and pushes to it. Either way the client sees the
 * verdict, and {@link SubmissionStream} keeps the two paths from sending it out of order.
 *
 * <p><b>Multiple instances.</b> Streams live in a process-local registry, but completion events
 * are broadcast to every instance (per-instance consumer group, see
 * CompletionGroupIdEnvironmentPostProcessor), and each instance raises
 * {@link SubmissionStatusChangedEvent} even when its own database write was skipped as a
 * duplicate. Whichever instance holds the connection therefore hears about the verdict.
 *
 * <p><b>Safety net.</b> {@link #heartbeat} re-reads the status of every open stream from the
 * database, so a notification lost for any reason (a dead-letter or abandoned-outbox verdict
 * recorded by another instance, RUNNING set by a separate judge process, a completion event that
 * could not be published, a listener failure) still arrives within one heartbeat interval. That
 * is one query per {@value #RECONCILE_BATCH_SIZE} watched submissions per interval per instance,
 * and only while streams are open.
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class SubmissionStatusStreamServiceImpl implements SubmissionStatusStreamService {

    /** Submission ids per reconciliation query. */
    static final int RECONCILE_BATCH_SIZE = 500;

    private final AppProperties appProperties;
    private final AuthService authService;
    private final SubmissionService submissionService;
    private final SubmissionRepository submissionRepository;
    private final SubmissionStreamRegistry registry;
    private final SseEmitterFactory emitterFactory;

    @Override
    public SseEmitter subscribe(String authorizationHeader, String submissionId) {
        AuthenticatedUser user = authService.authenticate(authorizationHeader)
            .orElseThrow(() -> new ApiException(HttpStatus.UNAUTHORIZED, "User not identified"));
        if (submissionId == null || submissionId.isBlank()) {
            throw new ApiException(HttpStatus.BAD_REQUEST, "Missing submissionId");
        }
        // Owner only, matching GET /api/view-submissions. A foreign id is indistinguishable from
        // a missing one, so submission ids cannot be probed through this endpoint.
        if (submissionService.findOwnedSubmission(submissionId, user.id()).isEmpty()) {
            throw new ApiException(HttpStatus.NOT_FOUND, "Submission not found");
        }

        AppProperties.Sse sse = appProperties.getSse();
        SseEmitter emitter = emitterFactory.create(sse.getEmitterTimeoutMs());
        SubmissionStream stream = registry
            .register(submissionId, user.id(), emitter, sse.getMaxStreamsPerUser())
            .orElseThrow(() -> new ApiException(
                HttpStatus.TOO_MANY_REQUESTS,
                "Too many open submission streams"
            ));

        emitter.onCompletion(() -> {
            stream.markClosed();
            registry.remove(stream);
        });
        emitter.onTimeout(() -> {
            stream.close();
            registry.remove(stream);
        });
        emitter.onError(error -> {
            stream.markClosed();
            registry.remove(stream);
        });

        // Strictly after registration; see the class comment. Sends made before the controller
        // returns are buffered by the emitter and flushed once the response is initialised.
        try {
            submissionRepository.findById(submissionId)
                .map(SubmissionStatusResponse::fromEntity)
                .ifPresent(stream::deliver);
        } catch (RuntimeException error) {
            registry.remove(stream);
            throw error;
        }
        if (!stream.isOpen()) {
            // Already terminal: the snapshot was the verdict and the emitter is complete.
            registry.remove(stream);
        }
        return emitter;
    }

    /**
     * After commit, so a client is never told about a status that could still roll back. Runs
     * on the thread that committed (a Kafka listener thread). The read below executes in the
     * afterCommit phase, so it sees the row exactly as just committed.
     */
    @Override
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT, fallbackExecution = true)
    public void onSubmissionStatusChanged(SubmissionStatusChangedEvent event) {
        List<SubmissionStream> streams = registry.streamsFor(event.submissionId());
        if (streams.isEmpty()) {
            return;
        }
        try {
            submissionRepository.findById(event.submissionId())
                .map(SubmissionStatusResponse::fromEntity)
                .ifPresent(status -> deliver(streams, status));
        } catch (RuntimeException error) {
            // Never fail the caller (the completion listener has already committed); the next
            // heartbeat reconciles these streams from the database.
            log.warn("Could not push submission status submissionId={}", event.submissionId(), error);
        }
    }

    @Override
    @Scheduled(
        initialDelayString = "${app.sse.heartbeat-interval-ms:15000}",
        fixedDelayString = "${app.sse.heartbeat-interval-ms:15000}"
    )
    public void heartbeat() {
        List<SubmissionStream> streams = registry.all();
        if (streams.isEmpty()) {
            return;
        }

        Map<String, SubmissionStatusResponse> current = new HashMap<>();
        try {
            List<String> ids = streams.stream().map(SubmissionStream::submissionId).distinct().toList();
            // One query per chunk, so the IN list stays far below PostgreSQL's bind-parameter limit
            // however many streams are open.
            for (int from = 0; from < ids.size(); from += RECONCILE_BATCH_SIZE) {
                List<String> chunk = ids.subList(from, Math.min(from + RECONCILE_BATCH_SIZE, ids.size()));
                submissionRepository.findAllById(chunk).stream()
                    .map(SubmissionStatusResponse::fromEntity)
                    .forEach(status -> current.put(status.submissionId(), status));
            }
        } catch (RuntimeException error) {
            log.warn("Submission stream reconciliation read failed streams={}", streams.size(), error);
        }

        // The container's timeout normally ends a stream first. This is the backstop for one whose
        // callbacks never fire, so no stream (or its buffered writes) can outlive its timeout.
        AppProperties.Sse sse = appProperties.getSse();
        long maxAgeMs = sse.getEmitterTimeoutMs() + sse.getHeartbeatIntervalMs();

        for (SubmissionStream stream : streams) {
            if (stream.olderThan(maxAgeMs)) {
                stream.close();
                registry.remove(stream);
                continue;
            }
            SubmissionStatusResponse status = current.get(stream.submissionId());
            boolean open = status == null ? stream.isOpen() : stream.deliver(status);
            if (open) {
                open = stream.heartbeat();
            }
            if (!open) {
                registry.remove(stream);
            }
        }
    }

    private void deliver(List<SubmissionStream> streams, SubmissionStatusResponse status) {
        for (SubmissionStream stream : streams) {
            if (!stream.deliver(status)) {
                registry.remove(stream);
            }
        }
    }
}
