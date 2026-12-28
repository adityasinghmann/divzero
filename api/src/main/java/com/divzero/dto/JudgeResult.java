package com.divzero.dto;

import com.divzero.entity.SubmissionStatus;
import java.util.Map;

public record JudgeResult(
    SubmissionStatus status,
    String verdict,
    Map<String, Object> responseBody,
    long compileTimeMs,
    long executionTimeMs,
    /** Peak sandbox memory across the tests that ran, or null when nothing was measured. */
    Long memoryUsageKb,
    /** The submission's language; the verdict rules do not know it, so JudgeService fills it in. */
    String language,
    String judgeLogs
) {

    public JudgeResult withLanguage(String language) {
        return new JudgeResult(
            status, verdict, responseBody, compileTimeMs, executionTimeMs, memoryUsageKb, language, judgeLogs
        );
    }
}
