package com.divzero.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.inOrder;
import static org.mockito.Mockito.lenient;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.divzero.dto.JudgeResult;
import com.divzero.dto.RateLimitDecision;
import com.divzero.dto.SubmissionStatusResponse;
import com.divzero.dto.SubmitCodeRequest;
import com.divzero.entity.Role;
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
import com.divzero.service.impl.SubmissionServiceImpl;
import com.divzero.service.impl.VerdictServiceImpl;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.atomic.AtomicBoolean;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.InOrder;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.Spy;
import org.mockito.junit.jupiter.MockitoExtension;
import org.mockito.stubbing.Answer;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

@ExtendWith(MockitoExtension.class)
class SubmissionServiceImplTest {

    private static final String TOKEN = "Bearer token";
    private static final AuthenticatedUser OWNER = new AuthenticatedUser("user-1", "Ada", "ada", Role.USER);

    @Mock
    private SubmissionRepository submissionRepository;
    @Mock
    private ProblemRepository problemRepository;
    @Mock
    private TestCaseRepository testCaseRepository;
    @Mock
    private AuthService authService;
    @Mock
    private SubmissionOutbox submissionOutbox;
    @Mock
    private CacheInvalidationService cacheInvalidationService;
    @Mock
    private SubmissionRateLimiter submissionRateLimiter;
    @Mock
    private ApplicationEventPublisher applicationEventPublisher;
    /** A real template over a no-op transaction manager: runs the callback inline. */
    @Spy
    private TransactionTemplate transactionTemplate = new TransactionTemplate(mock(PlatformTransactionManager.class));

    private final VerdictService verdictService = new VerdictServiceImpl();

    @InjectMocks
    private SubmissionServiceImpl service;

    /** Stands in for the Submission table. */
    private final Map<String, SubmissionEntity> rows = new HashMap<>();

    @BeforeEach
    void fakeTable() {
        Answer<SubmissionEntity> store = invocation -> {
            SubmissionEntity entity = invocation.getArgument(0);
            if (entity.getId() == null) {
                entity.setId("sub-" + (rows.size() + 1));
            }
            if (entity.getTime() == null) {
                entity.setTime(LocalDateTime.now());
            }
            rows.put(entity.getId(), entity);
            return entity;
        };
        lenient().when(submissionRepository.save(any(SubmissionEntity.class))).thenAnswer(store);
        lenient().when(submissionRepository.saveAndFlush(any(SubmissionEntity.class))).thenAnswer(store);
        lenient().when(submissionRepository.findById(anyString()))
            .thenAnswer(invocation -> Optional.ofNullable(rows.get(invocation.<String>getArgument(0))));
        lenient().when(submissionRepository.findByIdForUpdate(anyString()))
            .thenAnswer(invocation -> Optional.ofNullable(rows.get(invocation.<String>getArgument(0))));
    }

    private void judgeableProblem() {
        when(authService.authenticate(TOKEN)).thenReturn(Optional.of(OWNER));
        when(submissionRateLimiter.checkSubmission(OWNER.id())).thenReturn(RateLimitDecision.allow());
        when(testCaseRepository.existsByProblemId("p1")).thenReturn(true);
    }

    private static SubmitCodeRequest request() {
        SubmitCodeRequest request = new SubmitCodeRequest();
        request.setCode("int main(){}");
        request.setProblemId("p1");
        return request;
    }

    private SubmissionEntity row(String id, SubmissionStatus status) {
        SubmissionEntity entity = SubmissionEntity.builder()
            .id(id)
            .userId(OWNER.id())
            .problemId("p1")
            .status(status)
            .verdict(status.displayVerdict())
            .language("cpp")
            .time(LocalDateTime.now())
            .build();
        rows.put(id, entity);
        return entity;
    }

    private static SubmissionCompletedEvent completed(String id, SubmissionStatus status, Map<String, Object> body) {
        return new SubmissionCompletedEvent(id, status, status.displayVerdict(), body, 12L, 34L, 2048L, "cpp",
            "[hidden logs]", Instant.now());
    }

    // ── submit ───────────────────────────────────────────────────────────────

    @Test
    @DisplayName("a valid submission is stored with its outbox event in one transaction and answered 202 without touching Kafka")
    void validSubmissionReturns202Immediately() {
        judgeableProblem();
        // Records whether the outbox write ran inside the same transaction as the row write.
        AtomicBoolean inTransaction = new AtomicBoolean();
        AtomicBoolean enqueuedInTransaction = new AtomicBoolean();
        doAnswer(invocation -> {
            inTransaction.set(true);
            try {
                return invocation.callRealMethod();
            } finally {
                inTransaction.set(false);
            }
        }).when(transactionTemplate).execute(any());
        doAnswer(invocation -> {
            enqueuedInTransaction.set(inTransaction.get());
            return null;
        }).when(submissionOutbox).enqueue(any());

        // No completion event is ever produced here, and nothing talks to Kafka.
        ResponseEntity<Object> response = assertTimeoutPreemptively(
            Duration.ofSeconds(2),
            () -> service.submitCode(TOKEN, request())
        );

        assertThat(response.getStatusCode()).isEqualTo(HttpStatus.ACCEPTED);
        SubmissionStatusResponse body = (SubmissionStatusResponse) response.getBody();
        assertThat(body).isNotNull();
        assertThat(body.status()).isEqualTo(SubmissionStatus.QUEUED);
        assertThat(body.terminal()).isFalse();
        assertThat(body.result()).isNull();
        assertThat(response.getHeaders().getFirst(HttpHeaders.LOCATION))
            .isEqualTo("/api/view-submission?submissionId=" + body.submissionId());

        SubmissionEntity stored = rows.get(body.submissionId());
        assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.QUEUED);
        assertThat(stored.getUserId()).isEqualTo(OWNER.id());

        // The row first (the outbox row references it), then its event, in one transaction.
        ArgumentCaptor<SubmissionCreatedEvent> enqueued = ArgumentCaptor.forClass(SubmissionCreatedEvent.class);
        InOrder order = inOrder(submissionRepository, submissionOutbox);
        order.verify(submissionRepository).saveAndFlush(any(SubmissionEntity.class));
        order.verify(submissionOutbox).enqueue(enqueued.capture());
        assertThat(enqueuedInTransaction).isTrue();
        assertThat(enqueued.getValue().submissionId()).isEqualTo(body.submissionId());
        assertThat(enqueued.getValue().userId()).isEqualTo(OWNER.id());
        assertThat(enqueued.getValue().problemId()).isEqualTo("p1");
        assertThat(enqueued.getValue().code()).isEqualTo("int main(){}");
        assertThat(enqueued.getValue().language()).isEqualTo("cpp");
    }

    @Test
    @DisplayName("the submission keeps its language from the request, whatever a verdict says about it")
    void languageIsKept() {
        judgeableProblem();
        SubmitCodeRequest request = request();
        request.setLanguage("python");

        SubmissionStatusResponse body = (SubmissionStatusResponse) service.submitCode(TOKEN, request).getBody();

        ArgumentCaptor<SubmissionCreatedEvent> enqueued = ArgumentCaptor.forClass(SubmissionCreatedEvent.class);
        verify(submissionOutbox).enqueue(enqueued.capture());
        assertThat(enqueued.getValue().language()).isEqualTo("python");
        assertThat(body.language()).isEqualTo("python");

        // An abandoned submission is failed without anyone knowing its language.
        SubmissionEntity row = row("py", SubmissionStatus.RUNNING);
        row.setLanguage("python");
        service.handleSubmissionCompleted(new SubmissionCompletedEvent("py", SubmissionStatus.INTERNAL_ERROR,
            "Internal Error", Map.of("message", "x"), 0L, 0L, null, null, "", Instant.now()));
        assertThat(row.getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        assertThat(row.getLanguage()).isEqualTo("python");
    }

    @Test
    @DisplayName("if the outbox write fails the submission is not accepted: the error propagates out of the transaction")
    void outboxFailureIsNotAccepted() {
        judgeableProblem();
        doThrow(new IllegalStateException("database down")).when(submissionOutbox).enqueue(any());

        assertThatThrownBy(() -> service.submitCode(TOKEN, request()))
            .isInstanceOf(IllegalStateException.class);
        // Both writes went through the template, so a real transaction manager rolls the row
        // back with the failed outbox write (SubmissionOutboxIntegrationTest checks that for real).
        verify(transactionTemplate).execute(any());
    }

    @Test
    @DisplayName("an unauthenticated submit is 401 and writes nothing")
    void unauthenticatedSubmit() {
        when(authService.authenticate(TOKEN)).thenReturn(Optional.empty());

        assertThat(service.submitCode(TOKEN, request()).getStatusCode()).isEqualTo(HttpStatus.UNAUTHORIZED);
        verify(submissionRepository, never()).saveAndFlush(any());
        verify(submissionOutbox, never()).enqueue(any());
    }

    @Test
    @DisplayName("a rate-limited submit is 429 with Retry-After and writes nothing")
    void rateLimitedSubmit() {
        when(authService.authenticate(TOKEN)).thenReturn(Optional.of(OWNER));
        when(submissionRateLimiter.checkSubmission(OWNER.id())).thenReturn(RateLimitDecision.reject(17));

        ResponseEntity<Object> response = service.submitCode(TOKEN, request());

        assertThat(response.getStatusCode()).isEqualTo(HttpStatus.TOO_MANY_REQUESTS);
        assertThat(response.getHeaders().getFirst(HttpHeaders.RETRY_AFTER)).isEqualTo("17");
        verify(submissionRepository, never()).saveAndFlush(any());
        verify(submissionOutbox, never()).enqueue(any());
    }

    @Test
    @DisplayName("an unknown problem is 404 and a problem without tests is 409, neither writes a row")
    void unjudgeableProblems() {
        when(authService.authenticate(TOKEN)).thenReturn(Optional.of(OWNER));
        when(submissionRateLimiter.checkSubmission(OWNER.id())).thenReturn(RateLimitDecision.allow());

        when(testCaseRepository.existsByProblemId("p1")).thenReturn(false);
        when(problemRepository.existsById("p1")).thenReturn(false);
        assertThat(service.submitCode(TOKEN, request()).getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND);

        when(problemRepository.existsById("p1")).thenReturn(true);
        assertThat(service.submitCode(TOKEN, request()).getStatusCode()).isEqualTo(HttpStatus.CONFLICT);

        verify(submissionRepository, never()).saveAndFlush(any());
        verify(submissionOutbox, never()).enqueue(any());
    }

    // ── status endpoint ──────────────────────────────────────────────────────

    @Test
    @DisplayName("the status endpoint answers the owner, and treats a foreign or missing id as 404")
    void statusIsOwnerOnly() {
        row("mine", SubmissionStatus.RUNNING);
        SubmissionEntity foreign = row("theirs", SubmissionStatus.ACCEPTED);
        foreign.setUserId("someone-else");
        when(authService.authenticate(TOKEN)).thenReturn(Optional.of(OWNER));

        ResponseEntity<Object> mine = service.getSubmissionStatus(TOKEN, "mine");
        assertThat(mine.getStatusCode()).isEqualTo(HttpStatus.OK);
        assertThat(((SubmissionStatusResponse) mine.getBody()).status()).isEqualTo(SubmissionStatus.RUNNING);

        ResponseEntity<Object> theirs = service.getSubmissionStatus(TOKEN, "theirs");
        ResponseEntity<Object> missing = service.getSubmissionStatus(TOKEN, "nope");
        assertThat(theirs.getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND);
        assertThat(theirs.getBody()).isEqualTo(missing.getBody());
    }

    @Test
    @DisplayName("the status endpoint never returns judge logs, which can hold hidden-test data")
    void statusOmitsJudgeLogs() {
        SubmissionEntity done = row("done", SubmissionStatus.WRONG_ANSWER);
        done.setJudgeLogs("hidden input 42");
        done.setResultDetails(Map.of("message", "Failed on test t9 (Wrong Answer)"));
        when(authService.authenticate(TOKEN)).thenReturn(Optional.of(OWNER));

        SubmissionStatusResponse body = (SubmissionStatusResponse) service.getSubmissionStatus(TOKEN, "done").getBody();

        assertThat(body.result()).containsEntry("message", "Failed on test t9 (Wrong Answer)");
        assertThat(body.toString()).doesNotContain("hidden input 42");
    }

    // ── completion ───────────────────────────────────────────────────────────

    @Test
    @DisplayName("a completion is persisted, including the client result, before the status change is announced")
    void completionPersistsThenAnnounces() {
        row("s1", SubmissionStatus.RUNNING);
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("message", "Compilation Error");
        body.put("errorDetails", "main.cpp:1: error");

        service.handleSubmissionCompleted(completed("s1", SubmissionStatus.COMPILATION_ERROR, body));

        SubmissionEntity stored = rows.get("s1");
        assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.COMPILATION_ERROR);
        assertThat(stored.getResultDetails()).isEqualTo(body);
        assertThat(stored.getExecutionTimeMs()).isEqualTo(34L);
        assertThat(stored.getMemoryUsageKb()).isEqualTo(2048L);
        InOrder order = inOrder(submissionRepository, applicationEventPublisher);
        order.verify(submissionRepository).save(stored);
        order.verify(applicationEventPublisher).publishEvent(new SubmissionStatusChangedEvent("s1"));
    }

    @Test
    @DisplayName("a duplicate completion writes nothing and evicts nothing, but is still announced for SSE")
    void duplicateCompletionHasNoSideEffects() {
        SubmissionEntity done = row("s1", SubmissionStatus.ACCEPTED);
        done.setExecutionTimeMs(34L);

        service.handleSubmissionCompleted(completed("s1", SubmissionStatus.WRONG_ANSWER, Map.of("message", "x")));

        assertThat(done.getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
        verify(submissionRepository, never()).save(any());
        verify(cacheInvalidationService, never()).evictLeaderboard();
        // The instance seeing the duplicate may be the one holding the client's stream.
        verify(applicationEventPublisher).publishEvent(new SubmissionStatusChangedEvent("s1"));
    }

    @Test
    @DisplayName("markRunning announces RUNNING, and skips a terminal row without announcing")
    void markRunningAnnounces() {
        row("q", SubmissionStatus.QUEUED);
        row("t", SubmissionStatus.ACCEPTED);

        assertThat(service.markRunning("q")).isTrue();
        assertThat(rows.get("q").getStatus()).isEqualTo(SubmissionStatus.RUNNING);
        verify(applicationEventPublisher).publishEvent(new SubmissionStatusChangedEvent("q"));

        assertThat(service.markRunning("t")).isFalse();
        verify(applicationEventPublisher, never()).publishEvent(new SubmissionStatusChangedEvent("t"));
    }

    @Test
    @DisplayName("a redelivered event may re-run a RUNNING submission (judge crashed mid-run)")
    void markRunningAllowsRerunAfterCrash() {
        row("r", SubmissionStatus.RUNNING);

        assertThat(service.markRunning("r")).isTrue();
        assertThat(rows.get("r").getStatus()).isEqualTo(SubmissionStatus.RUNNING);
    }

    @Test
    @DisplayName("out-of-order completions: whichever terminal verdict commits first is final, in either order")
    void firstTerminalVerdictWins() {
        SubmissionEntity a = row("a", SubmissionStatus.RUNNING);
        service.handleSubmissionCompleted(completed("a", SubmissionStatus.INTERNAL_ERROR, Map.of("message", "Error while submitting code")));
        service.handleSubmissionCompleted(completed("a", SubmissionStatus.ACCEPTED, Map.of("message", "Accepted")));
        assertThat(a.getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        assertThat(a.getResultDetails()).containsEntry("message", "Error while submitting code");

        SubmissionEntity b = row("b", SubmissionStatus.QUEUED);
        service.handleSubmissionCompleted(completed("b", SubmissionStatus.ACCEPTED, Map.of("message", "Accepted")));
        service.handleSubmissionCompleted(completed("b", SubmissionStatus.INTERNAL_ERROR, Map.of("message", "late")));
        assertThat(b.getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
        // The first-solve eviction happened once, for the write that won, never for the duplicate.
        verify(cacheInvalidationService).evictLeaderboard();
    }

    @Test
    @DisplayName("a completion event without a terminal status is ignored, not applied as the verdict")
    void nonTerminalCompletionIsIgnored() {
        SubmissionEntity queued = row("q", SubmissionStatus.QUEUED);

        service.handleSubmissionCompleted(completed("q", SubmissionStatus.RUNNING, Map.of()));
        service.handleSubmissionCompleted(new SubmissionCompletedEvent("q", null, null, null, 0L, 0L, null, "cpp", "", Instant.now()));

        assertThat(queued.getStatus()).isEqualTo(SubmissionStatus.QUEUED);
        verify(submissionRepository, never()).findByIdForUpdate("q");
        verify(submissionRepository, never()).save(any());
        verify(applicationEventPublisher, never()).publishEvent(any());
    }

    @Test
    @DisplayName("NUL characters in program output are replaced before they reach PostgreSQL")
    void nulCharactersAreSanitised() {
        SubmissionEntity running = row("n", SubmissionStatus.RUNNING);
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("message", "Failed on test t1 (Wrong Answer)");
        body.put("userOutput", "a\u0000b");
        body.put("nested", Map.of("k\u0000", java.util.List.of("x\u0000")));
        SubmissionCompletedEvent event = new SubmissionCompletedEvent("n", SubmissionStatus.WRONG_ANSWER,
            "Wrong Answer", body, 1L, 2L, null, "cpp", "stdout: a\u0000b", Instant.now());

        service.handleSubmissionCompleted(event);

        assertThat(running.getJudgeLogs()).isEqualTo("stdout: a\uFFFDb");
        assertThat(running.getResultDetails()).containsEntry("userOutput", "a\uFFFDb");
        assertThat(running.getResultDetails().get("nested")).isEqualTo(Map.of("k\uFFFD", java.util.List.of("x\uFFFD")));
        assertThat(running.getResultDetails().toString()).doesNotContain("\u0000");
    }

    @Test
    @DisplayName("the internal-error result body exposes no exception text")
    void internalErrorBodyIsSafe() {
        JudgeResult result = verdictService.internalError(null, java.util.List.of(), new IllegalStateException("/srv/secret"));
        assertThat(result.responseBody().toString()).doesNotContain("/srv/secret");
    }
}
