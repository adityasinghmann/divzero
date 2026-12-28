package com.divzero.service;

import com.divzero.dto.RateLimitDecision;

/** Throttles the two endpoints anyone can call without an account. */
public interface AuthRateLimiter {

    /** Records one sign-in attempt for this username from this address. */
    RateLimitDecision checkSignin(String clientAddress, String username);

    /** Records one sign-up attempt from this address. */
    RateLimitDecision checkSignup(String clientAddress);
}
