package com.divzero.service.impl;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.divzero.config.AppProperties;
import com.divzero.entity.Language;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class ToolchainTest {

    private final AppProperties.Judge judge = new AppProperties().getJudge();

    @Test
    @DisplayName("a Java heap is the problem's limit, in a sandbox with room for the JVM besides it")
    void javaMemory() {
        assertThat(Toolchain.runCommand(Language.JAVA, "256m")).contains("-Xmx256m");
        assertThat(Toolchain.sandboxMemory(Language.JAVA, judge, "256m")).isEqualTo("384m");
        assertThat(Toolchain.runCommand(Language.JAVA, "1g")).contains("-Xmx1024m");
        assertThat(Toolchain.runCommand(Language.JAVA, "67108864")).contains("-Xmx64m");
        assertThatThrownBy(() -> Toolchain.runCommand(Language.JAVA, "lots")).isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    @DisplayName("C++ and Python keep the problem's memory limit as it is")
    void otherMemory() {
        assertThat(Toolchain.sandboxMemory(Language.CPP, judge, "256m")).isEqualTo("256m");
        assertThat(Toolchain.sandboxMemory(Language.PYTHON, judge, "256m")).isEqualTo("256m");
    }

    @Test
    @DisplayName("time limits are scaled by language")
    void timeLimits() {
        assertThat(Toolchain.timeLimitMs(Language.CPP, judge, 2000)).isEqualTo(2000);
        assertThat(Toolchain.timeLimitMs(Language.JAVA, judge, 2000)).isEqualTo(4000);
        assertThat(Toolchain.timeLimitMs(Language.PYTHON, judge, 2000)).isEqualTo(6000);
    }
}
