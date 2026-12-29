package com.divzero.pipeline;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.BDDMockito.given;

import com.divzero.dto.SubmissionStatusResponse;
import com.divzero.entity.ProblemEntity;
import com.divzero.entity.Role;
import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.entity.UserEntity;
import com.divzero.event.SubmissionCompletedEvent;
import com.divzero.repository.ProblemRepository;
import com.divzero.repository.SubmissionRepository;
import com.divzero.repository.UserRepository;
import com.divzero.service.JwtService;
import com.divzero.service.SubmissionService;
import com.divzero.service.SubmissionStatusStreamService;
import com.divzero.sse.RecordingSseEmitter;
import com.divzero.sse.SseEmitterFactory;
import java.time.Instant;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.test.context.TestPropertySource;
import org.springframework.transaction.support.TransactionTemplate;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

/**
 * The race behind an ambiguous Kafka publish: the API reports the send as failed and marks the
 * submission INTERNAL_ERROR, while the event may in fact have reached the judge, whose
 * markRunning is running at the same moment.
 *
 * <p>Each test forces one interleaving deterministically by holding one side's transaction open
 * against real PostgreSQL. Whatever the order, the terminal status the caller was told about must
 * be final: it must never be overwritten by RUNNING, and the judge must never run a submission
 * that is already terminal.
 *
 * <p>Kafka listeners are disabled so the judge worker cannot interfere; the service methods the
 * listeners call are invoked directly. The INTERNAL_ERROR side stands for any writer of a
 * failure verdict: an abandoned outbox row, a dead-lettered event.
 */
@SpringBootTest
@Testcontainers
@TestPropertySource(properties = {
    "app.jwt.secret=status-race-test-secret-0123456789abcdef",
    "spring.kafka.listener.auto-startup=false",
    "spring.kafka.admin.auto-create=false",
    "spring.cache.type=none",
    "app.outbox.relay-enabled=false"
})
class SubmissionStatusRaceIntegrationTest {

    @Container
    @ServiceConnection
    static final PostgreSQLContainer POSTGRES = new PostgreSQLContainer("postgres:16-alpine");

    @Autowired
    private SubmissionService submissionService;

    @Autowired
    private SubmissionRepository submissionRepository;

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private ProblemRepository problemRepository;

    @Autowired
    private TransactionTemplate transactionTemplate;

    @Autowired
    private SubmissionStatusStreamService streamService;

    @Autowired
    private JwtService jwtService;

    /** Lets the test read what an SSE stream was sent without a servlet container. */
    @MockitoBean
    private SseEmitterFactory sseEmitterFactory;

    private String token;

    private String submissionId;

    @BeforeEach
    void queuedSubmission() {
        UserEntity user = userRepository.save(UserEntity.builder()
            .name("Ada")
            .username("ada-" + System.nanoTime())
            .password("hashed")
            .role(Role.USER)
            .build());
        String userId = user.getId();
        token = "Bearer " + jwtService.generateToken(user);
        given(sseEmitterFactory.create(anyLong())).willAnswer(invocation -> new RecordingSseEmitter());
        String problemId = problemRepository.save(ProblemEntity.builder()
            .title("Sum")
            .description("add two numbers")
            .build()).getId();
        submissionId = submissionRepository.save(SubmissionEntity.builder()
            .userId(userId)
            .problemId(problemId)
            .status(SubmissionStatus.QUEUED)
            .verdict(SubmissionStatus.QUEUED.displayVerdict())
            .language("cpp")
            .compileTimeMs(0L)
            .executionTimeMs(0L)
            .judgeLogs("")
            .build()).getId();
    }

    /** What the outbox relay persists when it gives up on publishing SubmissionCreated. */
    private SubmissionCompletedEvent publishFailed() {
        return new SubmissionCompletedEvent(
            submissionId,
            SubmissionStatus.INTERNAL_ERROR,
            SubmissionStatus.INTERNAL_ERROR.displayVerdict(),
            Map.of("message", "Error while submitting code"),
            0L,
            0L,
            null,
            "cpp",
            "[internal]\nKafkaPublishException",
            Instant.now()
        );
    }

    private SubmissionEntity reload() {
        return submissionRepository.findById(submissionId).orElseThrow();
    }

    /** Lets the other side run for a moment, or returns early if it already finished. */
    private static void giveItAChance(CompletableFuture<?> other) throws Exception {
        try {
            other.get(1, TimeUnit.SECONDS);
        } catch (TimeoutException stillRunning) {
            // Expected once the row is locked: the other side is waiting for it.
        }
    }

    @Test
    @DisplayName("judge marks RUNNING first, API records the publish failure meanwhile: INTERNAL_ERROR is final")
    void judgeFirstThenPublishFailure() throws Exception {
        CountDownLatch judgeHoldsRow = new CountDownLatch(1);
        CountDownLatch releaseJudge = new CountDownLatch(1);

        // markRunning, with its transaction held open as if the judge thread were preempted
        // between reading the row and committing RUNNING.
        CompletableFuture<Boolean> judge = CompletableFuture.supplyAsync(() ->
            transactionTemplate.execute(status -> {
                boolean marked = submissionService.markRunning(submissionId);
                judgeHoldsRow.countDown();
                await(releaseJudge);
                return marked;
            })
        );
        assertThat(judgeHoldsRow.await(10, TimeUnit.SECONDS)).isTrue();

        CompletableFuture<Void> api = CompletableFuture.runAsync(() ->
            submissionService.handleSubmissionCompleted(publishFailed())
        );
        giveItAChance(api);
        releaseJudge.countDown();

        assertThat(judge.get(10, TimeUnit.SECONDS)).isTrue();
        api.get(10, TimeUnit.SECONDS);

        SubmissionEntity stored = reload();
        assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        assertThat(stored.getResultDetails()).containsEntry("message", "Error while submitting code");

        // The judge's own verdict arrives later and must not replace what the caller was told.
        submissionService.handleSubmissionCompleted(new SubmissionCompletedEvent(
            submissionId, SubmissionStatus.ACCEPTED, "Accepted", Map.of("message", "Accepted"),
            1L, 2L, 3L, "cpp", "", Instant.now()
        ));
        assertThat(reload().getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
    }

    @Test
    @DisplayName("API records the publish failure first, the late event reaches the judge meanwhile: the judge skips it")
    void publishFailureFirstThenJudge() throws Exception {
        CountDownLatch apiHoldsRow = new CountDownLatch(1);
        CountDownLatch releaseApi = new CountDownLatch(1);

        CompletableFuture<Void> api = CompletableFuture.runAsync(() ->
            transactionTemplate.executeWithoutResult(status -> {
                submissionService.handleSubmissionCompleted(publishFailed());
                apiHoldsRow.countDown();
                await(releaseApi);
            })
        );
        assertThat(apiHoldsRow.await(10, TimeUnit.SECONDS)).isTrue();

        CompletableFuture<Boolean> judge = CompletableFuture.supplyAsync(() ->
            submissionService.markRunning(submissionId)
        );
        giveItAChance(judge);
        releaseApi.countDown();

        api.get(10, TimeUnit.SECONDS);
        // false = the judge does not compile or run anything for this submission.
        assertThat(judge.get(10, TimeUnit.SECONDS)).isFalse();

        SubmissionEntity stored = reload();
        assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        assertThat(stored.getVerdict()).isEqualTo("Internal Error");
    }

    @Test
    @DisplayName("two instances completing the same submission at once: the first verdict wins, the second is a no-op")
    void concurrentCompletionsAcrossInstances() throws Exception {
        CountDownLatch firstHoldsRow = new CountDownLatch(1);
        CountDownLatch releaseFirst = new CountDownLatch(1);

        CompletableFuture<Void> first = CompletableFuture.runAsync(() ->
            transactionTemplate.executeWithoutResult(status -> {
                submissionService.handleSubmissionCompleted(publishFailed());
                firstHoldsRow.countDown();
                await(releaseFirst);
            })
        );
        assertThat(firstHoldsRow.await(10, TimeUnit.SECONDS)).isTrue();

        CompletableFuture<Void> second = CompletableFuture.runAsync(() ->
            submissionService.handleSubmissionCompleted(new SubmissionCompletedEvent(
                submissionId, SubmissionStatus.ACCEPTED, "Accepted", Map.of("message", "Accepted"),
                1L, 2L, 3L, "cpp", "", Instant.now()
            ))
        );
        giveItAChance(second);
        releaseFirst.countDown();

        first.get(10, TimeUnit.SECONDS);
        second.get(10, TimeUnit.SECONDS);
        SubmissionEntity stored = reload();
        assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        assertThat(stored.getResultDetails()).containsEntry("message", "Error while submitting code");
    }

    @Test
    @DisplayName("a verdict is pushed to SSE only after its transaction commits, never while it could still roll back")
    void notificationFollowsCommit() throws Exception {
        RecordingSseEmitter emitter = (RecordingSseEmitter) streamService.subscribe(token, submissionId);
        assertThat(emitter.statuses()).extracting(SubmissionStatusResponse::status)
            .containsExactly(SubmissionStatus.QUEUED);
        CountDownLatch written = new CountDownLatch(1);
        CountDownLatch commit = new CountDownLatch(1);

        CompletableFuture<Void> completion = CompletableFuture.runAsync(() ->
            transactionTemplate.executeWithoutResult(status -> {
                submissionService.handleSubmissionCompleted(new SubmissionCompletedEvent(
                    submissionId, SubmissionStatus.ACCEPTED, "Accepted", Map.of("message", "Accepted"),
                    1L, 2L, 3L, "cpp", "", Instant.now()
                ));
                written.countDown();
                await(commit);
            })
        );
        assertThat(written.await(10, TimeUnit.SECONDS)).isTrue();

        // Written but not committed: neither the stream nor any other reader may see it yet.
        assertThat(emitter.statuses()).extracting(SubmissionStatusResponse::status)
            .containsExactly(SubmissionStatus.QUEUED);
        assertThat(emitter.isCompleted()).isFalse();
        assertThat(reload().getStatus()).isEqualTo(SubmissionStatus.QUEUED);

        commit.countDown();
        completion.get(10, TimeUnit.SECONDS);

        assertThat(emitter.statuses()).extracting(SubmissionStatusResponse::status)
            .containsExactly(SubmissionStatus.QUEUED, SubmissionStatus.ACCEPTED);
        assertThat(emitter.statuses().get(1).result()).containsEntry("message", "Accepted");
        assertThat(emitter.isCompleted()).isTrue();
    }

    @Test
    @DisplayName("a rolled-back verdict is never announced")
    void rolledBackVerdictIsNotAnnounced() {
        RecordingSseEmitter emitter = (RecordingSseEmitter) streamService.subscribe(token, submissionId);

        assertThatThrownBy(() -> transactionTemplate.executeWithoutResult(status -> {
            submissionService.handleSubmissionCompleted(new SubmissionCompletedEvent(
                submissionId, SubmissionStatus.ACCEPTED, "Accepted", Map.of("message", "Accepted"),
                1L, 2L, 3L, "cpp", "", Instant.now()
            ));
            throw new IllegalStateException("commit failed");
        })).hasMessage("commit failed");

        assertThat(emitter.statuses()).extracting(SubmissionStatusResponse::status)
            .containsExactly(SubmissionStatus.QUEUED);
        assertThat(reload().getStatus()).isEqualTo(SubmissionStatus.QUEUED);
    }

    @Test
    @DisplayName("program output containing NUL is persisted (PostgreSQL itself refuses NUL in TEXT and JSONB)")
    void nulOutputIsPersisted() {
        // The underlying problem, against the real database: a NUL straight into the row fails.
        SubmissionEntity raw = reload();
        raw.setResultDetails(Map.of("userOutput", "a\u0000b"));
        assertThatThrownBy(() -> submissionRepository.saveAndFlush(raw)).isInstanceOf(RuntimeException.class);

        Map<String, Object> body = new java.util.LinkedHashMap<>();
        body.put("message", "Failed on test t1 (Wrong Answer)");
        body.put("input", "1 2");
        body.put("correctOutput", "3");
        body.put("userOutput", "3\u0000");
        submissionService.handleSubmissionCompleted(new SubmissionCompletedEvent(
            submissionId, SubmissionStatus.WRONG_ANSWER, "Wrong Answer", body,
            1L, 2L, 3L, "cpp", "[stdout]\n3\u0000", Instant.now()
        ));

        SubmissionEntity stored = reload();
        assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.WRONG_ANSWER);
        assertThat(stored.getResultDetails()).containsEntry("userOutput", "3\uFFFD");
        assertThat(stored.getJudgeLogs()).isEqualTo("[stdout]\n3\uFFFD");
    }

    private static void await(CountDownLatch latch) {
        try {
            if (!latch.await(30, TimeUnit.SECONDS)) {
                throw new IllegalStateException("test latch was never released");
            }
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(error);
        }
    }
}
