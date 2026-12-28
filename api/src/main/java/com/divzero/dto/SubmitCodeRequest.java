package com.divzero.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class SubmitCodeRequest {

    /**
     * 64 KB, the usual judge limit. The source travels inside a Kafka message, and anything near
     * the broker's 1 MB default message size could never be published.
     *
     * <p>NUL is rejected because the source is stored in the outbox (JSONB), which cannot hold
     * it; it has no meaning in source code anyway.
     */
    @NotBlank
    @Size(max = 65536)
    @Pattern(regexp = "[^\\x00]*", message = "must not contain NUL characters")
    private String code;

    @NotBlank
    private String problemId;

    /** One of the ids in {@link com.divzero.entity.Language}; clients that do not send it mean C++. */
    @NotNull
    @Pattern(regexp = "cpp|java|python", message = "must be cpp, java or python")
    private String language = "cpp";

    /**
     * Files saved by some Windows editors start with an invisible byte-order mark. g++ and Python
     * skip it, javac rejects it, and nobody can see why, so it is dropped for all of them.
     */
    public void setCode(String code) {
        this.code = code != null && code.startsWith("\uFEFF") ? code.substring(1) : code;
    }
}
