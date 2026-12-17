package com.divzero.service.impl;

import com.divzero.config.AppProperties;
import com.divzero.dto.CompileResult;
import com.divzero.dto.JudgeProcessResult;
import com.divzero.dto.JudgeWorkspace;
import com.divzero.dto.SandboxSpec;
import com.divzero.exception.JudgeInfrastructureException;
import com.divzero.service.CompilerService;
import com.divzero.service.DockerProcessService;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.TimeUnit;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class CompilerServiceImpl implements CompilerService {

    private final AppProperties appProperties;
    private final DockerProcessService dockerProcessService;

    @Override
    public CompileResult compile(JudgeWorkspace workspace) throws InterruptedException {
        String containerName = workspace.containerName("compile");
        // Compilation deliberately uses its own memory and CPU budgets, not the execution limits:
        // g++ needs far more headroom than the submitted program does, a low per-problem limit
        // must not turn every submission into a compile failure, and compile time is not scored.
        List<String> command = dockerProcessService.dockerRunBase(new SandboxSpec(
            workspace.directory(),
            containerName,
            appProperties.getJudge().getMemory(),
            appProperties.getJudge().getCompileCpus(),
            true,
            false
        ));
        command.add(appProperties.getJudge().getDockerImage());
        command.add("sh");
        command.add("-c");
        command.add("g++ /code/" + JudgeWorkspace.SOURCE_FILE
            + " -o /code/" + JudgeWorkspace.BINARY_FILE
            + " && chmod +x /code/" + JudgeWorkspace.BINARY_FILE);

        long started = System.nanoTime();
        JudgeProcessResult processResult = dockerProcessService.run(
            command,
            Duration.ofMillis(appProperties.getJudge().getCompileTimeoutMs()),
            containerName
        );
        long durationMs = TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - started);
        log.info(
            "Compilation finished submissionId={} exitCode={} timedOut={} durationMs={}",
            workspace.submissionId(),
            processResult.exitCode(),
            processResult.timedOut(),
            durationMs
        );
        if (isDockerFailure(processResult)) {
            throw new JudgeInfrastructureException(
                "Compiler container failed exitCode=" + processResult.exitCode()
                    + " docker: " + processResult.stderr().trim()
            );
        }
        return new CompileResult(processResult, durationMs);
    }

    /**
     * 125: docker refused to run the container. 126 and 127: the image has no usable shell or g++.
     * g++ never exits with these, so the submitted code was not compiled at all, and calling that
     * a Compilation Error would blame the user for a broken judge.
     */
    private static boolean isDockerFailure(JudgeProcessResult result) {
        return !result.timedOut() && result.exitCode() >= 125 && result.exitCode() <= 127;
    }
}
