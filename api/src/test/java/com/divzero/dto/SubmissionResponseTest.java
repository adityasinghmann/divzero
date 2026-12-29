package com.divzero.dto;

import static org.assertj.core.api.Assertions.assertThat;

import com.divzero.repository.SubmissionSummary;
import com.divzero.util.IdGenerator;
import tools.jackson.databind.ObjectMapper;
import tools.jackson.databind.json.JsonMapper;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class SubmissionResponseTest {

    // Configured like Spring Boot's auto-configured mapper: ISO strings, not epoch numbers.
    private final ObjectMapper objectMapper = JsonMapper.builder().build();

    @Test
    @DisplayName("submission time is serialized with an explicit UTC offset")
    void timeCarriesUtcOffset() throws Exception {
        LocalDateTime created = LocalDateTime.of(2026, 9, 28, 22, 47, 44);
        SubmissionSummary row = new SubmissionSummary("s1", "Accepted", "cpp", created);

        SubmissionResponse response = SubmissionResponse.from(row);
        String json = objectMapper.writeValueAsString(response);

        Instant expected = created.atZone(ZoneId.systemDefault()).toInstant();
        assertThat(response.time()).isEqualTo(expected);
        assertThat(json).contains("\"time\":\"" + expected + "\"");
        assertThat(expected.toString()).endsWith("Z");
    }

    @Test
    @DisplayName("generated CUIDs never contain a sign character")
    void cuidHasNoSign() {
        for (int i = 0; i < 10_000; i++) {
            assertThat(IdGenerator.cuid()).startsWith("c").doesNotContain("-");
        }
    }
}
