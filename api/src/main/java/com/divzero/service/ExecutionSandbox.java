package com.divzero.service;

import com.divzero.dto.ExecutionResult;
import com.divzero.entity.TestCaseEntity;
import java.io.IOException;

/** One submission's running sandbox. Tests run in it one at a time; not thread-safe. */
public interface ExecutionSandbox extends AutoCloseable {

    /**
     * Runs the compiled program once, on one test. After a result that is not successful the
     * sandbox may be gone, so no further test may be run.
     *
     * @param timeLimitMs wall-clock budget of this test, resolved per problem by the caller
     */
    ExecutionResult execute(TestCaseEntity testCase, int testIndex, long timeLimitMs)
        throws IOException, InterruptedException;

    /** @throws com.divzero.exception.JudgeInfrastructureException unless the container came up and is still there */
    void confirmAlive() throws InterruptedException;

    /** Stops the container and waits until it is gone. Never throws. */
    @Override
    void close();
}
