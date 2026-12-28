package com.divzero.dto;

import static org.assertj.core.api.Assertions.assertThat;

import com.divzero.entity.Language;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.validation.Validation;
import jakarta.validation.Validator;
import java.util.stream.Stream;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class SubmitCodeRequestTest {

    private final Validator validator = Validation.buildDefaultValidatorFactory().getValidator();

    private long violations(String languageJson) throws Exception {
        SubmitCodeRequest request = new ObjectMapper().readValue(
            "{\"code\":\"x\",\"problemId\":\"p\"" + languageJson + "}", SubmitCodeRequest.class
        );
        return validator.validate(request).size();
    }

    @Test
    @DisplayName("every language the judge knows can be submitted, and nothing else")
    void languages() throws Exception {
        for (String id : Stream.of(Language.values()).map(Language::id).toList()) {
            assertThat(violations(",\"language\":\"" + id + "\"")).as(id).isZero();
        }
        for (String bad : new String[] {"\"ruby\"", "\"JAVA\"", "\"cpp; rm -rf /\"", "\"\"", "null"}) {
            assertThat(violations(",\"language\":" + bad)).as(bad).isPositive();
        }
    }

    @Test
    @DisplayName("an invisible byte-order mark at the start of the code is dropped")
    void byteOrderMark() throws Exception {
        SubmitCodeRequest request = new ObjectMapper().readValue(
            "{\"code\":\"\\ufeffclass Main {}\"}", SubmitCodeRequest.class
        );
        assertThat(request.getCode()).isEqualTo("class Main {}");
    }

    @Test
    @DisplayName("a client that sends no language means C++")
    void defaultLanguage() throws Exception {
        assertThat(violations("")).isZero();
        assertThat(new ObjectMapper().readValue("{}", SubmitCodeRequest.class).getLanguage()).isEqualTo("cpp");
    }
}
