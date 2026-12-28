package com.divzero.service.impl;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.divzero.config.AppProperties;
import com.divzero.dto.RateLimitDecision;
import com.divzero.repository.SubmissionRepository;
import java.util.HashMap;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.data.redis.RedisConnectionFailureException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ValueOperations;

class RateLimiterTest {

    private final Map<String, Long> counters = new HashMap<>();
    private final StringRedisTemplate redis = mock(StringRedisTemplate.class);
    private final SubmissionRepository submissionRepository = mock(SubmissionRepository.class);
    private AuthRateLimiterImpl auth;
    private SubmissionRateLimiterImpl submissions;

    @BeforeEach
    @SuppressWarnings("unchecked")
    void setUp() {
        ValueOperations<String, String> values = mock(ValueOperations.class);
        when(redis.opsForValue()).thenReturn(values);
        when(values.increment(anyString()))
            .thenAnswer(call -> counters.merge(call.getArgument(0, String.class), 1L, Long::sum));

        AppProperties properties = new AppProperties();
        // One window long enough that the test cannot straddle two.
        properties.getRateLimit().setWindowSeconds(1_000_000_000_000L);
        properties.getRateLimit().setSubmissionsPerWindow(2);
        properties.getRateLimit().setSigninsPerAccount(3);
        properties.getRateLimit().setSigninsPerAddress(5);
        properties.getRateLimit().setSignupsPerAddress(2);
        FixedWindowLimiter limiter = new FixedWindowLimiter(redis);
        auth = new AuthRateLimiterImpl(properties, limiter);
        submissions = new SubmissionRateLimiterImpl(properties, submissionRepository, limiter);
    }

    @Test
    @DisplayName("guessing one account's password is stopped, for that address only")
    void limitsGuessesPerAccount() {
        for (int i = 0; i < 3; i++) {
            assertThat(auth.checkSignin("1.1.1.1", "alice").allowed()).isTrue();
        }
        RateLimitDecision fourth = auth.checkSignin("1.1.1.1", "alice");
        assertThat(fourth.allowed()).isFalse();
        assertThat(fourth.retryAfterSeconds()).isPositive();

        // Alice herself, elsewhere, is not locked out by someone else's guesses.
        assertThat(auth.checkSignin("2.2.2.2", "alice").allowed()).isTrue();
        assertThat(auth.checkSignin("1.1.1.1", "bob").allowed()).isTrue();
    }

    @Test
    @DisplayName("trying many usernames from one address is stopped too")
    void limitsSigninsPerAddress() {
        for (int i = 0; i < 5; i++) {
            assertThat(auth.checkSignin("1.1.1.1", "user" + i).allowed()).isTrue();
        }
        assertThat(auth.checkSignin("1.1.1.1", "user5").allowed()).isFalse();
    }

    @Test
    @DisplayName("sign-ups and submissions are counted separately")
    void actionsDoNotShareACounter() {
        assertThat(auth.checkSignup("x").allowed()).isTrue();
        assertThat(auth.checkSignup("x").allowed()).isTrue();
        assertThat(auth.checkSignup("x").allowed()).isFalse();

        assertThat(submissions.checkSubmission("x").allowed()).isTrue();
        assertThat(submissions.checkSubmission("x").allowed()).isTrue();
        assertThat(submissions.checkSubmission("x").allowed()).isFalse();
    }

    @Test
    @DisplayName("a user with three submissions still being judged waits for one to finish")
    void limitsActiveSubmissions() {
        when(submissionRepository.countByUserIdAndStatusInAndTimeAfter(any(), any(), any())).thenReturn(3L);
        assertThat(submissions.checkSubmission("u").allowed()).isFalse();
        // Refused before it is counted, so waiting does not use up the per-minute allowance.
        assertThat(counters).isEmpty();

        when(submissionRepository.countByUserIdAndStatusInAndTimeAfter(any(), any(), any())).thenReturn(2L);
        assertThat(submissions.checkSubmission("u").allowed()).isTrue();
    }

    @Test
    @DisplayName("Redis being down does not stop anyone signing in or submitting")
    void failsOpen() {
        when(redis.opsForValue()).thenThrow(new RedisConnectionFailureException("down"));

        assertThat(auth.checkSignin("1.1.1.1", "alice").allowed()).isTrue();
        assertThat(auth.checkSignup("1.1.1.1").allowed()).isTrue();
        assertThat(submissions.checkSubmission("u").allowed()).isTrue();
    }
}
