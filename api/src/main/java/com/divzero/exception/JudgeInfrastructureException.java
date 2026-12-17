package com.divzero.exception;

/**
 * The sandbox itself failed (Docker unreachable, image missing, container refused), so nothing can
 * be said about the submitted code. Never turned into a verdict by the judge: it propagates out of
 * the Kafka listener, which retries the submission and finally dead-letters it as INTERNAL_ERROR.
 */
public class JudgeInfrastructureException extends RuntimeException {

    public JudgeInfrastructureException(String message) {
        super(message);
    }

    public JudgeInfrastructureException(String message, Throwable cause) {
        super(message, cause);
    }
}
