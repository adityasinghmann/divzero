package com.divzero.pipeline;

import static org.assertj.core.api.Assertions.assertThat;
import static org.awaitility.Awaitility.await;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.BDDMockito.given;

import com.divzero.config.AppProperties;
import com.divzero.dto.JudgeResult;
import com.divzero.entity.ProblemEntity;
import com.divzero.entity.Role;
import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.entity.UserEntity;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.exception.JudgeInfrastructureException;
import com.divzero.repository.ProblemRepository;
import com.divzero.repository.SubmissionRepository;
import com.divzero.repository.UserRepository;
import com.divzero.service.JudgeService;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.context.TestPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.kafka.KafkaContainer;

/**
 * The judge consumer under a backlog that takes far longer than max.poll.interval.ms, and under a
 * failing Docker. Real Kafka and PostgreSQL, stubbed judge.
 *
 * <p>Load tests found that a backlog polled in one go evicted the consumer from its group mid-way,
 * after which a second thread judged the same submissions again (22% of them at two threads).
 */
@SpringBootTest
@Testcontainers
@TestPropertySource(properties = {
    "app.jwt.secret=judge-backlog-integration-test-secret-0123456789",
    "spring.cache.type=none",
    "app.outbox.relay-enabled=false",
    "app.judge.concurrency=2",
    "app.judge.max-poll-interval-ms=4000",
    "app.kafka.retry-backoff-ms=200"
})
class JudgeBacklogIntegrationTest {

    private static final int BACKLOG = 24;
    private static final long JUDGEMENT_MS = 700;

    @Container
    @ServiceConnection
    static final PostgreSQLContainer POSTGRES = new PostgreSQLContainer("postgres:16-alpine");

    @Container
    static final KafkaContainer KAFKA = new KafkaContainer("apache/kafka:4.2.2");

    @DynamicPropertySource
    static void kafkaProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.kafka.bootstrap-servers", KAFKA::getBootstrapServers);
    }

    @MockitoBean
    private JudgeService judgeService;

    @Autowired
    private KafkaTemplate<String, Object> kafkaTemplate;
    @Autowired
    private AppProperties appProperties;
    @Autowired
    private SubmissionRepository submissionRepository;
    @Autowired
    private UserRepository userRepository;
    @Autowired
    private ProblemRepository problemRepository;

    private final Map<String, AtomicInteger> judged = new ConcurrentHashMap<>();
    private String userId;
    private String problemId;

    @BeforeEach
    void seed() {
        userId = userRepository.save(UserEntity.builder()
            .name("Ada").username("ada-" + System.nanoTime()).password("hashed").role(Role.USER).build()).getId();
        problemId = problemRepository.save(ProblemEntity.builder().title("Sum").description("a+b").build()).getId();
    }

    private String enqueue() throws Exception {
        String id = submissionRepository.save(SubmissionEntity.builder()
            .userId(userId).problemId(problemId)
            .status(SubmissionStatus.QUEUED).verdict(SubmissionStatus.QUEUED.displayVerdict())
            .language("cpp").judgeLogs("").build()).getId();
        kafkaTemplate.send(
            appProperties.getKafka().getTopics().getSubmissionCreated(),
            id,
            new SubmissionCreatedEvent(id, userId, problemId, "int main(){}", "cpp", Instant.now())
        ).get(30, TimeUnit.SECONDS);
        return id;
    }

    private SubmissionStatus statusOf(String id) {
        return submissionRepository.findById(id).orElseThrow().getStatus();
    }

    private static JudgeResult accepted() {
        return new JudgeResult(SubmissionStatus.ACCEPTED, "Accepted", Map.of("message", "Accepted"), 1L, 1L, 1L, "cpp", "");
    }

    @Test
    @DisplayName("a backlog longer than max.poll.interval.ms is judged exactly once per submission, with two threads")
    void backlogIsJudgedExactlyOnce() throws Exception {
        given(judgeService.judge(any(SubmissionCreatedEvent.class))).willAnswer(invocation -> {
            SubmissionCreatedEvent event = invocation.getArgument(0);
            judged.computeIfAbsent(event.submissionId(), id -> new AtomicInteger()).incrementAndGet();
            Thread.sleep(JUDGEMENT_MS);
            return accepted();
        });

        List<String> ids = new ArrayList<>();
        for (int i = 0; i < BACKLOG; i++) {
            ids.add(enqueue());
        }

        await().atMost(Duration.ofSeconds(120)).pollInterval(Duration.ofMillis(250)).untilAsserted(() ->
            assertThat(ids).allSatisfy(id -> assertThat(statusOf(id)).isEqualTo(SubmissionStatus.ACCEPTED))
        );
        assertThat(judged.keySet()).containsExactlyInAnyOrderElementsOf(ids);
        assertThat(judged.values()).allSatisfy(times -> assertThat(times).hasValue(1));
    }

    @Test
    @DisplayName("a Docker failure is retried and then judged normally; only a lasting one becomes INTERNAL_ERROR")
    void dockerFailureIsRetried() throws Exception {
        String recovers = enqueueWithDockerFailures(1);
        await().atMost(Duration.ofSeconds(60)).untilAsserted(() ->
            assertThat(statusOf(recovers)).isEqualTo(SubmissionStatus.ACCEPTED)
        );
        assertThat(judged.get(recovers)).hasValue(2);

        String neverRecovers = enqueueWithDockerFailures(Integer.MAX_VALUE);
        await().atMost(Duration.ofSeconds(60)).untilAsserted(() ->
            assertThat(statusOf(neverRecovers)).isEqualTo(SubmissionStatus.INTERNAL_ERROR)
        );
        assertThat(judged.get(neverRecovers)).hasValue(appProperties.getKafka().getRetryMaxAttempts());
    }

    private String enqueueWithDockerFailures(int failures) throws Exception {
        given(judgeService.judge(argThat(event -> event != null))).willAnswer(invocation -> {
            SubmissionCreatedEvent event = invocation.getArgument(0);
            int attempt = judged.computeIfAbsent(event.submissionId(), id -> new AtomicInteger()).incrementAndGet();
            if (attempt <= failures) {
                throw new JudgeInfrastructureException("docker down");
            }
            return accepted();
        });
        return enqueue();
    }
}
