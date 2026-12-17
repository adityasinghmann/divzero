package com.divzero.service;

import com.divzero.dto.JudgeProcessResult;
import com.divzero.dto.SandboxSpec;
import java.time.Duration;
import java.util.List;

public interface DockerProcessService {

    /** Runs a container to completion and captures its (bounded) output. */
    JudgeProcessResult run(List<String> command, Duration timeout, String containerName)
        throws InterruptedException;

    /** Starts a docker CLI process and returns immediately; the caller owns its streams. */
    Process start(List<String> command);

    /** {@code docker run} with every sandbox restriction applied; the caller appends image and command. */
    List<String> dockerRunBase(SandboxSpec spec);

    /** Force-removes a container if it still exists. Never throws. */
    void removeContainer(String containerName);
}
