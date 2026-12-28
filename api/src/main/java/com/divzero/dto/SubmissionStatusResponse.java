package com.divzero.dto;

import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionStatus;
import java.time.Instant;
import java.time.ZoneId;
import java.util.Map;

/**
 * The persisted state of one submission as its owner may see it. Shared by the 202 submit
 * response, GET /api/view-submission and every {@code submission-status} SSE event, so all three
 * always agree.
 *
 * <p>Always built from the database row, never from a Kafka event, so a client is only ever told
 * about a state that has already been committed. {@code judgeLogs} is deliberately absent: it
 * holds hidden-test data and internal exception text. {@code result} is the sanitised body the
 * judge built for the caller and is null until the submission is terminal.
 */
public record SubmissionStatusResponse(
    String submissionId,
    String problemId,
    String language,
    SubmissionStatus status,
    String verdict,
    boolean terminal,
    Long compileTimeMs,
    Long executionTimeMs,
    Long memoryUsageKb,
    Instant submittedAt,
    Map<String, Object> result
) {

    public static SubmissionStatusResponse fromEntity(SubmissionEntity submission) {
        boolean terminal = submission.getStatus().terminal();
        return new SubmissionStatusResponse(
            submission.getId(),
            submission.getProblemId(),
            submission.getLanguage(),
            submission.getStatus(),
            submission.getVerdict(),
            terminal,
            submission.getCompileTimeMs(),
            submission.getExecutionTimeMs(),
            submission.getMemoryUsageKb(),
            // Same zone reasoning as SubmissionResponse: @CreationTimestamp uses the JVM zone.
            submission.getTime() == null
                ? null
                : submission.getTime().atZone(ZoneId.systemDefault()).toInstant(),
            terminal ? submission.getResultDetails() : null
        );
    }
}
