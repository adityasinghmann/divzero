package com.divzero.service;

import com.divzero.event.SubmissionStatusChangedEvent;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

public interface SubmissionStatusStreamService {

    /**
     * Opens a status stream for one of the caller's own submissions. The first event is always
     * the current persisted status; the stream completes after the terminal verdict.
     */
    SseEmitter subscribe(String authorizationHeader, String submissionId);

    /** Pushes the committed status of a submission to the streams open on this instance. */
    void onSubmissionStatusChanged(SubmissionStatusChangedEvent event);

    /** Heartbeat for every open stream, plus a database reconciliation read. */
    void heartbeat();
}
