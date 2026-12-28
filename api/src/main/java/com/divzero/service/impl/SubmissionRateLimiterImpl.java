package com.divzero.service.impl;

import com.divzero.config.AppProperties;
import com.divzero.dto.RateLimitDecision;
import com.divzero.entity.SubmissionStatus;
import com.divzero.repository.SubmissionRepository;
import com.divzero.service.SubmissionRateLimiter;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.EnumSet;
import java.util.Set;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

/** How fast one user may submit code, and how much of the judge they may hold at a time. */
@Service
@RequiredArgsConstructor
public class SubmissionRateLimiterImpl implements SubmissionRateLimiter {

    private static final Set<SubmissionStatus> ACTIVE = EnumSet.of(SubmissionStatus.QUEUED, SubmissionStatus.RUNNING);

    /** A submission stuck for longer than this must not lock its owner out for good. */
    private static final Duration ACTIVE_FOR = Duration.ofMinutes(10);

    /** About the time a slow submission takes to be judged. */
    private static final long ACTIVE_RETRY_SECONDS = 5L;

    private final AppProperties appProperties;
    private final SubmissionRepository submissionRepository;
    private final FixedWindowLimiter limiter;

    @Override
    public RateLimitDecision checkSubmission(String userId) {
        AppProperties.RateLimit limits = appProperties.getRateLimit();
        long active = submissionRepository.countByUserIdAndStatusInAndTimeAfter(
            userId, ACTIVE, LocalDateTime.now().minus(ACTIVE_FOR));
        if (active >= limits.getMaxActiveSubmissions()) {
            return RateLimitDecision.reject(ACTIVE_RETRY_SECONDS);
        }
        return limiter.check("submit", userId, limits.getSubmissionsPerWindow(), limits.getWindowSeconds());
    }
}
