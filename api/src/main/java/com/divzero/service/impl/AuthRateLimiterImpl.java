package com.divzero.service.impl;

import com.divzero.config.AppProperties;
import com.divzero.dto.RateLimitDecision;
import com.divzero.service.AuthRateLimiter;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

/**
 * Limits password guessing and account flooding, and with them the CPU spent hashing passwords for
 * callers who have not proved who they are.
 *
 * <p>A whole college or office can share one public address, so the per-address limits are generous
 * and the tight limit is on one username from one address. It is not on the username alone: that
 * would let anyone lock another person out by guessing wrongly on purpose.
 */
@Service
@RequiredArgsConstructor
public class AuthRateLimiterImpl implements AuthRateLimiter {

    private final AppProperties appProperties;
    private final FixedWindowLimiter limiter;

    @Override
    public RateLimitDecision checkSignin(String clientAddress, String username) {
        AppProperties.RateLimit limits = appProperties.getRateLimit();
        RateLimitDecision address = limiter.check(
            "signin-address", clientAddress, limits.getSigninsPerAddress(), limits.getWindowSeconds());
        if (!address.allowed()) {
            return address;
        }
        // Hashed because the username is whatever the caller typed: any length, any characters.
        // In one case, because "Ada" and "ada" sign in to the same account.
        String name = username.trim().toLowerCase(Locale.ROOT);
        String account = UUID.nameUUIDFromBytes(name.getBytes(StandardCharsets.UTF_8)).toString();
        return limiter.check(
            "signin-account", clientAddress + ":" + account, limits.getSigninsPerAccount(), limits.getWindowSeconds());
    }

    @Override
    public RateLimitDecision checkSignup(String clientAddress) {
        AppProperties.RateLimit limits = appProperties.getRateLimit();
        return limiter.check("signup", clientAddress, limits.getSignupsPerAddress(), limits.getWindowSeconds());
    }
}
