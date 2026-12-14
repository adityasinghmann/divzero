package com.divzero.config;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.boot.SpringApplication;
import org.springframework.mock.env.MockEnvironment;

/**
 * SSE fan-out across API instances depends on every instance consuming every completion event,
 * which in Kafka means every instance must be in its own consumer group.
 */
class CompletionGroupIdEnvironmentPostProcessorTest {

    private final CompletionGroupIdEnvironmentPostProcessor processor = new CompletionGroupIdEnvironmentPostProcessor();

    private String groupIdFor(MockEnvironment environment) {
        processor.postProcessEnvironment(environment, new SpringApplication());
        return environment.getProperty(CompletionGroupIdEnvironmentPostProcessor.INSTANCE_GROUP_ID_PROPERTY);
    }

    @Test
    @DisplayName("two instances with the same configuration get distinct completion consumer groups")
    void eachInstanceGetsItsOwnGroup() {
        MockEnvironment first = new MockEnvironment().withProperty("app.kafka.completion-group-id", "divzero-c");
        MockEnvironment second = new MockEnvironment().withProperty("app.kafka.completion-group-id", "divzero-c");

        String a = groupIdFor(first);
        String b = groupIdFor(second);

        assertThat(a).startsWith("divzero-c-");
        assertThat(b).startsWith("divzero-c-");
        assertThat(a).isNotEqualTo(b);
    }

    @Test
    @DisplayName("the group id is stable for the life of one environment")
    void stableWithinAnInstance() {
        MockEnvironment environment = new MockEnvironment();

        String first = groupIdFor(environment);
        String again = groupIdFor(environment);

        assertThat(again).isEqualTo(first);
    }
}
