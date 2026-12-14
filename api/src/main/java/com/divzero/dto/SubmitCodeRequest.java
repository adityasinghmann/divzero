package com.divzero.dto;

import jakarta.validation.constraints.NotBlank;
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
     * it; it has no meaning in a C++ source file anyway.
     */
    @NotBlank
    @Size(max = 65536)
    @Pattern(regexp = "[^\\x00]*", message = "must not contain NUL characters")
    private String code;

    @NotBlank
    private String problemId;
}
