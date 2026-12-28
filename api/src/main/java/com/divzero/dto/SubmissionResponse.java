package com.divzero.dto;

import com.divzero.repository.SubmissionSummary;
import java.time.Instant;
import java.time.ZoneId;

/**
 * {@code time} is an Instant so it serializes with an explicit UTC offset ("...Z"). A bare
 * LocalDateTime carries no zone, and browsers parse such a string as their own local time,
 * which shifted every submission time by the viewer's UTC offset.
 */
public record SubmissionResponse(String id, String verdict, String language, Instant time) {

    public static SubmissionResponse from(SubmissionSummary submission) {
        return new SubmissionResponse(
            submission.id(),
            submission.verdict(),
            submission.language(),
            toInstant(submission)
        );
    }

    // @CreationTimestamp fills the LocalDateTime from the JVM clock in the JVM's default zone,
    // and Hibernate round-trips it in that same zone, so that is the zone to resolve it in.
    private static Instant toInstant(SubmissionSummary submission) {
        return submission.time() == null
            ? null
            : submission.time().atZone(ZoneId.systemDefault()).toInstant();
    }
}
