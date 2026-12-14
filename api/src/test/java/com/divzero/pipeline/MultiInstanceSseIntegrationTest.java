package com.divzero.pipeline;

import static org.assertj.core.api.Assertions.assertThat;
import static org.awaitility.Awaitility.await;

import com.divzero.DivZeroApplication;
import com.divzero.config.AppProperties;
import com.divzero.config.CompletionGroupIdEnvironmentPostProcessor;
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
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.stream.Stream;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.AdminClientConfig;
import org.apache.kafka.clients.consumer.OffsetAndMetadata;
import org.apache.kafka.common.TopicPartition;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.boot.web.servlet.context.ServletWebServerApplicationContext;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.support.SendResult;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.kafka.KafkaContainer;

/**
 * Several API instances behind one load balancer: the client's SSE connection lands on one of
 * them, the verdict is produced elsewhere, and every instance must still deliver it.
 *
 * <p>Each instance is a complete application (its own Spring context, embedded Tomcat on a random
 * port, Kafka consumers, SSE registry), sharing only PostgreSQL and Kafka, exactly as separate
 * processes would. The client talks real HTTP and reads the real event stream.
 * <ul>
 *   <li><b>A</b> holds the client's stream. Its reconciliation heartbeat is set far beyond the
 *       test's patience, so a verdict that reaches A's client did so through A's own Kafka
 *       completion consumer.</li>
 *   <li><b>B</b> is another API instance, also consuming completions (its own consumer group).</li>
 *   <li><b>C</b> holds a stream but consumes nothing from Kafka (an instance that missed the
 *       event); only its database reconciliation can deliver the verdict.</li>
 * </ul>
 */
@Testcontainers
class MultiInstanceSseIntegrationTest {

    @Container
    static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

    @Container
    static final KafkaContainer KAFKA = new KafkaContainer("apache/kafka:3.7.0");

    private static final Duration TIMEOUT = Duration.ofSeconds(30);
    private static final ObjectMapper JSON = new ObjectMapper();

    private static ConfigurableApplicationContext instanceA;
    private static ConfigurableApplicationContext instanceB;
    private static ConfigurableApplicationContext instanceC;
    private static AdminClient kafkaAdmin;
    private static final HttpClient HTTP = HttpClient.newHttpClient();

    @BeforeAll
    static void startInstances() throws Exception {
        instanceA = start("a", "app.sse.heartbeat-interval-ms=600000");
        instanceB = start("b", "app.sse.heartbeat-interval-ms=600000");
        instanceC = start("c", "app.sse.heartbeat-interval-ms=1000", "spring.kafka.listener.auto-startup=false");
        kafkaAdmin = AdminClient.create(Map.of(AdminClientConfig.BOOTSTRAP_SERVERS_CONFIG, KAFKA.getBootstrapServers()));
        awaitCompletionConsumersReady();
    }

    @AfterAll
    static void stopInstances() {
        Stream.of(instanceA, instanceB, instanceC).filter(java.util.Objects::nonNull).forEach(ConfigurableApplicationContext::close);
        if (kafkaAdmin != null) {
            kafkaAdmin.close();
        }
    }

    private static ConfigurableApplicationContext start(String name, String... overrides) {
        List<String> properties = new ArrayList<>(List.of(
            "spring.application.name=divzero-api-" + name,
            "server.port=0",
            "spring.datasource.url=" + POSTGRES.getJdbcUrl(),
            "spring.datasource.username=" + POSTGRES.getUsername(),
            "spring.datasource.password=" + POSTGRES.getPassword(),
            "spring.kafka.bootstrap-servers=" + KAFKA.getBootstrapServers(),
            // Shared, as in a real deployment: a token issued by one instance is valid on all.
            "app.jwt.secret=multi-instance-test-secret-0123456789abcdef",
            // The API tier as compose runs it: no judge, nothing touches Docker.
            "app.judge.worker-enabled=false",
            "spring.cache.type=none"
        ));
        properties.addAll(List.of(overrides));
        // As command-line arguments: builder "properties" are defaults, which application.yml overrides.
        return new SpringApplicationBuilder(DivZeroApplication.class)
            .run(properties.stream().map(property -> "--" + property).toArray(String[]::new));
    }

    private static String groupOf(ConfigurableApplicationContext instance) {
        return instance.getEnvironment().getRequiredProperty(CompletionGroupIdEnvironmentPostProcessor.INSTANCE_GROUP_ID_PROPERTY);
    }

    private static String completionTopic() {
        return instanceA.getBean(AppProperties.class).getKafka().getTopics().getSubmissionCompleted();
    }

    private static int port(ConfigurableApplicationContext instance) {
        return ((ServletWebServerApplicationContext) instance).getWebServer().getPort();
    }

    /** Committed offset of {@code group} on one partition, or -1 if it has committed nothing there. */
    private static long committed(String group, TopicPartition partition) throws Exception {
        OffsetAndMetadata offset = kafkaAdmin.listConsumerGroupOffsets(group)
            .partitionsToOffsetAndMetadata().get(10, TimeUnit.SECONDS).get(partition);
        return offset == null ? -1 : offset.offset();
    }

    /**
     * The completion consumers start at the end of the topic (auto.offset.reset=latest), so a test
     * event sent before they have a position could be skipped. A no-op completion (for an already
     * terminal submission) on every partition, consumed by both A and B, proves they are live.
     */
    private static void awaitCompletionConsumersReady() throws Exception {
        String warmUp = terminalSubmission(user());
        int partitions = instanceA.getBean(AppProperties.class).getKafka().getTopicPartitions();
        await().atMost(Duration.ofSeconds(60)).pollInterval(Duration.ofSeconds(1)).untilAsserted(() -> {
            for (int partition = 0; partition < partitions; partition++) {
                kafka().send(completionTopic(), partition, warmUp, accepted(warmUp)).get(10, TimeUnit.SECONDS);
            }
            for (int partition = 0; partition < partitions; partition++) {
                TopicPartition topicPartition = new TopicPartition(completionTopic(), partition);
                assertThat(committed(groupOf(instanceA), topicPartition)).isPositive();
                assertThat(committed(groupOf(instanceB), topicPartition)).isPositive();
            }
        });
    }

    @SuppressWarnings("unchecked")
    private static KafkaTemplate<String, Object> kafka() {
        return instanceA.getBean(KafkaTemplate.class);
    }

    private static UserEntity user() {
        return instanceA.getBean(UserRepository.class).save(UserEntity.builder()
            .name("Ada").username("ada-" + System.nanoTime()).password("hashed").role(Role.USER).build());
    }

    private static String submission(UserEntity owner, SubmissionStatus status) {
        String problemId = instanceA.getBean(ProblemRepository.class)
            .save(ProblemEntity.builder().title("Sum").description("a+b").build()).getId();
        return instanceA.getBean(SubmissionRepository.class).save(SubmissionEntity.builder()
            .userId(owner.getId()).problemId(problemId).status(status).verdict(status.displayVerdict())
            .language("cpp").compileTimeMs(0L).executionTimeMs(0L).judgeLogs("")
            .build()).getId();
    }

    private static String terminalSubmission(UserEntity owner) {
        return submission(owner, SubmissionStatus.ACCEPTED);
    }

    private static SubmissionCompletedEvent accepted(String submissionId) {
        return new SubmissionCompletedEvent(submissionId, SubmissionStatus.ACCEPTED, "Accepted",
            Map.of("message", "Accepted", "status", "All tests passed!"), 11L, 22L, 33L, "cpp",
            "[judge logs: hidden-input-42]", Instant.now());
    }

    private static String token(UserEntity owner) {
        return "Bearer " + instanceA.getBean(JwtService.class).generateToken(owner);
    }

    /** A client's SSE connection: every {@code data:} payload, parsed, in arrival order. */
    private record SseClient(BlockingQueue<JsonNode> events, CompletableFuture<?> connection) {

        static SseClient connect(ConfigurableApplicationContext instance, String token, String submissionId) {
            HttpRequest request = HttpRequest.newBuilder(URI.create(
                    "http://localhost:" + port(instance) + "/api/submission-events?submissionId=" + submissionId))
                .header("Authorization", token)
                .header("Accept", "text/event-stream, application/json")
                .GET()
                .build();
            BlockingQueue<JsonNode> events = new LinkedBlockingQueue<>();
            CompletableFuture<?> connection = HTTP.sendAsync(request, HttpResponse.BodyHandlers.ofLines())
                .thenAccept(response -> {
                    assertThat(response.statusCode()).isEqualTo(200);
                    assertThat(response.headers().firstValue("Content-Type")).get().asString().startsWith("text/event-stream");
                    response.body()
                        .filter(line -> line.startsWith("data:"))
                        .forEach(line -> {
                            try {
                                events.add(JSON.readTree(line.substring("data:".length())));
                            } catch (Exception malformed) {
                                throw new IllegalStateException(malformed);
                            }
                        });
                });
            return new SseClient(events, connection);
        }

        JsonNode next() throws InterruptedException {
            JsonNode event = events.poll(TIMEOUT.toSeconds(), TimeUnit.SECONDS);
            assertThat(event).as("an SSE event within %s", TIMEOUT).isNotNull();
            return event;
        }
    }

    @Test
    @DisplayName("A holds the stream, the judge persists and announces: A pushes the verdict, B consumes the same event")
    void verdictReachesTheInstanceHoldingTheStream() throws Exception {
        UserEntity owner = user();
        String submissionId = submission(owner, SubmissionStatus.RUNNING);
        SseClient client = SseClient.connect(instanceA, token(owner), submissionId);
        assertThat(client.next().get("status").asText()).isEqualTo("RUNNING");

        // What the judge (a separate process) does: persist, then announce.
        SubmissionCompletedEvent verdict = accepted(submissionId);
        instanceB.getBean(SubmissionService.class).handleSubmissionCompleted(verdict);
        SendResult<String, Object> sent = kafka().send(completionTopic(), submissionId, verdict).get(10, TimeUnit.SECONDS);

        long started = System.nanoTime();
        JsonNode pushed = client.next();
        assertThat(pushed.get("status").asText()).isEqualTo("ACCEPTED");
        assertThat(pushed.get("terminal").asBoolean()).isTrue();
        assertThat(pushed.get("result").get("status").asText()).isEqualTo("All tests passed!");
        assertThat(pushed.has("judgeLogs")).isFalse();
        assertThat(pushed.toString()).doesNotContain("hidden-input-42");
        // A's heartbeat is ten minutes away, so this can only have come from A's Kafka consumer.
        assertThat(Duration.ofNanos(System.nanoTime() - started)).isLessThan(TIMEOUT);
        // The server ends the stream after the verdict.
        client.connection().get(TIMEOUT.toSeconds(), TimeUnit.SECONDS);

        // Both instances consumed the event, each in its own group.
        TopicPartition partition = new TopicPartition(completionTopic(), sent.getRecordMetadata().partition());
        long next = sent.getRecordMetadata().offset() + 1;
        await().atMost(TIMEOUT).untilAsserted(() -> {
            assertThat(committed(groupOf(instanceA), partition)).isGreaterThanOrEqualTo(next);
            assertThat(committed(groupOf(instanceB), partition)).isGreaterThanOrEqualTo(next);
        });
        assertThat(groupOf(instanceA)).isNotEqualTo(groupOf(instanceB));
    }

    @Test
    @DisplayName("an event that nobody persisted first is applied once, by whichever instance is first; the other is a no-op")
    void duplicateApplicationAcrossInstancesIsIdempotent() throws Exception {
        UserEntity owner = user();
        String submissionId = submission(owner, SubmissionStatus.RUNNING);
        SseClient client = SseClient.connect(instanceA, token(owner), submissionId);
        assertThat(client.next().get("status").asText()).isEqualTo("RUNNING");

        // A producer that only announces (an older judge during a rolling upgrade): A and B both
        // apply it, racing on the row lock.
        kafka().send(completionTopic(), submissionId, accepted(submissionId)).get(10, TimeUnit.SECONDS);
        assertThat(client.next().get("status").asText()).isEqualTo("ACCEPTED");

        // A later, contradictory event changes nothing on either instance.
        SubmissionCompletedEvent contradiction = new SubmissionCompletedEvent(submissionId,
            SubmissionStatus.WRONG_ANSWER, "Wrong Answer", Map.of("message", "late"), 1L, 1L, 1L, "cpp", "", Instant.now());
        SendResult<String, Object> sent = kafka().send(completionTopic(), submissionId, contradiction).get(10, TimeUnit.SECONDS);
        TopicPartition partition = new TopicPartition(completionTopic(), sent.getRecordMetadata().partition());
        await().atMost(TIMEOUT).untilAsserted(() -> {
            assertThat(committed(groupOf(instanceA), partition)).isGreaterThan(sent.getRecordMetadata().offset());
            assertThat(committed(groupOf(instanceB), partition)).isGreaterThan(sent.getRecordMetadata().offset());
        });

        SubmissionEntity stored = instanceA.getBean(SubmissionRepository.class).findById(submissionId).orElseThrow();
        assertThat(stored.getStatus()).isEqualTo(SubmissionStatus.ACCEPTED);
        assertThat(stored.getExecutionTimeMs()).isEqualTo(22L);
        assertThat(stored.getResultDetails()).containsEntry("message", "Accepted");
    }

    @Test
    @DisplayName("an instance that never hears the event still delivers the verdict from the database")
    void instanceThatMissedTheEventReconciles() throws Exception {
        UserEntity owner = user();
        String submissionId = submission(owner, SubmissionStatus.QUEUED);
        SseClient client = SseClient.connect(instanceC, token(owner), submissionId);
        assertThat(client.next().get("status").asText()).isEqualTo("QUEUED");

        SubmissionCompletedEvent verdict = accepted(submissionId);
        instanceB.getBean(SubmissionService.class).handleSubmissionCompleted(verdict);
        kafka().send(completionTopic(), submissionId, verdict).get(10, TimeUnit.SECONDS);

        assertThat(client.next().get("status").asText()).isEqualTo("ACCEPTED");
        client.connection().get(TIMEOUT.toSeconds(), TimeUnit.SECONDS);
    }

    @Test
    @DisplayName("a client that reconnects after the verdict, to any instance, gets it at once")
    void reconnectAfterVerdictToAnotherInstance() throws Exception {
        UserEntity owner = user();
        String submissionId = submission(owner, SubmissionStatus.RUNNING);
        instanceA.getBean(SubmissionService.class).handleSubmissionCompleted(accepted(submissionId));

        SseClient client = SseClient.connect(instanceB, token(owner), submissionId);

        JsonNode snapshot = client.next();
        assertThat(snapshot.get("status").asText()).isEqualTo("ACCEPTED");
        assertThat(snapshot.get("result").get("message").asText()).isEqualTo("Accepted");
        client.connection().get(TIMEOUT.toSeconds(), TimeUnit.SECONDS);
    }
}
