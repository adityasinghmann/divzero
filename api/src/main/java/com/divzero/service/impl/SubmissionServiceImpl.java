package com.divzero.service.impl;

import com.divzero.dto.RateLimitDecision;
import com.divzero.dto.SubmissionResponse;
import com.divzero.dto.SubmissionStatusResponse;
import com.divzero.dto.SubmitCodeRequest;
import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.event.SubmissionCompletedEvent;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.event.SubmissionStatusChangedEvent;
import com.divzero.outbox.SubmissionOutbox;
import com.divzero.repository.ProblemRepository;
import com.divzero.repository.SubmissionRepository;
import com.divzero.repository.TestCaseRepository;
import com.divzero.security.AuthenticatedUser;
import com.divzero.service.AuthService;
import com.divzero.service.CacheInvalidationService;
import com.divzero.service.SubmissionRateLimiter;
import com.divzero.service.SubmissionService;
import com.divzero.util.PostgresText;
import java.net.URI;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionTemplate;

@Slf4j
@Service
@RequiredArgsConstructor
public class SubmissionServiceImpl implements SubmissionService {

    private final SubmissionRepository submissionRepository;
    private final ProblemRepository problemRepository;
    private final TestCaseRepository testCaseRepository;
    private final AuthService authService;
    private final SubmissionOutbox submissionOutbox;
    private final CacheInvalidationService cacheInvalidationService;
    private final SubmissionRateLimiter submissionRateLimiter;
    private final ApplicationEventPublisher applicationEventPublisher;
    private final TransactionTemplate transactionTemplate;

    @Override
    public ResponseEntity<Object> submitCode(String authorizationHeader, SubmitCodeRequest request) {
        Optional<AuthenticatedUser> principal = authService.authenticate(authorizationHeader);
        if (principal.isEmpty()) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                .body(Map.of("message", "User not identified"));
        }

        // The submission owner is always the authenticated principal, never a client-supplied value.
        AuthenticatedUser authenticatedUser = principal.get();

        // Throttle before a row is written, so a rejected attempt leaves no submission behind.
        RateLimitDecision rateLimit = submissionRateLimiter.checkSubmission(authenticatedUser.id());
        if (!rateLimit.allowed()) {
            return ResponseEntity.status(HttpStatus.TOO_MANY_REQUESTS)
                .header(HttpHeaders.RETRY_AFTER, String.valueOf(rateLimit.retryAfterSeconds()))
                .body(Map.of(
                    "message", "Too many submissions. Try again shortly.",
                    "retryAfterSeconds", rateLimit.retryAfterSeconds()
                ));
        }

        // Checked up front: an unknown problem used to surface as an opaque foreign-key 400, and a
        // problem with no tests would be judged Accepted for any code that compiles.
        // A test row implies its problem (foreign key), so a valid submission costs one query and
        // only a rejected one needs the second to tell the two cases apart.
        if (!testCaseRepository.existsByProblemId(request.getProblemId())) {
            if (!problemRepository.existsById(request.getProblemId())) {
                return ResponseEntity.status(HttpStatus.NOT_FOUND)
                    .body(Map.of("message", "Problem not found"));
            }
            return ResponseEntity.status(HttpStatus.CONFLICT)
                .body(Map.of("message", "This problem has no test cases yet"));
        }

        // The row and its SubmissionCreated event (outbox) commit together, or neither does. Kafka
        // is not touched here: SubmissionOutboxRelay publishes the event once this commits (it is
        // woken by the commit) and keeps retrying it, so neither a broker outage nor a crash
        // right after this line can leave a submission QUEUED with nothing left to send it.
        SubmissionEntity submission = transactionTemplate.execute(status -> {
            SubmissionEntity saved = createSubmission(authenticatedUser.id(), request);
            submissionOutbox.enqueue(toSubmissionCreatedEvent(saved, authenticatedUser.id(), request));
            return saved;
        });

        // 202: accepted and queued. The verdict is delivered by GET /api/submission-events (SSE),
        // and GET /api/view-submission reads the persisted status at any time.
        return ResponseEntity.status(HttpStatus.ACCEPTED)
            .location(URI.create("/api/view-submission?submissionId=" + submission.getId()))
            .body(SubmissionStatusResponse.fromEntity(submission));
    }

    @Override
    @Transactional(readOnly = true)
    public ResponseEntity<Object> getSubmissionStatus(String authorizationHeader, String submissionId) {
        Optional<AuthenticatedUser> principal = authService.authenticate(authorizationHeader);
        if (principal.isEmpty()) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                .body(Map.of("message", "User not identified"));
        }
        if (submissionId == null || submissionId.isBlank()) {
            return ResponseEntity.status(HttpStatus.BAD_REQUEST)
                .body(Map.of("message", "Missing submissionId"));
        }

        // Another user's submission answers exactly like a missing one, so ids cannot be probed.
        Optional<SubmissionEntity> submission = findOwnedSubmission(submissionId, principal.get().id());
        if (submission.isEmpty()) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                .body(Map.of("message", "Submission not found"));
        }
        return ResponseEntity.ok(SubmissionStatusResponse.fromEntity(submission.get()));
    }

    @Override
    @Transactional(readOnly = true)
    public Optional<SubmissionEntity> findOwnedSubmission(String submissionId, String userId) {
        return submissionRepository.findById(submissionId)
            .filter(submission -> submission.getUserId().equals(userId));
    }

    @Override
    @Transactional(readOnly = true)
    public ResponseEntity<Object> getSubmissions(String authorizationHeader, String problemId, String userId) {
        Optional<AuthenticatedUser> principal = authService.authenticate(authorizationHeader);
        if (principal.isEmpty()) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                .body(Map.of("message", "User not identified"));
        }

        if (problemId == null || problemId.isBlank()) {
            return ResponseEntity.status(HttpStatus.BAD_REQUEST)
                .body(Map.of("message", "Missing problemId"));
        }

        // The userId parameter is deliberately ignored: a caller may only read their own submissions.
        List<SubmissionResponse> submissions = submissionRepository
            .findTop100ByProblemIdAndUserIdOrderByTimeDesc(problemId, principal.get().id())
            .stream()
            .map(SubmissionResponse::from)
            .toList();

        return ResponseEntity.ok(submissions);
    }

    @Override
    @Transactional
    public boolean markRunning(String submissionId) {
        // Locked: a publish failure or a completion may be making this row terminal concurrently,
        // and RUNNING must never overwrite a terminal status.
        SubmissionEntity submission = submissionRepository.findByIdForUpdate(submissionId)
            .orElseThrow(() -> new IllegalArgumentException("Submission not found: " + submissionId));
        if (!submission.getStatus().canTransitionTo(SubmissionStatus.RUNNING)) {
            log.info(
                "Skipping already terminal submission submissionId={} status={}",
                submission.getId(),
                submission.getStatus()
            );
            return false;
        }
        submission.setStatus(SubmissionStatus.RUNNING);
        submission.setVerdict(SubmissionStatus.RUNNING.displayVerdict());
        submissionRepository.save(submission);
        // Reaches only SSE subscribers connected to this same process (a single-process local
        // run). On a separate judge, API instances pick RUNNING up in the SSE heartbeat's
        // reconciliation read instead.
        applicationEventPublisher.publishEvent(new SubmissionStatusChangedEvent(submission.getId()));
        log.info("Submission running submissionId={}", submission.getId());
        return true;
    }

    /**
     * Intentionally idempotent. The judge calls this before it publishes the completion event,
     * and every API instance then calls it again for that event (each has its own consumer
     * group), and Kafka redelivery can repeat it. The transition guard below is therefore the
     * first thing to run, ahead of any side effect: no database write and no cache eviction
     * happens on a duplicate. The status change is still announced on that path, because the
     * instance seeing the duplicate may be the one holding the client's SSE connection. The
     * announcement has no side effect of its own and is acted on only after this transaction
     * commits (see SubmissionStatusStreamService).
     */
    @Override
    @Transactional
    public void handleSubmissionCompleted(SubmissionCompletedEvent event) {
        // A completion must carry a verdict. Applying RUNNING (or nothing) from one would leave
        // the row looking finished to nobody and stuck forever; retrying cannot fix the event.
        if (event.status() == null || !event.status().terminal()) {
            log.warn(
                "Ignoring completion event without a terminal status submissionId={} status={}",
                event.submissionId(),
                event.status()
            );
            return;
        }
        // Locked, so the transition check below and the write after it are atomic with respect
        // to markRunning and to the same event being handled on another instance.
        SubmissionEntity submission = submissionRepository.findByIdForUpdate(event.submissionId())
            .orElseThrow(() -> new IllegalArgumentException("Submission not found: " + event.submissionId()));
        if (!submission.getStatus().canTransitionTo(event.status())) {
            log.info(
                "Ignoring duplicate completion event submissionId={} currentStatus={} eventStatus={}",
                submission.getId(),
                submission.getStatus(),
                event.status()
            );
            applicationEventPublisher.publishEvent(new SubmissionStatusChangedEvent(submission.getId()));
            return;
        }
        // Order matters. This probe must run before any setter below dirties the entity:
        // Hibernate flushes pending changes ahead of a query against the same table, so once
        // this submission's own ACCEPTED status is in flight the probe would match the very row
        // we are about to write and always report "already solved".
        boolean alreadySolvedThisProblem = submissionRepository.existsByUserIdAndProblemIdAndStatus(
            submission.getUserId(),
            submission.getProblemId(),
            SubmissionStatus.ACCEPTED
        );

        submission.setStatus(event.status());
        submission.setVerdict(event.verdict());
        submission.setCompileTimeMs(event.compileTimeMs());
        submission.setExecutionTimeMs(event.executionTimeMs());
        submission.setMemoryUsageKb(event.memoryUsageKb());
        // Program output can contain NUL, which PostgreSQL refuses in TEXT and JSONB alike.
        submission.setJudgeLogs(PostgresText.clean(event.judgeLogs()));
        submission.setResultDetails(PostgresText.cleanJson(event.responseBody()));
        submissionRepository.save(submission);

        // Only a first solve can move the standings. A non-accepted verdict changes nothing, and
        // re-solving an already-solved problem changes neither the distinct-problem count nor the
        // rank order, so the leaderboard TTL is left to expire on its own in both cases.
        if (event.status() == SubmissionStatus.ACCEPTED && !alreadySolvedThisProblem) {
            cacheInvalidationService.evictLeaderboard();
        }
        applicationEventPublisher.publishEvent(new SubmissionStatusChangedEvent(submission.getId()));
        log.info(
            "Submission completed submissionId={} status={} compileTimeMs={} executionTimeMs={}",
            submission.getId(),
            event.status(),
            event.compileTimeMs(),
            event.executionTimeMs()
        );
    }

    private SubmissionEntity createSubmission(String userId, SubmitCodeRequest request) {
        SubmissionEntity submission = SubmissionEntity.builder()
            .userId(userId)
            .problemId(request.getProblemId())
            .status(SubmissionStatus.QUEUED)
            .verdict(SubmissionStatus.QUEUED.displayVerdict())
            .language(request.getLanguage())
            .compileTimeMs(0L)
            .executionTimeMs(0L)
            .memoryUsageKb(null)
            .judgeLogs("")
            .build();

        // Flushed at once: the outbox row written next references this one by foreign key.
        SubmissionEntity saved = submissionRepository.saveAndFlush(submission);
        log.info(
            "Submission queued submissionId={} userId={} problemId={} language={}",
            saved.getId(),
            saved.getUserId(),
            saved.getProblemId(),
            saved.getLanguage()
        );
        return saved;
    }

    private SubmissionCreatedEvent toSubmissionCreatedEvent(
        SubmissionEntity submission,
        String userId,
        SubmitCodeRequest request
    ) {
        return new SubmissionCreatedEvent(
            submission.getId(),
            userId,
            request.getProblemId(),
            request.getCode(),
            submission.getLanguage(),
            Instant.now()
        );
    }
}
