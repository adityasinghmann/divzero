package com.divzero.service.impl;

import com.divzero.dto.RateLimitDecision;
import java.time.Duration;
import java.time.Instant;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

/**
 * Fixed-window counters in Redis, shared by every throttle and by every API instance.
 *
 * <p>The key embeds the window index, so a window expires simply by nobody writing to it again;
 * the TTL set on first increment is only there to stop old keys accumulating.
 */
@Slf4j
@Component
@RequiredArgsConstructor
class FixedWindowLimiter {

    private static final String KEY_PREFIX = "ratelimit:";

    private final StringRedisTemplate stringRedisTemplate;

    /**
     * Counts one attempt.
     *
     * @param action what is being limited, for the key and the log
     * @param caller who is being limited
     */
    RateLimitDecision check(String action, String caller, long limit, long windowSeconds) {
        long epochSecond = Instant.now().getEpochSecond();
        String key = KEY_PREFIX + action + ":" + caller + ":" + (epochSecond / windowSeconds);

        try {
            Long count = stringRedisTemplate.opsForValue().increment(key);
            if (count == null) {
                return RateLimitDecision.allow();
            }
            if (count == 1L) {
                stringRedisTemplate.expire(key, Duration.ofSeconds(windowSeconds));
            }
            if (count > limit) {
                // Once per window, not once per attempt: a flood must not become a flood of logs.
                if (count == limit + 1) {
                    log.info("Rate limit exceeded action={} caller={} limit={} windowSeconds={}",
                        action, caller, limit, windowSeconds);
                }
                return RateLimitDecision.reject(windowSeconds - (epochSecond % windowSeconds));
            }
            return RateLimitDecision.allow();
        } catch (RuntimeException error) {
            // Deliberately fail open. Redis being down must not stop people signing in or
            // submitting code: losing throttling for a while is a far smaller problem than losing
            // the site, and every other guard (authentication, validation) still applies.
            log.warn("Rate limiter unavailable, allowing action={} caller={}", action, caller, error);
            return RateLimitDecision.allow();
        }
    }
}
