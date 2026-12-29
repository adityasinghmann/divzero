package com.divzero.outbox;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.BDDMockito.given;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.reset;
import static org.mockito.Mockito.verify;

import com.divzero.config.AppProperties;
import com.divzero.dto.RateLimitDecision;
import com.divzero.dto.SubmissionStatusResponse;
import com.divzero.dto.SubmitCodeRequest;
import com.divzero.entity.ProblemEntity;
import com.divzero.entity.Role;
import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionOutboxEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.entity.TestCaseEntity;
import com.divzero.entity.UserEntity;
import com.divzero.event.KafkaPublishException;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.event.SubmissionEventPublisher;
import com.divzero.repository.ProblemRepository;
import com.divzero.repository.SubmissionOutboxRepository;
import com.divzero.repository.SubmissionRepository;
import com.divzero.repository.TestCaseRepository;
import com.divzero.repository.UserRepository;
import com.divzero.service.JwtService;
import com.divzero.service.SubmissionRateLimiter;
import com.divzero.service.SubmissionService;
import com.divzero.service.VerdictService;
import com.divzero.support.MutableClock;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.util.AopTestUtils;
import org.springframework.transaction.IllegalTransactionStateException;
import org.springframework.transaction.support.TransactionTemplate;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

/**
 * The outbox against real PostgreSQL: the atomic write, recovery after a crash, retry and
 * backoff, giving up, concurrent relays and purging.
 *
 * <p>Kafka is replaced by a mocked publisher, because what is under test is what the relay does
 * with the outcome of a send, and the claiming and locking, which are pure PostgreSQL. The real
 * Kafka round trip is covered by SubmissionPipelineIntegrationTest.
 * The relay bean is not started (relay-enabled=false); each test drives passes itself, and a
 * "restarted process" is simply a new relay instance over the same database.
 */
@SpringBootTest
@Testcontainers
@TestPropertySource(properties = {
    "app.jwt.secret=outbox-integration-test-secret-0123456789",
    "spring.kafka.listener.auto-startup=false",
    "spring.kafka.admin.auto-create=false",
    "spring.cache.type=none",
    "app.outbox.relay-enabled=false",
    "app.outbox.max-attempts=3",
    "app.outbox.initial-backoff-ms=1000",
    "app.outbox.max-backoff-ms=4000"
})
class SubmissionOutboxIntegrationTest {

    @Container
    @ServiceConnection
    static final PostgreSQLContainer POSTGRES = new PostgreSQLContainer("postgres:16-alpine");

    @TestConfiguration
    static class ClockOverride {
        @Bean
        @Primary
        MutableClock testClock() {
            // PostgreSQL keeps microseconds; starting on a whole microsecond keeps stored and
            // computed instants comparable.
            return new MutableClock(Instant.now().truncatedTo(ChronoUnit.MICROS));
        }
    }

    @MockitoBean
    private SubmissionEventPublisher publisher;

    /** Always allows; keeps Redis (which this test does not run) out of every submit. */
    @MockitoBean
    private SubmissionRateLimiter rateLimiter;

    @MockitoSpyBean
    private SubmissionOutbox submissionOutbox;

    @Autowired
    private MutableClock clock;
    @Autowired
    private AppProperties appProperties;
    @Autowired
    private SubmissionService submissionService;
    @Autowired
    private VerdictService verdictService;
    @Autowired
    private SubmissionRepository submissionRepository;
    @Autowired
    private SubmissionOutboxRepository outboxRepository;
    @Autowired
    private UserRepository userRepository;
    @Autowired
    private ProblemRepository problemRepository;
    @Autowired
    private TestCaseRepository testCaseRepository;
    @Autowired
    private JwtService jwtService;
    @Autowired
    private TransactionTemplate transactionTemplate;

    private static final CompletableFuture<Void> ACKNOWLEDGED = CompletableFuture.completedFuture(null);

    private String userId;
    private String token;
    private String problemId;

    @BeforeEach
    void seed() {
        // Each test starts with an empty outbox, so "pending" means "this test's rows".
        outboxRepository.deleteAll();
        reset(publisher);
        given(publisher.publishSubmissionCreated(any())).willReturn(ACKNOWLEDGED);
        given(rateLimiter.checkSubmission(any())).willReturn(RateLimitDecision.allow());
        UserEntity user = userRepository.save(UserEntity.builder()
            .name("Ada").username("ada-" + System.nanoTime()).password("hashed").role(Role.USER).build());
        userId = user.getId();
        token = "Bearer " + jwtService.generateToken(user);
        problemId = problemRepository.save(ProblemEntity.builder().title("Sum").description("a+b").build()).getId();
        testCaseRepository.save(TestCaseEntity.builder()
            .problemId(problemId).input("1 2").correctOutput("3").sample(true).build());
    }

    /** What a freshly started process would run: no state shared with any earlier relay. */
    private SubmissionOutboxRelay newRelay() {
        return new SubmissionOutboxRelay(
            appProperties, outboxRepository, submissionOutbox, publisher, submissionService, verdictService,
            transactionTemplate, clock, new SimpleMeterRegistry()
        );
    }

    private String submit(String code) {
        SubmitCodeRequest request = new SubmitCodeRequest();
        request.setProblemId(problemId);
        request.setCode(code);
        ResponseEntity<Object> response = submissionService.submitCode(token, request);
        assertThat(response.getStatusCode()).isEqualTo(HttpStatus.ACCEPTED);
        return ((SubmissionStatusResponse) response.getBody()).submissionId();
    }

    private SubmissionOutboxEntity outboxRow(String submissionId) {
        return outboxRepository.findById(submissionId).orElseThrow();
    }

    private SubmissionEntity submission(String submissionId) {
        return submissionRepository.findById(submissionId).orElseThrow();
    }

    // ── the atomic write ─────────────────────────────────────────────────────

    @Test
    @DisplayName("a crash right after submit loses nothing: a restarted relay publishes the stored event unchanged")
    void recoversAfterCrashBeforePublish() {
        String code = "#include <iostream>\nint main(){ std::cout << \"\\u00e9\" << 1+2; }\n";
        String submissionId = submit(code);

        // Committed together, and nothing was sent: this is the state a crash right after the
        // commit (or a broker outage) leaves behind.
        assertThat(submission(submissionId).getStatus()).isEqualTo(SubmissionStatus.QUEUED);
        SubmissionOutboxEntity pending = outboxRow(submissionId);
        assertThat(pending.getPublishedAt()).isNull();
        assertThat(pending.getAttempts()).isZero();
        verify(publisher, never()).publishSubmissionCreated(any());

        List<SubmissionCreatedEvent> sent = new ArrayList<>();
        doAnswer(invocation -> {
            sent.add(invocation.getArgument(0));
            return ACKNOWLEDGED;
        }).when(publisher).publishSubmissionCreated(any());

        assertThat(newRelay().publishPending()).isEqualTo(1);

        assertThat(sent).hasSize(1);
        SubmissionCreatedEvent event = sent.get(0);
        assertThat(event.submissionId()).isEqualTo(submissionId);
        assertThat(event.userId()).isEqualTo(userId);
        assertThat(event.problemId()).isEqualTo(problemId);
        assertThat(event.code()).isEqualTo(code);
        assertThat(event.language()).isEqualTo("cpp");
        assertThat(event.createdAt()).isNotNull();
        assertThat(outboxRow(submissionId).getPublishedAt()).isEqualTo(clock.instant());
    }

    @Test
    @DisplayName("if the outbox row cannot be written, the submission row is rolled back with it")
    void outboxFailureRollsBackTheSubmission() {
        // Stubbed on the spy behind the transactional proxy, so the MANDATORY check still runs.
        SubmissionOutbox spy = AopTestUtils.getUltimateTargetObject(submissionOutbox);
        doThrow(new DataIntegrityViolationException("outbox insert failed")).when(spy).enqueue(any());
        SubmitCodeRequest request = new SubmitCodeRequest();
        request.setProblemId(problemId);
        request.setCode("int main(){}");

        assertThatThrownBy(() -> submissionService.submitCode(token, request))
            .isInstanceOf(DataIntegrityViolationException.class);

        // The submission row had already been flushed (the outbox references it), and still left nothing.
        assertThat(submissionRepository.findTop100ByProblemIdAndUserIdOrderByTimeDesc(problemId, userId)).isEmpty();
        assertThat(outboxRepository.count()).isZero();
    }

    @Test
    @DisplayName("the outbox refuses a write outside the submission's transaction")
    void enqueueRequiresATransaction() {
        assertThatThrownBy(() -> submissionOutbox.enqueue(
            new SubmissionCreatedEvent("x", userId, problemId, "int main(){}", "cpp", Instant.now())
        )).isInstanceOf(IllegalTransactionStateException.class);
    }

    // ── retries ──────────────────────────────────────────────────────────────

    @Test
    @DisplayName("failed sends are recorded and retried with growing backoff until the broker accepts the event")
    void retriesWithBackoff() {
        String submissionId = submit("int main(){}");
        AtomicInteger calls = new AtomicInteger();
        doAnswer(invocation -> {
            if (calls.incrementAndGet() <= 2) {
                throw new KafkaPublishException("Failed to publish", new TimeoutException("no broker"));
            }
            return ACKNOWLEDGED;
        }).when(publisher).publishSubmissionCreated(any());
        SubmissionOutboxRelay relay = newRelay();

        relay.publishPending();
        SubmissionOutboxEntity afterFirst = outboxRow(submissionId);
        assertThat(afterFirst.getAttempts()).isEqualTo(1);
        assertThat(afterFirst.getLastError()).contains("no broker");
        assertThat(afterFirst.getNextAttemptAt()).isEqualTo(clock.instant().plusSeconds(1));

        // Not due yet: no send at all, so an outage is not hammered.
        relay.publishPending();
        assertThat(calls).hasValue(1);

        clock.advance(Duration.ofSeconds(1));
        relay.publishPending();
        assertThat(outboxRow(submissionId).getAttempts()).isEqualTo(2);
        assertThat(outboxRow(submissionId).getNextAttemptAt()).isEqualTo(clock.instant().plusSeconds(2));

        clock.advance(Duration.ofSeconds(2));
        assertThat(relay.publishPending()).isEqualTo(1);
        SubmissionOutboxEntity published = outboxRow(submissionId);
        assertThat(published.getPublishedAt()).isNotNull();
        assertThat(published.getAbandonedAt()).isNull();
        assertThat(calls).hasValue(3);
        // Still waiting for the judge, never failed on account of the outage.
        assertThat(submission(submissionId).getStatus()).isEqualTo(SubmissionStatus.QUEUED);
    }

    @Test
    @DisplayName("after the last attempt the row is abandoned and the submission made INTERNAL_ERROR; a late delivery is never judged")
    void abandonsAfterMaxAttempts() {
        String submissionId = submit("int main(){}");
        doThrow(new KafkaPublishException("Failed to publish", new TimeoutException("no broker")))
            .when(publisher).publishSubmissionCreated(any());
        SubmissionOutboxRelay relay = newRelay();

        for (int attempt = 0; attempt < 3; attempt++) {
            relay.publishPending();
            clock.advance(Duration.ofSeconds(10));
        }

        SubmissionOutboxEntity abandoned = outboxRow(submissionId);
        assertThat(abandoned.getAttempts()).isEqualTo(3);
        assertThat(abandoned.getAbandonedAt()).isNotNull();
        assertThat(abandoned.getPublishedAt()).isNull();
        SubmissionEntity failed = submission(submissionId);
        assertThat(failed.getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        assertThat(failed.getResultDetails()).containsEntry("message", "Error while submitting code");
        assertThat(failed.getResultDetails().toString()).doesNotContain("no broker");

        // One of those "failed" sends may have reached Kafka after all. The judge must skip it.
        assertThat(submissionService.markRunning(submissionId)).isFalse();
        assertThat(submission(submissionId).getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        // And the relay never sends an abandoned row again.
        clock.advance(Duration.ofHours(1));
        assertThat(relay.publishPending()).isZero();
    }

    @Test
    @DisplayName("abandoning a row whose event was delivered and judged after all leaves the verdict alone")
    void abandonDoesNotOverwriteAVerdict() {
        String submissionId = submit("int main(){}");
        // The ambiguous case: every send "timed out", but the first one was delivered and judged.
        submissionService.markRunning(submissionId);
        submissionService.handleSubmissionCompleted(new com.divzero.event.SubmissionCompletedEvent(
            submissionId, SubmissionStatus.ACCEPTED, "Accepted", Map.of("message", "Accepted"),
            1L, 2L, 3L, "cpp", "", Instant.now()
        ));
        doThrow(new KafkaPublishException("Failed to publish", new TimeoutException("ack lost")))
            .when(publisher).publishSubmissionCreated(any());
        SubmissionOutboxRelay relay = newRelay();

        for (int attempt = 0; attempt < 3; attempt++) {
            relay.publishPending();
            clock.advance(Duration.ofSeconds(10));
        }

        assertThat(outboxRow(submissionId).getAbandonedAt()).isNotNull();
        assertThat(submission(submissionId).getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
        assertThat(submission(submissionId).getResultDetails()).containsEntry("message", "Accepted");
    }

    // ── concurrency and crashes ──────────────────────────────────────────────

    @Test
    @DisplayName("relays on several instances, draining at once, send every row exactly once")
    void concurrentRelaysNeverDoubleSend() throws Exception {
        List<String> ids = new ArrayList<>();
        for (int i = 0; i < 60; i++) {
            ids.add(submit("int main(){ return " + i + "; }"));
        }
        Map<String, AtomicInteger> sends = new ConcurrentHashMap<>();
        doAnswer(invocation -> {
            SubmissionCreatedEvent event = invocation.getArgument(0);
            sends.computeIfAbsent(event.submissionId(), id -> new AtomicInteger()).incrementAndGet();
            Thread.sleep(3); // a broker round trip, so passes genuinely overlap
            return ACKNOWLEDGED;
        }).when(publisher).publishSubmissionCreated(any());
        appProperties.getOutbox().setBatchSize(7);

        // Four relays: two "instances" with two drain threads each (more than one process would
        // ever run, to make overlap certain).
        List<SubmissionOutboxRelay> relays = List.of(newRelay(), newRelay(), newRelay(), newRelay());
        ExecutorService pool = Executors.newFixedThreadPool(relays.size());
        try {
            CountDownLatch start = new CountDownLatch(1);
            List<Future<?>> drains = new ArrayList<>();
            for (SubmissionOutboxRelay relay : relays) {
                drains.add(pool.submit(() -> {
                    start.await();
                    while (outboxRepository.countPending() > 0) {
                        relay.publishPending();
                    }
                    return null;
                }));
            }
            start.countDown();
            for (Future<?> drain : drains) {
                drain.get(60, TimeUnit.SECONDS);
            }
        } finally {
            pool.shutdownNow();
            appProperties.getOutbox().setBatchSize(50);
        }

        assertThat(sends.keySet()).containsExactlyInAnyOrderElementsOf(ids);
        assertThat(sends.values()).allSatisfy(count -> assertThat(count).hasValue(1));
        assertThat(ids).allSatisfy(id -> assertThat(outboxRow(id).getPublishedAt()).isNotNull());
    }

    @Test
    @DisplayName("rows claimed by a relay that died mid-batch are released with its transaction and sent by another")
    void crashedRelayReleasesItsClaim() throws Exception {
        String submissionId = submit("int main(){}");
        CountDownLatch claimed = new CountDownLatch(1);
        CountDownLatch crash = new CountDownLatch(1);

        // The "crashing" relay claims the row and dies before recording anything.
        Future<?> dying = Executors.newSingleThreadExecutor().submit(() -> {
            try {
                transactionTemplate.executeWithoutResult(status -> {
                    assertThat(outboxRepository.claimDue(clock.instant(), 10)).hasSize(1);
                    claimed.countDown();
                    try {
                        crash.await(30, TimeUnit.SECONDS);
                    } catch (InterruptedException interrupted) {
                        Thread.currentThread().interrupt();
                    }
                    throw new IllegalStateException("process died");
                });
            } catch (IllegalStateException expected) {
                // rolled back
            }
        });
        assertThat(claimed.await(10, TimeUnit.SECONDS)).isTrue();

        // While it holds the row, another relay skips it instead of waiting or double-sending.
        SubmissionOutboxRelay survivor = newRelay();
        assertThat(survivor.publishPending()).isZero();
        verify(publisher, never()).publishSubmissionCreated(any());

        crash.countDown();
        dying.get(10, TimeUnit.SECONDS);

        assertThat(survivor.publishPending()).isEqualTo(1);
        verify(publisher).publishSubmissionCreated(any());
        assertThat(outboxRow(submissionId).getPublishedAt()).isNotNull();
    }

    // ── retention ────────────────────────────────────────────────────────────

    @Test
    @DisplayName("finished rows are purged after the retention period; pending rows never are")
    void purgesOnlyFinishedRows() {
        String published = submit("int main(){ return 1; }");
        newRelay().publishPending();
        String pending = submit("int main(){ return 2; }");
        // Not due for a long time, so no pass publishes it before the purge runs.
        transactionTemplate.executeWithoutResult(status -> {
            SubmissionOutboxEntity row = outboxRepository.findById(pending).orElseThrow();
            row.setNextAttemptAt(clock.instant().plus(Duration.ofDays(30)));
        });

        clock.advance(Duration.ofMillis(appProperties.getOutbox().getRetentionMs()).plusMinutes(5));
        newRelay().publishPending();

        assertThat(outboxRepository.findById(published)).isEmpty();
        assertThat(outboxRepository.findById(pending)).isPresent();
        // The submission itself is history and is never purged.
        assertThat(submissionRepository.findById(published)).isPresent();
    }
}
