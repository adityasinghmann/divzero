package com.divzero.service;

import com.divzero.dto.JudgeWorkspace;
import java.io.IOException;

public interface ExecutionService {

    /**
     * Starts the sandbox that will run every test of one submission, without waiting for it to
     * come up. It may be opened before the program has been compiled: the program is only looked
     * up when the first test runs, so container start-up overlaps with compilation.
     *
     * @param memoryLimit Docker-format memory limit, resolved per problem by the caller
     */
    ExecutionSandbox open(JudgeWorkspace workspace, String memoryLimit) throws IOException;
}
