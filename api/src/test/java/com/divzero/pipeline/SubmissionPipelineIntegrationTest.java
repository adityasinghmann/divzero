package com.divzero.pipeline;

import static org.assertj.core.api.Assertions.assertThat;
import static org.awaitility.Awaitility.await;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.BDDMockito.given;
import static org.mockito.Mockito.atLeast;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.reset;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;

import com.divzero.config.AppProperties;
import com.divzero.dto.JudgeResult;
import com.divzero.dto.RateLimitDecision;
import com.divzero.dto.SubmissionStatusResponse;
import com.divzero.dto.SubmitCodeRequest;
import com.divzero.entity.ProblemEntity;
import com.divzero.entity.Role;
import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.entity.TestCaseEntity;
import com.divzero.entity.UserEntity;
import com.divzero.event.KafkaPublishException;
import com.divzero.event.SubmissionCompletedEvent;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.event.SubmissionEventPublisher;
import com.divzero.repository.ProblemRepository;
import com.divzero.repository.SubmissionOutboxRepository;
import com.divzero.repository.SubmissionRepository;
import com.divzero.repository.TestCaseRepository;
import com.divzero.repository.UserRepository;
import com.divzero.service.JudgeService;
import com.divzero.service.JwtService;
import com.divzero.service.SubmissionRateLimiter;
import com.divzero.service.SubmissionService;
import com.divzero.service.SubmissionStatusStreamService;
import com.divzero.sse.RecordingSseEmitter;
import com.divzero.sse.SseEmitterFactory;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicBoolean;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.kafka.config.KafkaListenerEndpointRegistry;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.listener.MessageListenerContainer;
import org.springframework.kafka.test.utils.ContainerTestUtils;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.context.TestPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.kafka.KafkaContainer;

/**
 * Exercises the real Kafka round trip: POST /submit-code writes the submission and its outbox row,
 * the relay publishes SubmissionCreated, the judge worker persists the verdict and announces it,
 * and every completion listener and SSE stream sees the committed row.
 *
 * <p>The judge itself is stubbed (no Docker-in-Docker for the sandbox). Everything else, the
 * outbox relay, PostgreSQL and Kafka, is real. The interesting cases are the failure ones: a send
 * reported as failed that did reach Kafka (duplicate), a row abandoned whose event shows up
 * late, a duplicate or out-of-order completion, and a completion event that is never published.
 */
// The default MOCK web environment is required: SecurityConfig.securityFilterChain needs the
// HttpSecurity bean, which only exists in a servlet web context. No HTTP is issued here.
@SpringBootTest
@Testcontainers
@TestPropertySource(properties = {
    "app.jwt.secret=pipeline-integration-test-secret-0123456789",
    "spring.cache.type=none",
    // Fast retries, so the failure scenarios below finish in seconds.
    "app.outbox.poll-interval-ms=100",
    "app.outbox.initial-backoff-ms=200",
    "app.outbox.max-backoff-ms=400",
    "app.outbox.max-attempts=3",
    // The reconciliation safety net is asserted on; make it quick.
    "app.sse.heartbeat-interval-ms=1000"
})
class SubmissionPipelineIntegrationTest {

    @Container
    @ServiceConnection
    static final PostgreSQLContainer POSTGRES = new PostgreSQLContainer("postgres:16-alpine");

    /**
     * Postgres is wired with @ServiceConnection, but Kafka cannot be: Spring Boot 3.3 ships
     * connection-details factories only for the older Confluent-based KafkaContainer, and support
     * for org.testcontainers.kafka.KafkaContainer arrives in Boot 3.4. Registering the bootstrap
     * servers by hand keeps the test on apache/kafka:4.2.2 -- the same broker image the compose
     * stack runs -- instead of swapping in a different broker just to satisfy the annotation.
     */
    @Container
    static final KafkaContainer KAFKA = new KafkaContainer("apache/kafka:4.2.2");

    @DynamicPropertySource
    static void kafkaProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.kafka.bootstrap-servers", KAFKA::getBootstrapServers);
    }

    private static final Duration TIMEOUT = Duration.ofSeconds(60);
    private static final Duration POLL = Duration.ofMillis(100);

    /** Stubbed so the pipeline can be exercised without Docker-in-Docker for the sandbox. */
    @MockitoBean
    private JudgeService judgeService;

    /** A spy around the real publisher, so a test can make a real send report failure. */
    @MockitoSpyBean
    private SubmissionEventPublisher eventPublisher;

    /** Always allows; keeps Redis (which this test does not run) out of every submit. */
    @MockitoBean
    private SubmissionRateLimiter rateLimiter;

    /** Lets the test read what an SSE stream was sent without a servlet container. */
    @MockitoBean
    private SseEmitterFactory sseEmitterFactory;

    @Autowired
    private SubmissionService submissionService;
    @Autowired
    private SubmissionStatusStreamService streamService;
    @Autowired
    private TestCaseRepository testCaseRepository;
    @Autowired
    private KafkaTemplate<String, Object> kafkaTemplate;
    @Autowired
    private AppProperties appProperties;
    @Autowired
    private SubmissionRepository submissionRepository;
    @Autowired
    private SubmissionOutboxRepository outboxRepository;
    @Autowired
    private UserRepository userRepository;
    @Autowired
    private ProblemRepository problemRepository;
    @Autowired
    private JwtService jwtService;
    @Autowired
    private KafkaListenerEndpointRegistry listenerRegistry;

    private String userId;
    private String token;
    private String problemId;

    @BeforeEach
    void seed() {
        // The completion listener starts at the end of the topic (auto.offset.reset=latest), so a
        // test must not publish before every listener owns its partitions.
        for (MessageListenerContainer container : listenerRegistry.getListenerContainers()) {
            ContainerTestUtils.waitForAssignment(container, appProperties.getKafka().getTopicPartitions());
        }

        UserEntity user = userRepository.save(UserEntity.builder()
            .name("Ada")
            .username("ada-" + System.nanoTime())
            .password("hashed")
            .role(Role.USER)
            .build());
        userId = user.getId();
        token = "Bearer " + jwtService.generateToken(user);

        problemId = problemRepository.save(ProblemEntity.builder()
            .title("Sum")
            .description("add two numbers")
            .build()).getId();
        testCaseRepository.save(TestCaseEntity.builder()
            .problemId(problemId).input("1 2").correctOutput("3").sample(true).build());

        given(rateLimiter.checkSubmission(any())).willReturn(RateLimitDecision.allow());
        given(judgeService.judge(any(SubmissionCreatedEvent.class))).willReturn(acceptedResult());
        given(sseEmitterFactory.create(anyLong())).willAnswer(invocation -> new RecordingSseEmitter());
    }

    private static JudgeResult acceptedResult() {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("message", "Accepted");
        body.put("status", "All tests passed!");
        return new JudgeResult(
            SubmissionStatus.ACCEPTED,
            SubmissionStatus.ACCEPTED.displayVerdict(),
            body,
            12L,
            34L,
            2048L,
            "cpp",
            "[stubbed judge]"
        );
    }

    /** A row with no outbox entry, for tests that drive Kafka by hand. */
    private String queuedSubmission() {
        return submissionRepository.save(SubmissionEntity.builder()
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

    private String submitThroughTheApi() {
        SubmitCodeRequest request = new SubmitCodeRequest();
        request.setProblemId(problemId);
        request.setCode("int main(){}");
        ResponseEntity<Object> response = submissionService.submitCode(token, request);
        assertThat(response.getStatusCode()).isEqualTo(HttpStatus.ACCEPTED);
        return ((SubmissionStatusResponse) response.getBody()).submissionId();
    }

    private SubmissionEntity reload(String submissionId) {
        return submissionRepository.findById(submissionId).orElseThrow();
    }

    private void verifyJudgedTimes(String submissionId, int times) {
        verify(judgeService, times(times)).judge(argThat(event -> submissionId.equals(event.submissionId())));
    }

    // ── the happy path ───────────────────────────────────────────────────────

    @Test
    @DisplayName("submit answers 202, the outbox relay publishes, and the judge's verdict is persisted")
    void submissionIsJudgedThroughTheOutbox() {
        long started = System.nanoTime();
        String submissionId = submitThroughTheApi();
        // The request never waited on Kafka, let alone the judge.
        assertThat(Duration.ofNanos(System.nanoTime() - started)).isLessThan(Duration.ofSeconds(5));

        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() -> {
            SubmissionEntity stored = reload(submissionId);
            assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
            assertThat(stored.getVerdict()).isEqualTo("Accepted");
            assertThat(stored.getCompileTimeMs()).isEqualTo(12L);
            assertThat(stored.getExecutionTimeMs()).isEqualTo(34L);
            assertThat(stored.getMemoryUsageKb()).isEqualTo(2048L);
            assertThat(stored.getResultDetails()).containsEntry("status", "All tests passed!");
        });
        assertThat(outboxRepository.findById(submissionId).orElseThrow().getPublishedAt()).isNotNull();
        verifyJudgedTimes(submissionId, 1);
    }

    @Test
    @DisplayName("a SubmissionCreated event published directly (the existing schema) is judged as before")
    void submissionReachesTerminalStatus() {
        String submissionId = queuedSubmission();

        eventPublisher.publishSubmissionCreated(new SubmissionCreatedEvent(
            submissionId,
            userId,
            problemId,
            "int main(){}",
            "cpp",
            Instant.now()
        ));

        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() -> {
            SubmissionEntity stored = reload(submissionId);
            assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
            assertThat(stored.getExecutionTimeMs()).isEqualTo(34L);
        });
    }

    // ── duplicates and lost messages ─────────────────────────────────────────

    @Test
    @DisplayName("replaying a completion event with a different outcome leaves the terminal submission untouched")
    void duplicateCompletionEventIsIgnored() {
        String submissionId = queuedSubmission();

        eventPublisher.publishSubmissionCompleted(SubmissionCompletedEvent.fromJudgeResult(submissionId, acceptedResult()));
        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() ->
            assertThat(reload(submissionId).getStatus()).isEqualTo(SubmissionStatus.ACCEPTED)
        );

        // Replay the same submission with a *different* outcome. If the transition guard were
        // missing, this would overwrite the stored verdict.
        Map<String, Object> wrongBody = new LinkedHashMap<>();
        wrongBody.put("message", "Failed on test t1 (Wrong Answer)");
        eventPublisher.publishSubmissionCompleted(new SubmissionCompletedEvent(
            submissionId,
            SubmissionStatus.WRONG_ANSWER,
            SubmissionStatus.WRONG_ANSWER.displayVerdict(),
            wrongBody,
            999L,
            999L,
            999L,
            "cpp",
            "[duplicate]",
            Instant.now()
        ));

        // Give the listener room to consume and (correctly) do nothing, then assert nothing moved.
        await()
            .during(Duration.ofSeconds(3))
            .atMost(TIMEOUT)
            .pollInterval(POLL)
            .untilAsserted(() -> {
                SubmissionEntity stored = reload(submissionId);
                assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
                assertThat(stored.getVerdict()).isEqualTo("Accepted");
                assertThat(stored.getCompileTimeMs()).isEqualTo(12L);
                assertThat(stored.getExecutionTimeMs()).isEqualTo(34L);
            });
    }

    @Test
    @DisplayName("a send reported as failed that did reach Kafka is retried; the duplicate is skipped and the code judged once")
    void ambiguousSendIsRetriedAndTheDuplicateIsHarmless() throws Exception {
        AtomicBoolean firstSend = new AtomicBoolean(true);
        // The record really is sent; only the acknowledgement is "lost", which is the case that
        // used to fail the request with a 500 and an INTERNAL_ERROR verdict.
        doAnswer(invocation -> {
            Object acknowledged = invocation.callRealMethod();
            if (firstSend.getAndSet(false)) {
                throw new KafkaPublishException("ack lost", new TimeoutException());
            }
            return acknowledged;
        }).when(eventPublisher).publishSubmissionCreated(any());

        String submissionId = submitThroughTheApi();

        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() -> {
            assertThat(outboxRepository.findById(submissionId).orElseThrow().getPublishedAt()).isNotNull();
            assertThat(reload(submissionId).getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
        });
        assertThat(outboxRepository.findById(submissionId).orElseThrow().getAttempts()).isEqualTo(1);
        verify(eventPublisher, times(2)).publishSubmissionCreated(argThat(e -> submissionId.equals(e.submissionId())));

        // Both copies are in the topic. Once a probe on the same partition (same key order) is
        // judged, the duplicate has certainly been consumed too, and must not have re-run the code.
        String probeId = queuedSubmission();
        kafkaTemplate.send(appProperties.getKafka().getTopics().getSubmissionCreated(), submissionId,
            new SubmissionCreatedEvent(probeId, userId, problemId, "int main(){}", "cpp", Instant.now()))
            .get(30, TimeUnit.SECONDS);
        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() ->
            assertThat(reload(probeId).getStatus()).isEqualTo(SubmissionStatus.ACCEPTED)
        );
        verifyJudgedTimes(submissionId, 1);
        assertThat(reload(submissionId).getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
    }

    @Test
    @DisplayName("a row abandoned after repeated failures is INTERNAL_ERROR, and if its event turns up late the code is never run")
    void abandonedSubmissionIsNeverJudged() throws Exception {
        doThrow(new KafkaPublishException("broker timeout", new TimeoutException()))
            .when(eventPublisher).publishSubmissionCreated(any());

        String submissionId = submitThroughTheApi();

        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() -> {
            assertThat(outboxRepository.findById(submissionId).orElseThrow().getAbandonedAt()).isNotNull();
            assertThat(reload(submissionId).getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
        });
        assertThat(reload(submissionId).getResultDetails()).containsEntry("message", "Error while submitting code");
        reset(eventPublisher);

        // One of those sends reached the broker after all (a producer retry), followed by a probe
        // on the same partition. Partitions are consumed in order, so once the probe is judged
        // the late record has definitely been through the judge worker.
        String topic = appProperties.getKafka().getTopics().getSubmissionCreated();
        String probeId = queuedSubmission();
        kafkaTemplate.send(topic, 0, submissionId, new SubmissionCreatedEvent(
            submissionId, userId, problemId, "int main(){}", "cpp", Instant.now()
        )).get(30, TimeUnit.SECONDS);
        kafkaTemplate.send(topic, 0, probeId, new SubmissionCreatedEvent(
            probeId, userId, problemId, "int main(){}", "cpp", Instant.now()
        )).get(30, TimeUnit.SECONDS);

        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() ->
            assertThat(reload(probeId).getStatus()).isEqualTo(SubmissionStatus.ACCEPTED)
        );
        verify(judgeService, never()).judge(argThat(event -> submissionId.equals(event.submissionId())));
        assertThat(reload(submissionId).getStatus()).isEqualTo(SubmissionStatus.INTERNAL_ERROR);
    }

    @Test
    @DisplayName("if the completion event cannot be published, the verdict is still persisted and reaches SSE via reconciliation")
    void lostCompletionNotificationLosesNothing() {
        doThrow(new KafkaPublishException("broker gone", new TimeoutException()))
            .when(eventPublisher).publishSubmissionCompleted(any());
        String submissionId = queuedSubmission();
        RecordingSseEmitter emitter = (RecordingSseEmitter) streamService.subscribe(token, submissionId);

        eventPublisher.publishSubmissionCreated(new SubmissionCreatedEvent(
            submissionId, userId, problemId, "int main(){}", "cpp", Instant.now()
        ));

        // The judge persisted the verdict itself, so nothing depended on the lost event.
        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() ->
            assertThat(reload(submissionId).getStatus()).isEqualTo(SubmissionStatus.ACCEPTED)
        );
        // The stream holder heard nothing over Kafka; the heartbeat's database read delivers it.
        await().atMost(TIMEOUT).pollInterval(POLL).until(emitter::isCompleted);
        assertThat(emitter.statuses()).extracting(SubmissionStatusResponse::status).endsWith(SubmissionStatus.ACCEPTED);
        verify(eventPublisher, atLeast(1)).publishSubmissionCompleted(any());
        // Not judged again: the failed notification is not retried by re-running the listener.
        verifyJudgedTimes(submissionId, 1);
    }

    // ── SSE ──────────────────────────────────────────────────────────────────

    @Test
    @DisplayName("an SSE subscriber gets the verdict from the committed row once the completion event is consumed")
    void subscriberReceivesPersistedVerdict() {
        String submissionId = queuedSubmission();
        RecordingSseEmitter emitter = (RecordingSseEmitter) streamService.subscribe(token, submissionId);
        assertThat(emitter.statuses()).extracting(SubmissionStatusResponse::status)
            .containsExactly(SubmissionStatus.QUEUED);

        eventPublisher.publishSubmissionCompleted(
            SubmissionCompletedEvent.fromJudgeResult(submissionId, acceptedResult())
        );

        await().atMost(TIMEOUT).pollInterval(POLL).until(emitter::isCompleted);
        SubmissionStatusResponse last = emitter.statuses().get(emitter.statuses().size() - 1);
        assertThat(last.status()).isEqualTo(SubmissionStatus.ACCEPTED);
        assertThat(last.executionTimeMs()).isEqualTo(34L);
        assertThat(last.result()).containsEntry("message", "Accepted");
        // The payload is built from the row, so the row must already hold the same verdict.
        SubmissionEntity stored = reload(submissionId);
        assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
        assertThat(stored.getResultDetails()).containsEntry("message", "Accepted");
    }

    @Test
    @DisplayName("a client that connects after the verdict gets it as the snapshot, with its details")
    void lateSubscriberSeesTerminalSnapshot() {
        String submissionId = submitThroughTheApi();
        await().atMost(TIMEOUT).pollInterval(POLL).untilAsserted(() ->
            assertThat(reload(submissionId).getStatus()).isEqualTo(SubmissionStatus.ACCEPTED)
        );

        RecordingSseEmitter emitter = (RecordingSseEmitter) streamService.subscribe(token, submissionId);

        assertThat(emitter.statuses()).extracting(SubmissionStatusResponse::status)
            .containsExactly(SubmissionStatus.ACCEPTED);
        assertThat(emitter.statuses().get(0).result()).containsEntry("status", "All tests passed!");
        assertThat(emitter.isCompleted()).isTrue();
    }
}
