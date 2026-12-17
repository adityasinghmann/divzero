package com.divzero.event;

import com.divzero.config.AppProperties;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RequiredArgsConstructor
public class SubmissionEventPublisherImpl implements SubmissionEventPublisher {

    private final AppProperties appProperties;
    private final KafkaTemplate<String, Object> kafkaTemplate;

    @Override
    public CompletableFuture<Void> publishSubmissionCreated(SubmissionCreatedEvent event) {
        String topic = appProperties.getKafka().getTopics().getSubmissionCreated();
        String key = event.submissionId();
        CompletableFuture<Void> acknowledged = new CompletableFuture<>();
        try {
            kafkaTemplate.send(topic, key, event).whenComplete((sent, error) -> {
                if (error == null) {
                    log.info("Published Kafka event topic={} key={}", topic, key);
                    acknowledged.complete(null);
                } else {
                    acknowledged.completeExceptionally(failure(topic, error));
                }
            });
        } catch (RuntimeException error) {
            // Thrown before anything was sent, typically because no broker is known yet.
            acknowledged.completeExceptionally(failure(topic, error));
        }
        return acknowledged;
    }

    @Override
    public void publishSubmissionCompleted(SubmissionCompletedEvent event) {
        publish(appProperties.getKafka().getTopics().getSubmissionCompleted(), event.submissionId(), event);
    }

    private void publish(String topic, String key, Object event) {
        try {
            kafkaTemplate.send(topic, key, event)
                .get(appProperties.getKafka().getPublishTimeoutMs(), TimeUnit.MILLISECONDS);
            log.info("Published Kafka event topic={} key={}", topic, key);
        } catch (Exception error) {
            if (error instanceof InterruptedException) {
                Thread.currentThread().interrupt();
            }
            throw failure(topic, error);
        }
    }

    private static KafkaPublishException failure(String topic, Throwable cause) {
        return new KafkaPublishException("Failed to publish Kafka event to " + topic, cause);
    }
}
