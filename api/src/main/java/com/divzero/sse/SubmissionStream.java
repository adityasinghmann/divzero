package com.divzero.sse;

import com.divzero.dto.SubmissionStatusResponse;
import com.divzero.entity.SubmissionStatus;
import java.io.IOException;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.MediaType;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/**
 * One open SSE connection watching one submission.
 *
 * <p>Every write goes through this object's monitor, so the initial snapshot, live notifications
 * and heartbeats never interleave on the wire. Status is only ever sent forwards
 * (QUEUED, then RUNNING, then a terminal verdict): two threads may read the database at slightly
 * different moments, and without this ordering a late snapshot could follow the verdict and
 * appear to undo it. The first terminal event completes the emitter, so a finished submission
 * never leaves a connection open.
 */
@Slf4j
public final class SubmissionStream {

    /** SSE {@code event:} name for every status message; the payload is a SubmissionStatusResponse. */
    public static final String STATUS_EVENT = "submission-status";

    private final String submissionId;
    private final String userId;
    private final SseEmitter emitter;
    private final long openedAtNanos = System.nanoTime();

    private int lastSentRank = -1;
    private boolean closed;

    SubmissionStream(String submissionId, String userId, SseEmitter emitter) {
        this.submissionId = submissionId;
        this.userId = userId;
        this.emitter = emitter;
    }

    /** Whether this stream has been open longer than {@code maxAgeMs}. */
    public boolean olderThan(long maxAgeMs) {
        return System.nanoTime() - openedAtNanos > maxAgeMs * 1_000_000L;
    }

    public String submissionId() {
        return submissionId;
    }

    public String userId() {
        return userId;
    }

    public synchronized boolean isOpen() {
        return !closed;
    }

    /**
     * Sends {@code status} if it is newer than anything already sent, and completes the stream
     * once it is terminal. Returns whether the stream is still open afterwards.
     */
    public synchronized boolean deliver(SubmissionStatusResponse status) {
        if (closed || !submissionId.equals(status.submissionId())) {
            return !closed;
        }
        int rank = rank(status.status());
        if (rank <= lastSentRank) {
            return true;
        }
        try {
            emitter.send(SseEmitter.event()
                .name(STATUS_EVENT)
                .id(status.submissionId() + ":" + status.status())
                .data(status, MediaType.APPLICATION_JSON));
        } catch (IOException | IllegalStateException error) {
            // The client went away (or the emitter already finished). The container reports the
            // I/O failure itself, so the emitter must not be completed again from here.
            log.debug("Submission stream write failed submissionId={}", submissionId, error);
            closed = true;
            return false;
        }
        lastSentRank = rank;
        if (status.terminal()) {
            closed = true;
            emitter.complete();
        }
        return !closed;
    }

    /** Writes an SSE comment line. Returns false if the client is gone. */
    public synchronized boolean heartbeat() {
        if (closed) {
            return false;
        }
        try {
            emitter.send(SseEmitter.event().comment("heartbeat"));
            return true;
        } catch (IOException | IllegalStateException error) {
            closed = true;
            return false;
        }
    }

    /** Ends the stream normally, e.g. on timeout. The client reconciles and reconnects if needed. */
    public synchronized void close() {
        if (!closed) {
            closed = true;
            emitter.complete();
        }
    }

    /** Records that the container already ended the connection (error or disconnect). */
    public synchronized void markClosed() {
        closed = true;
    }

    private static int rank(SubmissionStatus status) {
        if (status.terminal()) {
            return 2;
        }
        return status == SubmissionStatus.RUNNING ? 1 : 0;
    }
}
