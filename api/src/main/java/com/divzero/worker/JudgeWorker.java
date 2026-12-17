package com.divzero.worker;

import com.divzero.dto.JudgeResult;
import com.divzero.event.SubmissionCompletedEvent;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.event.SubmissionEventPublisher;
import com.divzero.service.JudgeService;
import com.divzero.service.SubmissionService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.messaging.handler.annotation.Payload;
import org.springframework.stereotype.Component;

@Slf4j
@Component
// Absent on API instances started with JUDGE_WORKER_ENABLED=false: those never touch Docker.
@ConditionalOnProperty(prefix = "app.judge", name = "worker-enabled", havingValue = "true", matchIfMissing = true)
@RequiredArgsConstructor
public class JudgeWorker {

    private final SubmissionService submissionService;
    private final JudgeService judgeService;
    private final SubmissionEventPublisher eventPublisher;

    /**
     * Delivery is at least once (the outbox may re-send, Kafka may redeliver after a crash or
     * rebalance), so this must tolerate duplicates: markRunning refuses a terminal submission,
     * so a duplicate of a judged submission never runs the code again.
     *
     * <p>One record per poll. A judgement takes seconds, and with Kafka's default of 500 a backlog
     * ran past max.poll.interval.ms: the consumer was evicted from its group while still judging,
     * and the thread that took over its partitions judged the same submissions a second time.
     * With one record the interval only has to cover a single judgement.
     */
    @KafkaListener(
        topics = "${app.kafka.topics.submission-created}",
        groupId = "${app.kafka.judge-group-id}",
        concurrency = "${app.judge.concurrency}",
        properties = {
            "max.poll.records=1",
            "max.poll.interval.ms=${app.judge.max-poll-interval-ms}"
        }
    )
    public void handleSubmissionCreated(@Payload SubmissionCreatedEvent event) {
        log.info(
            "Consumed SubmissionCreated event submissionId={} problemId={}",
            event.submissionId(),
            event.problemId()
        );
        if (!submissionService.markRunning(event.submissionId())) {
            return;
        }
        JudgeResult result = judgeService.judge(event);
        SubmissionCompletedEvent completed = SubmissionCompletedEvent.fromJudgeResult(event.submissionId(), result);

        // The verdict is persisted here, by the process that produced it, before anything is
        // announced. Persistence therefore never depends on some API instance consuming the
        // completion event, and the offset of this record is committed only after it (a crash
        // before this line redelivers the record and the submission is judged again).
        submissionService.handleSubmissionCompleted(completed);

        // A notification only: every API instance re-reads the committed row and pushes it to the
        // SSE streams it holds. If it cannot be sent, nothing is lost; open streams pick the
        // verdict up from the database on their next heartbeat, and retrying here would only
        // re-run the listener for a submission that is already terminal.
        try {
            eventPublisher.publishSubmissionCompleted(completed);
        } catch (RuntimeException error) {
            log.warn(
                "Verdict persisted but its completion notification was not published submissionId={}",
                event.submissionId(),
                error
            );
        }
    }
}
