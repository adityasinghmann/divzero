package com.divzero.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class SignupRequest {

    /** Shown on the leaderboard and used to sign in, so it is kept to a plain, bounded charset. */
    @NotBlank
    @Size(min = 3, max = 32)
    @Pattern(regexp = "^[A-Za-z0-9_.-]+$", message = "may only contain letters, digits, '_', '.' and '-'")
    private String username;

    /**
     * Any script and any emoji, but something visible, and nothing that breaks the pages it is
     * shown on: no control characters, and none that turn the direction of the text around it.
     */
    @NotBlank
    @Size(max = 64)
    @Pattern(
        regexp = "(?=.*[\\p{L}\\p{N}\\p{P}\\p{S}])[^\\p{Cc}\\p{Cs}\\u202A-\\u202E\\u2066-\\u2069]*",
        message = "must contain visible characters and no control characters"
    )
    private String name;

    /**
     * BCrypt takes no more than 72 bytes. That is 72 English letters, but only 24 in Devanagari
     * and 18 emojis.
     */
    @NotBlank
    @Size(min = 8, message = "must have at least 8 characters")
    @Utf8Size(max = 72, message = "is too long: at most 72 characters, or 24 in scripts such as Hindi")
    private String password;
}
