package com.divzero.controller;

import com.divzero.dto.RateLimitDecision;
import com.divzero.dto.SigninRequest;
import com.divzero.dto.SignupRequest;
import com.divzero.service.AuthRateLimiter;
import com.divzero.service.AuthService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;
    private final AuthRateLimiter authRateLimiter;

    // getRemoteAddr() is the browser's address even behind Caddy (server.forward-headers-strategy).

    @PostMapping("/signup")
    public ResponseEntity<Object> signup(@Valid @RequestBody SignupRequest request, HttpServletRequest http) {
        RateLimitDecision decision = authRateLimiter.checkSignup(http.getRemoteAddr());
        return decision.allowed() ? authService.signup(request) : tooManyAttempts(decision);
    }

    @PostMapping("/signin")
    public ResponseEntity<Object> signin(@Valid @RequestBody SigninRequest request, HttpServletRequest http) {
        RateLimitDecision decision = authRateLimiter.checkSignin(http.getRemoteAddr(), request.getUsername());
        return decision.allowed() ? authService.signin(request) : tooManyAttempts(decision);
    }

    private static ResponseEntity<Object> tooManyAttempts(RateLimitDecision decision) {
        return ResponseEntity.status(HttpStatus.TOO_MANY_REQUESTS)
            .header(HttpHeaders.RETRY_AFTER, String.valueOf(decision.retryAfterSeconds()))
            .body(Map.of(
                "message", "Too many attempts. Try again in " + decision.retryAfterSeconds() + " seconds.",
                "retryAfterSeconds", decision.retryAfterSeconds()
            ));
    }
}
