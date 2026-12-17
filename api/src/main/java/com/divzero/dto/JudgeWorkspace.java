package com.divzero.dto;

import java.nio.file.Path;

/**
 * One judging attempt's private directory, mounted at /code.
 *
 * @param attemptId unique per attempt, not per submission. Delivery is at least once, so two
 *                  attempts at one submission can overlap; a container name derived from the
 *                  submission alone made Docker refuse the second one.
 */
public record JudgeWorkspace(String submissionId, String attemptId, Path directory) {

    public static final String SOURCE_FILE = "main.cpp";
    public static final String BINARY_FILE = "main";

    /** {@code divzero_<stage>_<submissionId>_<attemptId>}, restricted to what Docker allows in a name. */
    public String containerName(String stage) {
        return ("divzero_" + stage + "_" + submissionId + "_" + attemptId).replaceAll("[^A-Za-z0-9_.-]", "_");
    }

    public Path sourcePath() {
        return directory.resolve(SOURCE_FILE);
    }
}
