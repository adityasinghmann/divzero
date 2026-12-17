package com.divzero.security;

/**
 * What JwtAuthenticationFilter established about this request, kept as the authentication's
 * details: this exact token was verified and belongs to this user. Lets a service that is handed
 * the same Authorization header reuse the answer instead of querying the user again.
 */
public record VerifiedToken(String token, AuthenticatedUser user) {

    /** Authentication.toString() prints its details; a credential must not end up in a log. */
    @Override
    public String toString() {
        return "VerifiedToken[user=" + user.id() + "]";
    }
}
