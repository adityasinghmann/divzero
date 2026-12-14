package com.divzero.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.lenient;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.divzero.config.AppProperties;
import com.divzero.dto.SubmissionStatusResponse;
import com.divzero.entity.Role;
import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.event.SubmissionStatusChangedEvent;
import com.divzero.exception.ApiException;
import com.divzero.repository.SubmissionRepository;
import com.divzero.security.AuthenticatedUser;
import com.divzero.service.impl.SubmissionStatusStreamServiceImpl;
import com.divzero.sse.RecordingSseEmitter;
import com.divzero.sse.SseEmitterFactory;
import com.divzero.sse.SubmissionStream;
import com.divzero.sse.SubmissionStreamRegistry;
import java.io.IOException;
import java.time.LocalDateTime;
import java.util.ArrayDeque;
import java.util.Collection;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;

/** Plain JUnit with Mockito collaborators and a recording emitter; no servlet container. */
class SubmissionStatusStreamServiceTest {

    private static final String TOKEN = "Bearer token";
    private static final AuthenticatedUser OWNER = new AuthenticatedUser("user-1", "Ada", "ada", Role.USER);
    private static final AuthenticatedUser OTHER = new AuthenticatedUser("user-2", "Eve", "eve", Role.USER);

    private final AppProperties appProperties = new AppProperties();
    private final AuthService authService = mock(AuthService.class);
    private final SubmissionService submissionService = mock(SubmissionService.class);
    private final SubmissionRepository submissionRepository = mock(SubmissionRepository.class);
    private final SseEmitterFactory emitterFactory = mock(SseEmitterFactory.class);
    private final SubmissionStreamRegistry registry = new SubmissionStreamRegistry();

    /** The Submission table, as the stream service's own reads see it. */
    private final Map<String, SubmissionEntity> rows = new HashMap<>();
    private final Deque<RecordingSseEmitter> emitters = new ArrayDeque<>();

    private SubmissionStatusStreamServiceImpl service;

    @BeforeEach
    void setUp() {
        service = new SubmissionStatusStreamServiceImpl(
            appProperties, authService, submissionService, submissionRepository, registry, emitterFactory
        );
        when(authService.authenticate(anyString())).thenReturn(Optional.of(OWNER));
        when(emitterFactory.create(anyLong())).thenAnswer(invocation -> {
            RecordingSseEmitter emitter = new RecordingSseEmitter();
            emitters.add(emitter);
            return emitter;
        });
        lenient().when(submissionRepository.findById(anyString()))
            .thenAnswer(invocation -> Optional.ofNullable(rows.get(invocation.<String>getArgument(0))));
        lenient().when(submissionRepository.findAllById(any())).thenAnswer(invocation -> {
            Collection<String> ids = invocation.getArgument(0);
            return ids.stream().map(rows::get).filter(java.util.Objects::nonNull).toList();
        });
        lenient().when(submissionService.findOwnedSubmission(anyString(), anyString())).thenAnswer(invocation ->
            Optional.ofNullable(rows.get(invocation.<String>getArgument(0)))
                .filter(row -> row.getUserId().equals(invocation.getArgument(1)))
        );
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
            .judgeLogs("hidden-test-input-xyz")
            .build();
        if (status.terminal()) {
            entity.setResultDetails(Map.of("message", status.displayVerdict()));
        }
        rows.put(id, entity);
        return entity;
    }

    private RecordingSseEmitter subscribe(String submissionId) {
        service.subscribe(TOKEN, submissionId);
        return emitters.peekLast();
    }

    private List<SubmissionStatus> sent(RecordingSseEmitter emitter) {
        return emitter.statuses().stream().map(SubmissionStatusResponse::status).toList();
    }

    // ── authorization ────────────────────────────────────────────────────────

    @Test
    @DisplayName("the owner gets the persisted status as the first event, and the stream stays open")
    void ownerReceivesSnapshot() {
        row("s1", SubmissionStatus.QUEUED);

        RecordingSseEmitter emitter = subscribe("s1");

        assertThat(sent(emitter)).containsExactly(SubmissionStatus.QUEUED);
        assertThat(emitter.eventNames()).containsExactly(SubmissionStream.STATUS_EVENT);
        assertThat(emitter.isCompleted()).isFalse();
        assertThat(registry.streamsFor("s1")).hasSize(1);
    }

    @Test
    @DisplayName("another user's submission is a 404 and no stream is created")
    void otherUserCannotSubscribe() {
        row("s1", SubmissionStatus.QUEUED);
        when(authService.authenticate(TOKEN)).thenReturn(Optional.of(OTHER));

        assertThatThrownBy(() -> service.subscribe(TOKEN, "s1"))
            .isInstanceOfSatisfying(ApiException.class, error ->
                assertThat(error.getStatus()).isEqualTo(HttpStatus.NOT_FOUND));
        assertThat(registry.size()).isZero();
        verify(emitterFactory, never()).create(anyLong());
    }

    @Test
    @DisplayName("an unauthenticated subscribe is a 401")
    void unauthenticatedSubscribe() {
        when(authService.authenticate(TOKEN)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> service.subscribe(TOKEN, "s1"))
            .isInstanceOfSatisfying(ApiException.class, error ->
                assertThat(error.getStatus()).isEqualTo(HttpStatus.UNAUTHORIZED));
    }

    @Test
    @DisplayName("past the per-user stream cap a subscribe is a 429")
    void perUserCap() {
        appProperties.getSse().setMaxStreamsPerUser(2);
        row("s1", SubmissionStatus.QUEUED);
        subscribe("s1");
        subscribe("s1");

        assertThatThrownBy(() -> service.subscribe(TOKEN, "s1"))
            .isInstanceOfSatisfying(ApiException.class, error ->
                assertThat(error.getStatus()).isEqualTo(HttpStatus.TOO_MANY_REQUESTS));
        assertThat(registry.openStreams(OWNER.id())).isEqualTo(2);
    }

    // ── snapshot race ────────────────────────────────────────────────────────

    @Test
    @DisplayName("connecting after the verdict yields the terminal snapshot and a completed stream")
    void connectAfterCompletion() {
        row("s1", SubmissionStatus.WRONG_ANSWER);

        RecordingSseEmitter emitter = subscribe("s1");

        assertThat(sent(emitter)).containsExactly(SubmissionStatus.WRONG_ANSWER);
        assertThat(emitter.statuses().get(0).result()).containsEntry("message", "Wrong Answer");
        assertThat(emitter.isCompleted()).isTrue();
        assertThat(registry.size()).isZero();
    }

    @Test
    @DisplayName("a verdict committed between the ownership check and registration is still delivered")
    void completionBeforeRegistrationIsSeenBySnapshot() {
        row("s1", SubmissionStatus.QUEUED);
        // Ownership check sees QUEUED; by the time the stream is registered the verdict has landed
        // and its notification found nobody to deliver to.
        when(submissionService.findOwnedSubmission("s1", OWNER.id())).thenAnswer(invocation -> {
            Optional<SubmissionEntity> owned = Optional.of(rows.get("s1"));
            SubmissionEntity done = row("s1", SubmissionStatus.ACCEPTED);
            service.onSubmissionStatusChanged(new SubmissionStatusChangedEvent(done.getId()));
            return owned;
        });

        RecordingSseEmitter emitter = subscribe("s1");

        assertThat(sent(emitter)).containsExactly(SubmissionStatus.ACCEPTED);
        assertThat(emitter.isCompleted()).isTrue();
        assertThat(registry.size()).isZero();
    }

    @Test
    @DisplayName("a verdict committed after the snapshot is pushed, then the stream completes and is removed")
    void completionAfterSnapshotIsPushed() {
        row("s1", SubmissionStatus.RUNNING);
        RecordingSseEmitter emitter = subscribe("s1");

        row("s1", SubmissionStatus.TIME_LIMIT_EXCEEDED);
        service.onSubmissionStatusChanged(new SubmissionStatusChangedEvent("s1"));

        assertThat(sent(emitter)).containsExactly(SubmissionStatus.RUNNING, SubmissionStatus.TIME_LIMIT_EXCEEDED);
        assertThat(emitter.isCompleted()).isTrue();
        assertThat(registry.size()).isZero();
    }

    @Test
    @DisplayName("a status older than one already sent is dropped, so a late snapshot cannot undo a verdict")
    void statusNeverMovesBackwards() {
        row("s1", SubmissionStatus.QUEUED);
        RecordingSseEmitter emitter = new RecordingSseEmitter();
        SubmissionStream stream = registry.register("s1", OWNER.id(), emitter, 10).orElseThrow();

        stream.deliver(SubmissionStatusResponse.fromEntity(row("s1", SubmissionStatus.RUNNING)));
        stream.deliver(SubmissionStatusResponse.fromEntity(row("s1", SubmissionStatus.QUEUED)));
        stream.deliver(SubmissionStatusResponse.fromEntity(row("s1", SubmissionStatus.RUNNING)));
        stream.deliver(SubmissionStatusResponse.fromEntity(row("s1", SubmissionStatus.ACCEPTED)));
        stream.deliver(SubmissionStatusResponse.fromEntity(row("s1", SubmissionStatus.WRONG_ANSWER)));

        assertThat(sent(emitter)).containsExactly(SubmissionStatus.RUNNING, SubmissionStatus.ACCEPTED);
    }

    @Test
    @DisplayName("concurrent snapshot and notification deliver the verdict exactly once")
    void concurrentDeliveryIsSerialized() throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(8);
        try {
            for (int round = 0; round < 200; round++) {
                String id = "c" + round;
                row(id, SubmissionStatus.QUEUED);
                RecordingSseEmitter emitter = new RecordingSseEmitter();
                SubmissionStream stream = registry.register(id, "user-" + round, emitter, 10).orElseThrow();
                SubmissionStatusResponse queued = SubmissionStatusResponse.fromEntity(rows.get(id));
                SubmissionStatusResponse done = SubmissionStatusResponse.fromEntity(row(id, SubmissionStatus.ACCEPTED));

                CountDownLatch start = new CountDownLatch(1);
                for (int i = 0; i < 4; i++) {
                    pool.submit(() -> { start.await(); return stream.deliver(queued); });
                    pool.submit(() -> { start.await(); return stream.deliver(done); });
                }
                start.countDown();
                pool.submit(() -> null).get(5, TimeUnit.SECONDS);
                awaitCompleted(emitter);

                List<SubmissionStatus> statuses = sent(emitter);
                assertThat(statuses).endsWith(SubmissionStatus.ACCEPTED);
                assertThat(statuses).containsOnlyOnce(SubmissionStatus.ACCEPTED);
            }
        } finally {
            pool.shutdownNow();
        }
    }

    private static void awaitCompleted(RecordingSseEmitter emitter) throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
        while (!emitter.isCompleted() && System.nanoTime() < deadline) {
            Thread.sleep(1);
        }
        assertThat(emitter.isCompleted()).isTrue();
    }

    // ── fan-out ──────────────────────────────────────────────────────────────

    @Test
    @DisplayName("every tab watching a submission gets the verdict; other submissions are untouched")
    void multipleTabsAndSubmissions() {
        row("a", SubmissionStatus.QUEUED);
        row("b", SubmissionStatus.QUEUED);
        RecordingSseEmitter tab1 = subscribe("a");
        RecordingSseEmitter tab2 = subscribe("a");
        RecordingSseEmitter other = subscribe("b");

        row("a", SubmissionStatus.ACCEPTED);
        service.onSubmissionStatusChanged(new SubmissionStatusChangedEvent("a"));

        assertThat(sent(tab1)).containsExactly(SubmissionStatus.QUEUED, SubmissionStatus.ACCEPTED);
        assertThat(sent(tab2)).containsExactly(SubmissionStatus.QUEUED, SubmissionStatus.ACCEPTED);
        assertThat(sent(other)).containsExactly(SubmissionStatus.QUEUED);
        assertThat(other.isCompleted()).isFalse();
        assertThat(registry.streamsFor("a")).isEmpty();
        assertThat(registry.streamsFor("b")).hasSize(1);
    }

    @Test
    @DisplayName("a notification with no local subscriber does not touch the database")
    void notificationWithoutSubscribersIsFree() {
        service.onSubmissionStatusChanged(new SubmissionStatusChangedEvent("nobody-watching"));

        verify(submissionRepository, never()).findById(anyString());
    }

    @Test
    @DisplayName("payloads never carry judge logs")
    void payloadOmitsJudgeLogs() {
        row("s1", SubmissionStatus.RUNTIME_ERROR);

        RecordingSseEmitter emitter = subscribe("s1");

        assertThat(emitter.statuses().get(0).toString()).doesNotContain("hidden-test-input-xyz");
    }

    // ── cleanup ──────────────────────────────────────────────────────────────

    @Test
    @DisplayName("completion, timeout and error callbacks each remove the stream")
    void lifecycleCallbacksCleanUp() {
        row("s1", SubmissionStatus.QUEUED);

        RecordingSseEmitter completed = subscribe("s1");
        completed.fireCompletion();
        assertThat(registry.size()).isZero();

        RecordingSseEmitter timedOut = subscribe("s1");
        timedOut.fireTimeout();
        assertThat(timedOut.isCompleted()).isTrue();
        assertThat(registry.size()).isZero();

        RecordingSseEmitter failed = subscribe("s1");
        failed.fireError(new IOException("reset"));
        assertThat(registry.size()).isZero();
        assertThat(registry.openStreams(OWNER.id())).isZero();
    }

    @Test
    @DisplayName("a client that disconnected is dropped on the next write")
    void disconnectIsDetectedOnWrite() {
        row("s1", SubmissionStatus.QUEUED);
        RecordingSseEmitter emitter = subscribe("s1");
        emitter.failOnSend();

        row("s1", SubmissionStatus.RUNNING);
        service.onSubmissionStatusChanged(new SubmissionStatusChangedEvent("s1"));

        assertThat(registry.size()).isZero();
    }

    @Test
    @DisplayName("the heartbeat closes a stream that outlived its timeout even if no callback fired")
    void heartbeatEnforcesMaximumAge() throws InterruptedException {
        appProperties.getSse().setEmitterTimeoutMs(0);
        appProperties.getSse().setHeartbeatIntervalMs(0);
        row("s1", SubmissionStatus.QUEUED);
        RecordingSseEmitter emitter = subscribe("s1");
        Thread.sleep(2);

        service.heartbeat();

        assertThat(emitter.isCompleted()).isTrue();
        assertThat(registry.size()).isZero();
    }

    @Test
    @DisplayName("concurrent subscribes cannot exceed the per-user cap, and every rejected one leaves nothing behind")
    void perUserCapHoldsUnderConcurrency() throws Exception {
        appProperties.getSse().setMaxStreamsPerUser(10);
        row("s1", SubmissionStatus.QUEUED);
        ExecutorService pool = Executors.newFixedThreadPool(16);
        try {
            CountDownLatch start = new CountDownLatch(1);
            List<java.util.concurrent.Future<Boolean>> attempts = new java.util.ArrayList<>();
            for (int i = 0; i < 64; i++) {
                attempts.add(pool.submit(() -> {
                    start.await();
                    try {
                        service.subscribe(TOKEN, "s1");
                        return true;
                    } catch (ApiException rejected) {
                        assertThat(rejected.getStatus()).isEqualTo(HttpStatus.TOO_MANY_REQUESTS);
                        return false;
                    }
                }));
            }
            start.countDown();
            int accepted = 0;
            for (var attempt : attempts) {
                accepted += attempt.get(10, TimeUnit.SECONDS) ? 1 : 0;
            }

            assertThat(accepted).isEqualTo(10);
            assertThat(registry.openStreams(OWNER.id())).isEqualTo(10);
            assertThat(registry.size()).isEqualTo(10);
        } finally {
            pool.shutdownNow();
        }
    }

    @Test
    @DisplayName("repeated connect/disconnect cycles leave no stream, counter or submission entry behind")
    void repeatedConnectionsDoNotLeak() {
        appProperties.getSse().setMaxStreamsPerUser(3);
        row("s1", SubmissionStatus.QUEUED);

        for (int i = 0; i < 1_000; i++) {
            RecordingSseEmitter emitter = subscribe("s1");
            switch (i % 3) {
                case 0 -> emitter.fireCompletion();
                case 1 -> emitter.fireTimeout();
                default -> emitter.fireError(new IOException("reset"));
            }
        }

        assertThat(registry.size()).isZero();
        assertThat(registry.openStreams(OWNER.id())).isZero();
        assertThat(registry.streamsFor("s1")).isEmpty();
    }

    @Test
    @DisplayName("the heartbeat reconciles all open streams with one query per 500 submissions, not one per stream")
    void heartbeatReadsInBatches() {
        appProperties.getSse().setMaxStreamsPerUser(2_000);
        for (int i = 0; i < 1_200; i++) {
            row("b" + i, SubmissionStatus.QUEUED);
            subscribe("b" + i);
        }
        // Two tabs on one submission must not duplicate it in the query.
        subscribe("b0");
        // Only the heartbeat's own reads are of interest, not each subscribe's snapshot.
        org.mockito.Mockito.clearInvocations(submissionRepository);

        service.heartbeat();

        org.mockito.ArgumentCaptor<Iterable<String>> chunks = org.mockito.ArgumentCaptor.forClass(Iterable.class);
        verify(submissionRepository, org.mockito.Mockito.times(3)).findAllById(chunks.capture());
        List<Integer> sizes = chunks.getAllValues().stream()
            .map(ids -> (int) java.util.stream.StreamSupport.stream(ids.spliterator(), false).count())
            .toList();
        assertThat(sizes).containsExactly(500, 500, 200);
        verify(submissionRepository, never()).findById(anyString());
    }

    @Test
    @DisplayName("the heartbeat writes a comment, reconciles status from the database and drops dead clients")
    void heartbeatReconcilesAndPrunes() {
        row("live", SubmissionStatus.QUEUED);
        row("dead", SubmissionStatus.QUEUED);
        RecordingSseEmitter live = subscribe("live");
        RecordingSseEmitter dead = subscribe("dead");
        dead.failOnSend();

        // RUNNING was written by a separate judge process, which notifies nobody here.
        row("live", SubmissionStatus.RUNNING);
        service.heartbeat();

        assertThat(sent(live)).containsExactly(SubmissionStatus.QUEUED, SubmissionStatus.RUNNING);
        assertThat(live.comments()).isEqualTo(1);
        assertThat(registry.streamsFor("live")).hasSize(1);
        assertThat(registry.streamsFor("dead")).isEmpty();

        // A verdict whose notification was lost is still delivered by the next heartbeat.
        row("live", SubmissionStatus.INTERNAL_ERROR);
        service.heartbeat();
        assertThat(sent(live)).endsWith(SubmissionStatus.INTERNAL_ERROR);
        assertThat(live.isCompleted()).isTrue();
        assertThat(registry.size()).isZero();
    }
}
