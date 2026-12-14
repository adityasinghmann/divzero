package com.divzero.service;

import com.divzero.dto.SubmitCodeRequest;
import com.divzero.entity.SubmissionEntity;
import com.divzero.event.SubmissionCompletedEvent;
import java.util.Optional;
import org.springframework.http.ResponseEntity;

public interface SubmissionService {

    ResponseEntity<Object> submitCode(String authorizationHeader, SubmitCodeRequest request);

    ResponseEntity<Object> getSubmissions(String authorizationHeader, String problemId, String userId);

    ResponseEntity<Object> getSubmissionStatus(String authorizationHeader, String submissionId);

    /** The submission, only if {@code userId} owns it; empty for both a missing and a foreign id. */
    Optional<SubmissionEntity> findOwnedSubmission(String submissionId, String userId);

    boolean markRunning(String submissionId);

    void handleSubmissionCompleted(SubmissionCompletedEvent event);
}
