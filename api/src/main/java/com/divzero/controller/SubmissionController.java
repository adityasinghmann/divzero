package com.divzero.controller;

import com.divzero.dto.SubmitCodeRequest;
import com.divzero.service.SubmissionService;
import com.divzero.service.SubmissionStatusStreamService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpHeaders;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
public class SubmissionController {

    private final SubmissionService submissionService;
    private final SubmissionStatusStreamService submissionStatusStreamService;

    @PostMapping("/submit-code")
    public ResponseEntity<Object> submitCode(
        @RequestHeader(value = "Authorization", required = false) String authorizationHeader,
        @Valid @RequestBody SubmitCodeRequest request
    ) {
        return submissionService.submitCode(authorizationHeader, request);
    }

    @GetMapping("/view-submissions")
    public ResponseEntity<Object> getSubmissions(
        @RequestHeader(value = "Authorization", required = false) String authorizationHeader,
        @RequestParam(value = "problemId", required = false) String problemId
    ) {
        // The owner is resolved from the token inside the service; no userId is accepted from the client.
        return submissionService.getSubmissions(authorizationHeader, problemId, null);
    }

    /** The persisted status of one of the caller's submissions; the recovery path for SSE. */
    @GetMapping("/view-submission")
    public ResponseEntity<Object> getSubmissionStatus(
        @RequestHeader(value = "Authorization", required = false) String authorizationHeader,
        @RequestParam(value = "submissionId", required = false) String submissionId
    ) {
        return submissionService.getSubmissionStatus(authorizationHeader, submissionId);
    }

    /**
     * Server-sent events for one of the caller's submissions. Deliberately no {@code produces}:
     * errors (401/404/429) are answered as JSON before the stream starts, so a client should send
     * {@code Accept: text/event-stream, application/json}.
     */
    @GetMapping("/submission-events")
    public ResponseEntity<SseEmitter> streamSubmissionEvents(
        @RequestHeader(value = "Authorization", required = false) String authorizationHeader,
        @RequestParam(value = "submissionId", required = false) String submissionId
    ) {
        SseEmitter emitter = submissionStatusStreamService.subscribe(authorizationHeader, submissionId);
        return ResponseEntity.ok()
            .header(HttpHeaders.CACHE_CONTROL, "no-cache, no-transform")
            // Tells nginx-style proxies not to buffer the stream, should one be put in front.
            .header("X-Accel-Buffering", "no")
            .body(emitter);
    }
}
