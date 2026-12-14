package com.divzero.entity;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;

class SubmissionStatusTest {

    private static final List<SubmissionStatus> TERMINAL = Arrays.stream(SubmissionStatus.values())
        .filter(SubmissionStatus::terminal)
        .toList();

    @Test
    @DisplayName("QUEUED may start running or end with any verdict, but never stays or returns to QUEUED")
    void fromQueued() {
        assertThat(SubmissionStatus.QUEUED.canTransitionTo(SubmissionStatus.RUNNING)).isTrue();
        assertThat(SubmissionStatus.QUEUED.canTransitionTo(SubmissionStatus.QUEUED)).isFalse();
        TERMINAL.forEach(verdict -> assertThat(SubmissionStatus.QUEUED.canTransitionTo(verdict)).isTrue());
    }

    @Test
    @DisplayName("RUNNING may re-run (redelivery) or end with any verdict, but never goes back to QUEUED")
    void fromRunning() {
        assertThat(SubmissionStatus.RUNNING.canTransitionTo(SubmissionStatus.RUNNING)).isTrue();
        assertThat(SubmissionStatus.RUNNING.canTransitionTo(SubmissionStatus.QUEUED)).isFalse();
        TERMINAL.forEach(verdict -> assertThat(SubmissionStatus.RUNNING.canTransitionTo(verdict)).isTrue());
    }

    @ParameterizedTest
    @EnumSource(value = SubmissionStatus.class, names = {"QUEUED", "RUNNING"}, mode = EnumSource.Mode.EXCLUDE)
    @DisplayName("a terminal status is final: nothing, not even the same verdict again, replaces it")
    void terminalIsFinal(SubmissionStatus verdict) {
        for (SubmissionStatus next : SubmissionStatus.values()) {
            assertThat(verdict.canTransitionTo(next)).as("%s -> %s", verdict, next).isFalse();
        }
    }

    @Test
    @DisplayName("a missing target status is never a legal transition")
    void nullTarget() {
        for (SubmissionStatus from : SubmissionStatus.values()) {
            assertThat(from.canTransitionTo(null)).isFalse();
        }
    }
}
