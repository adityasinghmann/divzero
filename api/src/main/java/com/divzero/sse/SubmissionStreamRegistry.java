package com.divzero.sse;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/**
 * The SSE connections open on <em>this</em> process, by submission id.
 *
 * <p>Process-local by design and never a source of truth: it only answers "who on this instance
 * should hear about submission X". Status always comes from PostgreSQL, and completion events
 * reach every instance (per-instance Kafka consumer group), so it does not matter which instance
 * holds a given connection.
 *
 * <p>No events are queued here. A stream that is not registered at the moment of a notification
 * simply does not get it; the snapshot read taken after registration covers that gap.
 *
 * <p>All methods are synchronized and never call into a stream while holding the lock, so the
 * lock order is always stream, then registry, and the two cannot deadlock.
 */
@Component
public class SubmissionStreamRegistry {

    private final Map<String, Set<SubmissionStream>> bySubmission = new HashMap<>();
    private final Map<String, Integer> openPerUser = new HashMap<>();

    /** Empty when the user already holds {@code maxPerUser} open streams on this instance. */
    public synchronized Optional<SubmissionStream> register(
        String submissionId,
        String userId,
        SseEmitter emitter,
        int maxPerUser
    ) {
        int open = openPerUser.getOrDefault(userId, 0);
        if (open >= maxPerUser) {
            return Optional.empty();
        }
        SubmissionStream stream = new SubmissionStream(submissionId, userId, emitter);
        bySubmission.computeIfAbsent(submissionId, id -> new LinkedHashSet<>()).add(stream);
        openPerUser.put(userId, open + 1);
        return Optional.of(stream);
    }

    /** Idempotent: completion, timeout and error callbacks may all fire for one stream. */
    public synchronized void remove(SubmissionStream stream) {
        Set<SubmissionStream> streams = bySubmission.get(stream.submissionId());
        if (streams == null || !streams.remove(stream)) {
            return;
        }
        if (streams.isEmpty()) {
            bySubmission.remove(stream.submissionId());
        }
        openPerUser.computeIfPresent(stream.userId(), (user, count) -> count <= 1 ? null : count - 1);
    }

    public synchronized List<SubmissionStream> streamsFor(String submissionId) {
        Set<SubmissionStream> streams = bySubmission.get(submissionId);
        return streams == null ? List.of() : List.copyOf(streams);
    }

    public synchronized List<SubmissionStream> all() {
        List<SubmissionStream> all = new ArrayList<>();
        bySubmission.values().forEach(all::addAll);
        return all;
    }

    public synchronized int size() {
        return bySubmission.values().stream().mapToInt(Set::size).sum();
    }

    public synchronized int openStreams(String userId) {
        return openPerUser.getOrDefault(userId, 0);
    }
}
