package com.divzero.service.impl;

import com.divzero.config.AppProperties;
import com.divzero.dto.JudgeWorkspace;
import com.divzero.dto.SandboxSpec;
import com.divzero.service.DockerProcessService;
import com.divzero.service.ExecutionSandbox;
import com.divzero.service.ExecutionService;
import jakarta.annotation.PreDestroy;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class ExecutionServiceImpl implements ExecutionService {

    private static final String SUPERVISOR_RESOURCE = "/judge/supervisor.sh";
    private static final String SUPERVISOR_FILE = "supervisor.sh";
    /** The unit of {@code ulimit -f}. */
    private static final int ULIMIT_BLOCK_BYTES = 512;

    private final AppProperties appProperties;
    private final DockerProcessService dockerProcessService;

    /** Blocking reads of sandbox output, so that the judge thread can wait for them with a timeout. */
    private final ExecutorService readers = Executors.newCachedThreadPool(runnable -> {
        Thread thread = new Thread(runnable, "sandbox-reader");
        thread.setDaemon(true);
        return thread;
    });

    @PreDestroy
    void shutdown() {
        readers.shutdownNow();
    }

    @Override
    public ExecutionSandbox open(JudgeWorkspace workspace, String memoryLimit) throws IOException {
        try (InputStream supervisor = ExecutionServiceImpl.class.getResourceAsStream(SUPERVISOR_RESOURCE)) {
            if (supervisor == null) {
                throw new IllegalStateException("Missing classpath resource " + SUPERVISOR_RESOURCE);
            }
            Files.copy(supervisor, workspace.directory().resolve(SUPERVISOR_FILE));
        }

        AppProperties.Judge judge = appProperties.getJudge();
        int outputLimit = judge.getOutputLimitBytes();
        int outputBlocks = (outputLimit + ULIMIT_BLOCK_BYTES - 1) / ULIMIT_BLOCK_BYTES;
        String containerName = workspace.containerName("run");
        List<String> command = dockerProcessService.dockerRunBase(new SandboxSpec(
            workspace.directory(),
            containerName,
            Toolchain.sandboxMemory(workspace.language(), judge, memoryLimit),
            judge.getCpus(),
            false,
            true
        ));
        command.add(Toolchain.image(workspace.language(), judge));
        command.add("sh");
        command.add("/code/" + SUPERVISOR_FILE);
        command.add(String.valueOf(outputBlocks));
        command.addAll(Toolchain.runCommand(workspace.language(), memoryLimit));

        return new DockerExecutionSandbox(
            workspace,
            containerName,
            dockerProcessService,
            dockerProcessService.start(command),
            readers,
            outputBlocks * ULIMIT_BLOCK_BYTES
        );
    }
}
