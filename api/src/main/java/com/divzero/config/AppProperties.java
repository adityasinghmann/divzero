package com.divzero.config;

import jakarta.annotation.PostConstruct;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

@Data
@Validated
@ConfigurationProperties(prefix = "app")
public class AppProperties {

    /** HMAC-256 uses a 32-byte digest; a shorter key weakens the signature. */
    private static final int MIN_JWT_SECRET_LENGTH = 32;

    @NotBlank
    private String frontendUrl = "http://localhost:5173";

    @Valid
    private Jwt jwt = new Jwt();

    @Valid
    private Judge judge = new Judge();

    @Valid
    private Kafka kafka = new Kafka();

    @Valid
    private Cache cache = new Cache();

    @Valid
    private RateLimit rateLimit = new RateLimit();

    @Valid
    private Sse sse = new Sse();

    @Valid
    private Outbox outbox = new Outbox();

    @Data
    public static class Jwt {
        /** No default: an unset JWT_SECRET must fail startup rather than silently sign with a known key. */
        @NotBlank(message = "must be supplied via the JWT_SECRET environment variable")
        private String secret;

        @Min(1)
        private long expirationMs = 604800000L;
    }

    @Data
    public static class Judge {
        @NotBlank
        private String dockerCommand = "docker";

        @NotBlank
        private String dockerImage = "frolvlad/alpine-gxx";

        /** Compiles and runs Java submissions. Must exist for the server's CPU, x86 or Arm. */
        @NotBlank
        private String javaImage = "eclipse-temurin:21-jdk-alpine";

        /** Checks and runs Python submissions. */
        @NotBlank
        private String pythonImage = "python:3.13-alpine";

        /** Time limits are set with C++ in mind; slower languages get a multiple of them. */
        @Min(1)
        private int javaTimeFactor = 2;

        @Min(1)
        private int pythonTimeFactor = 3;

        /** Memory a Java sandbox gets on top of the problem's limit, for the JVM itself. */
        @Min(0)
        private int javaMemoryOverheadMb = 128;

        private String workspaceRoot = "";

        @NotBlank
        private String memory = "256m";

        @NotBlank
        private String cpus = "0.5";

        /** CPU quota of the compiler's container. Compile time is not scored, so it may be higher. */
        @NotBlank
        private String compileCpus = "1.0";

        @Min(1)
        private long executionTimeoutMs = 10000L;

        @Min(1)
        private long compileTimeoutMs = 30000L;

        @Min(1)
        private int outputLimitBytes = 1048576;

        private String volumeLabel = "";

        /** Caps the process table inside the sandbox so a fork bomb cannot exhaust host PIDs. */
        @Min(1)
        private int pidsLimit = 64;

        /** Mounts the container root read-only; /code (a bind mount) and /tmp stay writable. */
        private boolean readOnlyRootfs = true;

        /** Runs the sandbox as an unprivileged uid:gid ("nobody" on Alpine). */
        @NotBlank
        private String runAsUser = "65534:65534";

        /** Size of the writable /tmp tmpfs supplied when readOnlyRootfs is enabled. */
        @Min(1)
        private long tmpfsSizeBytes = 67108864L;

        /**
         * Whether this process consumes submissions and runs them in Docker. Disable it on the
         * public API so only a separate, non-internet-facing judge process needs the Docker socket.
         */
        private boolean workerEnabled = true;

        /**
         * Submissions this process judges at the same time (Kafka consumer threads). Threads beyond
         * the number of topic partitions stay idle.
         */
        @Min(1)
        private int concurrency = 1;

        /**
         * How long one judgement may take before Kafka considers this consumer dead and hands its
         * submission to another. Must exceed the compile timeout plus every test's time limit.
         */
        @Min(1000)
        private int maxPollIntervalMs = 900000;
    }

    @Data
    public static class Kafka {
        @Valid
        private Topics topics = new Topics();

        @NotBlank
        private String judgeGroupId = "divzero-judge-workers";

        @NotBlank
        private String completionGroupId = "divzero-submission-completion";

        @NotBlank
        private String deadLetterGroupId = "divzero-dead-letter-handler";

        @Min(1)
        private int retryMaxAttempts = 3;

        @Min(0)
        private long retryBackoffMs = 2000L;

        /**
         * Bounds how long a publisher (the outbox relay, the judge) waits for the broker to
         * acknowledge one record. A timeout is not proof the record was lost; see the outbox.
         */
        @Min(1)
        private long publishTimeoutMs = 10000L;

        @Min(1)
        private int topicPartitions = 3;

        @Min(1)
        private short topicReplicas = 1;
    }

    @Data
    public static class Topics {
        @NotBlank
        private String submissionCreated = "divzero.submission.created";

        @NotBlank
        private String submissionCompleted = "divzero.submission.completed";

        @NotBlank
        private String submissionCreatedDlt = "divzero.submission.created.DLT";

        @NotBlank
        private String submissionCompletedDlt = "divzero.submission.completed.DLT";
    }

    /**
     * Bean-validation catches a blank secret; this catches a present-but-weak one.
     * HMAC-256 keys shorter than the 32-byte digest size reduce the effective
     * strength of the signature, so we refuse to boot with one.
     */
    @PostConstruct
    void validateJwtSecret() {
        String secret = jwt == null ? null : jwt.getSecret();
        if (secret == null || secret.isBlank()) {
            throw new IllegalStateException(
                "app.jwt.secret is not set. Set the JWT_SECRET environment variable to a random "
                    + "value of at least " + MIN_JWT_SECRET_LENGTH + " characters."
            );
        }
        if (secret.length() < MIN_JWT_SECRET_LENGTH) {
            throw new IllegalStateException(
                "app.jwt.secret is too short (" + secret.length() + " characters). Set the JWT_SECRET "
                    + "environment variable to a random value of at least " + MIN_JWT_SECRET_LENGTH
                    + " characters."
            );
        }
    }

    @Data
    public static class RateLimit {
        @Min(1)
        private int submissionsPerWindow = 10;

        /**
         * Submissions one user may have waiting or running at once. Without it, one user sending
         * endless loops up to the limit above keeps every judge worker busy for everyone.
         */
        @Min(1)
        private int maxActiveSubmissions = 3;

        @Min(1)
        private long windowSeconds = 60L;

        /** Sign-in attempts per window for one username from one address. */
        @Min(1)
        private int signinsPerAccount = 10;

        /** Sign-in attempts per window from one address, which a whole campus may share. */
        @Min(1)
        private int signinsPerAddress = 100;

        /** New accounts per window from one address. */
        @Min(1)
        private int signupsPerAddress = 30;
    }

    @Data
    public static class Sse {
        /**
         * Lifetime of one submission-events stream. A stream normally ends much sooner, on the
         * terminal verdict; past this the client reconciles from the status endpoint and, if the
         * submission is still not terminal, opens a new stream.
         */
        @Min(1000)
        private long emitterTimeoutMs = 300000L;

        /**
         * Interval between heartbeat comments. Keeps idle proxies from closing the connection,
         * detects dead clients, and drives the database reconciliation read for open streams.
         */
        @Min(1000)
        private long heartbeatIntervalMs = 15000L;

        /** Concurrent streams one user may hold on one instance (tabs x in-flight submissions). */
        @Min(1)
        private int maxStreamsPerUser = 10;
    }

    /** The SubmissionCreated outbox and its relay (see SubmissionOutboxRelay). */
    @Data
    public static class Outbox {
        /**
         * Whether this process drains the outbox. Rows are claimed with SKIP LOCKED, so any number
         * of instances may run it at once; at least one must, or submissions stay QUEUED.
         */
        private boolean relayEnabled = true;

        /** Pause between drain passes when nothing woke the relay sooner (a commit does). */
        @Min(10)
        private long pollIntervalMs = 1000L;

        @Min(1)
        private int batchSize = 50;

        /** Failed attempts after which a row is abandoned and its submission made INTERNAL_ERROR. */
        @Min(1)
        private int maxAttempts = 10;

        /** Backoff after the first failure; doubles per failure up to maxBackoffMs. */
        @Min(1)
        private long initialBackoffMs = 1000L;

        @Min(1)
        private long maxBackoffMs = 60000L;

        /** How long published and abandoned rows (which hold source code) are kept before purging. */
        @Min(1000)
        private long retentionMs = 86400000L;
    }

    @Data
    public static class Cache {
        @Min(1)
        private long problemListTtlSeconds = 300L;

        @Min(1)
        private long problemDetailsTtlSeconds = 300L;

        @Min(1)
        private long leaderboardTtlSeconds = 120L;
    }
}
