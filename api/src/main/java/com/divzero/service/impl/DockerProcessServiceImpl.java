package com.divzero.service.impl;

import com.divzero.config.AppProperties;
import com.divzero.dto.JudgeProcessResult;
import com.divzero.dto.SandboxSpec;
import com.divzero.exception.JudgeInfrastructureException;
import com.divzero.service.DockerProcessService;
import jakarta.annotation.PreDestroy;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class DockerProcessServiceImpl implements DockerProcessService {

    /** {@code docker run}'s own failure, as opposed to the exit code of the command it ran. */
    private static final int DOCKER_FAILURE_EXIT_CODE = 125;

    private final AppProperties appProperties;

    /**
     * Stream readers block for a container's whole lifetime. They have their own threads because on
     * the common pool (sized to the CPU count) concurrent judges would starve each other's readers.
     */
    private final ExecutorService streamReaders = Executors.newCachedThreadPool(runnable -> {
        Thread thread = new Thread(runnable, "docker-stream");
        thread.setDaemon(true);
        return thread;
    });

    @PreDestroy
    void shutdown() {
        streamReaders.shutdownNow();
    }

    @Override
    public JudgeProcessResult run(List<String> command, Duration timeout, String containerName)
        throws InterruptedException {
        Process process = start(command);
        int outputLimit = appProperties.getJudge().getOutputLimitBytes();
        CompletableFuture<String> stdout = CompletableFuture.supplyAsync(
            () -> readStream(process.getInputStream(), outputLimit), streamReaders
        );
        CompletableFuture<String> stderr = CompletableFuture.supplyAsync(
            () -> readStream(process.getErrorStream(), outputLimit), streamReaders
        );

        // --rm already removes a container that ran to completion, so a second CLI process per
        // container is spent only when that cannot be relied on.
        boolean mayBeLeftBehind = true;
        try {
            if (!process.waitFor(timeout.toMillis(), TimeUnit.MILLISECONDS)) {
                log.warn("Docker process timed out, container={}", containerName);
                process.destroyForcibly();
                process.waitFor(5, TimeUnit.SECONDS);
                return new JudgeProcessResult(124, futureValue(stdout), futureValue(stderr), true);
            }
            mayBeLeftBehind = process.exitValue() == DOCKER_FAILURE_EXIT_CODE;
            return new JudgeProcessResult(
                process.exitValue(),
                futureValue(stdout),
                futureValue(stderr),
                false
            );
        } finally {
            if (mayBeLeftBehind) {
                process.destroyForcibly();
                removeContainer(containerName);
            }
        }
    }

    @Override
    public Process start(List<String> command) {
        try {
            return new ProcessBuilder(command).start();
        } catch (IOException error) {
            throw new JudgeInfrastructureException("Could not start the docker CLI", error);
        }
    }

    @Override
    public List<String> dockerRunBase(SandboxSpec spec) {
        List<String> command = dockerCommand();
        command.add("run");
        command.add("--rm");
        // Without an init process the shell execs `timeout` into PID 1, where the SIGTERM it
        // sends to the submitted program has no effect and the in-container time limit silently
        // never fires. tini also reaps the orphans a forking submission leaves behind.
        command.add("--init");
        if (spec.interactive()) {
            command.add("--interactive");
        }
        command.add("--name");
        command.add(spec.containerName());
        command.add("--network");
        command.add("none");
        command.add("--memory");
        command.add(spec.memoryLimit());
        // Without this Docker also grants the same amount again as swap, so a program could use
        // up to twice the problem's declared limit before being stopped.
        command.add("--memory-swap");
        command.add(spec.memoryLimit());
        command.add("--cpus");
        command.add(spec.cpus());
        command.add("--pids-limit");
        command.add(String.valueOf(appProperties.getJudge().getPidsLimit()));
        command.add("--security-opt");
        command.add("no-new-privileges");
        command.add("--user");
        command.add(appProperties.getJudge().getRunAsUser());
        if (appProperties.getJudge().isReadOnlyRootfs()) {
            // --read-only does not apply to bind mounts (see volumeMount); /tmp is supplied
            // separately as a small non-executable tmpfs.
            command.add("--read-only");
            command.add("--tmpfs");
            command.add("/tmp:rw,noexec,nosuid,size="
                + appProperties.getJudge().getTmpfsSizeBytes());
        }
        command.add("-v");
        command.add(volumeMount(spec.workDir(), spec.writableWorkspace()));
        return command;
    }

    @Override
    public void removeContainer(String containerName) {
        try {
            List<String> command = dockerCommand();
            command.add("rm");
            command.add("-f");
            command.add(containerName);
            Process process = new ProcessBuilder(command)
                .redirectErrorStream(true)
                .redirectOutput(ProcessBuilder.Redirect.DISCARD)
                .start();
            process.waitFor(10, TimeUnit.SECONDS);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
        } catch (IOException error) {
            log.warn("Could not remove container {}", containerName, error);
        }
    }

    private String readStream(InputStream stream, int maxBytes) {
        try (InputStream input = stream; ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[8192];
            int total = 0;
            int read;
            while ((read = input.read(buffer)) != -1) {
                int remaining = maxBytes - total;
                if (remaining > 0) {
                    int writeLength = Math.min(read, remaining);
                    output.write(buffer, 0, writeLength);
                    total += writeLength;
                }
            }
            return output.toString(StandardCharsets.UTF_8);
        } catch (IOException error) {
            log.warn("Failed to read process stream", error);
            return "";
        }
    }

    private String futureValue(CompletableFuture<String> future) {
        try {
            return future.get(5, TimeUnit.SECONDS);
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            return "";
        } catch (ExecutionException | TimeoutException error) {
            return "";
        }
    }

    private List<String> dockerCommand() {
        return new ArrayList<>(
            List.of(appProperties.getJudge().getDockerCommand().trim().split("\\s+"))
        );
    }

    private String volumeMount(Path workDir, boolean writable) {
        List<String> options = new ArrayList<>();
        if (!writable) {
            options.add("ro");
        }
        String label = appProperties.getJudge().getVolumeLabel();
        if (label != null && !label.isBlank()) {
            options.add(label.trim());
        }
        String mount = workDir.toAbsolutePath().normalize() + ":/code";
        return options.isEmpty() ? mount : mount + ":" + String.join(",", options);
    }
}
