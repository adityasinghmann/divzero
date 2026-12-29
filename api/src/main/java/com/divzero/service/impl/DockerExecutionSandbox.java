package com.divzero.service.impl;

import com.divzero.dto.ExecutionResult;
import com.divzero.dto.JudgeWorkspace;
import com.divzero.entity.TestCaseEntity;
import com.divzero.exception.JudgeInfrastructureException;
import com.divzero.service.DockerProcessService;
import com.divzero.service.ExecutionSandbox;
import java.io.BufferedInputStream;
import java.io.EOFException;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import lombok.extern.slf4j.Slf4j;

/**
 * The judge's end of the protocol described in {@code judge/supervisor.sh}.
 *
 * <p>One container serves every test of a submission, so the container's start-up and teardown are
 * paid once and, since the clock starts only after the supervisor reported READY, are never
 * counted against a time limit.
 *
 * <p>Everything read here may have been written by the submitted program, so lengths are bounded
 * and a malformed answer is the program's failure, not the judge's.
 */
@Slf4j
class DockerExecutionSandbox implements ExecutionSandbox {

    /** Bounds container start-up, which on a busy host can take seconds. */
    private static final long READY_TIMEOUT_MS = 60_000L;
    /** Head-room over the test's own limit before the judge kills the container itself. */
    private static final long GRACE_MS = 3_000L;
    private static final long TEARDOWN_TIMEOUT_MS = 5_000L;

    private static final int GNU_TIMEOUT_EXIT_CODE = 124;
    private static final int SIGTERM_EXIT_CODE = 143;
    private static final int MAX_LINE_BYTES = 128;
    private static final int MAX_DIAGNOSTIC_BYTES = 4096;

    private final JudgeWorkspace workspace;
    private final String containerName;
    private final DockerProcessService dockerProcessService;
    private final Process process;
    private final ExecutorService readers;
    private final int maxStreamBytes;

    private final InputStream fromSandbox;
    private final OutputStream toSandbox;
    /** The docker CLI's own messages: the only explanation when a container fails to start. */
    private final Future<String> diagnostics;
    private boolean ready;

    /** What the supervisor answered for one test. */
    private record Answer(int exitCode, Long peakMemoryKb, String stdout, String stderr, boolean outputLimitReached) {
        static Answer failure(int exitCode, String reason) {
            return new Answer(exitCode, null, "", reason, false);
        }
    }

    /** The sandbox answered something the supervisor never would. */
    private static class ProtocolException extends IOException {
        ProtocolException(String message) {
            super(message);
        }
    }

    DockerExecutionSandbox(
        JudgeWorkspace workspace,
        String containerName,
        DockerProcessService dockerProcessService,
        Process process,
        ExecutorService readers,
        int maxStreamBytes
    ) {
        this.workspace = workspace;
        this.containerName = containerName;
        this.dockerProcessService = dockerProcessService;
        this.process = process;
        this.readers = readers;
        this.maxStreamBytes = maxStreamBytes;
        this.fromSandbox = new BufferedInputStream(process.getInputStream());
        this.toSandbox = process.getOutputStream();
        this.diagnostics = readers.submit(() -> drain(process.getErrorStream()));
    }

    @Override
    public ExecutionResult execute(TestCaseEntity testCase, int testIndex, long timeLimitMs)
        throws IOException, InterruptedException {
        awaitReady();
        Files.writeString(
            workspace.directory().resolve("input_" + testIndex + ".txt"),
            testCase.getInput(),
            StandardCharsets.UTF_8
        );
        // Rounded up: busybox timeout takes whole seconds, and rounding down would enforce a
        // stricter limit than the problem declares.
        long timeoutSeconds = Math.max(1L, (timeLimitMs + 999L) / 1000L);

        long started = System.nanoTime();
        Answer answer;
        boolean timedOut = false;
        try {
            send(testIndex + " " + timeoutSeconds + "\n");
            answer = await(this::readAnswer, timeoutSeconds * 1000L + GRACE_MS);
            timedOut = isContainerTimeout(answer.exitCode());
        } catch (TimeoutException hung) {
            // The in-container limit did not end it, e.g. because the program ignores SIGTERM.
            log.warn("Sandbox gave no answer in time, killing container={}", containerName);
            kill();
            answer = Answer.failure(GNU_TIMEOUT_EXIT_CODE, "");
            timedOut = true;
        } catch (ProtocolException malformed) {
            log.warn("Malformed sandbox answer container={} reason={}", containerName, malformed.getMessage());
            kill();
            answer = Answer.failure(1, "The program interfered with the sandbox.");
        } catch (IOException gone) {
            answer = Answer.failure(exitCodeOfVanishedContainer(gone), "The program terminated the sandbox.");
        }
        long durationMs = TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - started);

        log.info(
            "Execution finished submissionId={} testId={} exitCode={} timedOut={} durationMs={} memoryKb={}",
            workspace.submissionId(),
            testCase.getId(),
            answer.exitCode(),
            timedOut,
            durationMs,
            answer.peakMemoryKb()
        );
        return new ExecutionResult(
            testCase.getId(),
            testCase.getInput(),
            testCase.getCorrectOutput(),
            answer.stdout(),
            answer.stderr(),
            answer.exitCode(),
            timedOut,
            durationMs,
            answer.peakMemoryKb(),
            testCase.isSample(),
            answer.outputLimitReached()
        );
    }

    @Override
    public void confirmAlive() throws InterruptedException {
        awaitReady();
        if (!process.isAlive()) {
            throw new JudgeInfrastructureException(
                "Execution sandbox was lost container=" + containerName + " docker: " + diagnosticText()
            );
        }
    }

    @Override
    public void close() {
        try {
            toSandbox.close();
        } catch (IOException alreadyGone) {
            log.debug("Sandbox input was already closed container={}", containerName);
        }
        try {
            // End of input makes the supervisor exit, and --rm then removes the container.
            if (!process.waitFor(TEARDOWN_TIMEOUT_MS, TimeUnit.MILLISECONDS)) {
                kill();
            }
        } catch (InterruptedException interrupted) {
            kill();
            Thread.currentThread().interrupt();
        }
    }

    // ── protocol ─────────────────────────────────────────────────────────────

    private void awaitReady() throws InterruptedException {
        if (ready) {
            return;
        }
        try {
            String line = await(this::readLine, READY_TIMEOUT_MS);
            if (!"READY".equals(line)) {
                throw new IOException("unexpected greeting: " + line);
            }
            ready = true;
        } catch (IOException | TimeoutException error) {
            // No submitted code has run yet, so this can only be Docker's failure.
            kill();
            throw new JudgeInfrastructureException(
                "Execution sandbox did not start container=" + containerName + " docker: " + diagnosticText(),
                error
            );
        }
    }

    private void send(String command) throws IOException {
        toSandbox.write(command.getBytes(StandardCharsets.US_ASCII));
        toSandbox.flush();
    }

    private Answer readAnswer() throws IOException {
        String[] header = readLine().split(" ");
        if (header.length != 3 || !"RESULT".equals(header[0])) {
            throw new ProtocolException("bad header");
        }
        int exitCode = (int) number(header[1], 0, 255);
        long peakBytes = number(header[2], -1, Long.MAX_VALUE);
        int stdoutSize = (int) number(readLine(), 0, maxStreamBytes);
        int stderrSize = (int) number(readLine(), 0, maxStreamBytes);
        String stdout = readText(stdoutSize);
        String stderr = readText(stderrSize);
        // Judged by size, not by exit code: at the limit a C++ program is killed by a signal, a
        // Python program gets an exception, and a Java program notices nothing and carries on.
        boolean outputLimitReached = Math.max(stdoutSize, stderrSize) >= maxStreamBytes;
        return new Answer(
            exitCode, peakBytes < 0 ? null : peakBytes / 1024L, stdout, stderr, outputLimitReached
        );
    }

    private String readLine() throws IOException {
        StringBuilder line = new StringBuilder();
        int next;
        while ((next = fromSandbox.read()) != '\n') {
            if (next < 0) {
                throw new EOFException("sandbox output ended");
            }
            if (line.length() >= MAX_LINE_BYTES) {
                throw new ProtocolException("line too long");
            }
            line.append((char) next);
        }
        return line.toString();
    }

    private String readText(int size) throws IOException {
        byte[] bytes = fromSandbox.readNBytes(size);
        if (bytes.length < size) {
            throw new EOFException("sandbox output ended");
        }
        return new String(bytes, StandardCharsets.UTF_8);
    }

    private static long number(String text, long min, long max) throws ProtocolException {
        try {
            long value = Long.parseLong(text);
            if (value >= min && value <= max) {
                return value;
            }
        } catch (NumberFormatException notANumber) {
            // reported below
        }
        throw new ProtocolException("bad number");
    }

    /** Runs a blocking read on a reader thread; killing the container is what unblocks an abandoned one. */
    private <T> T await(Callable<T> read, long timeoutMs)
        throws IOException, InterruptedException, TimeoutException {
        Future<T> pending = readers.submit(read);
        try {
            return pending.get(timeoutMs, TimeUnit.MILLISECONDS);
        } catch (ExecutionException failed) {
            if (failed.getCause() instanceof IOException io) {
                throw io;
            }
            throw new IllegalStateException("Reading sandbox output failed", failed.getCause());
        }
    }

    // ── failure handling ─────────────────────────────────────────────────────

    /**
     * The in-container limit is enforced by busybox timeout, which terminates the program with
     * SIGTERM and so reports 128 + 15 = 143 rather than GNU timeout's 124. Both are treated as a
     * time limit hit; nothing else in this sandbox sends SIGTERM to the submitted program.
     */
    private static boolean isContainerTimeout(int exitCode) {
        return exitCode == GNU_TIMEOUT_EXIT_CODE || exitCode == SIGTERM_EXIT_CODE;
    }

    /**
     * The container died while a test was running. A signal (128 + n) means the program killed
     * the supervisor, which is its own runtime error. Anything else is the docker CLI reporting
     * that it lost the container, about which the program is innocent.
     */
    private int exitCodeOfVanishedContainer(IOException cause) throws InterruptedException {
        if (process.waitFor(TEARDOWN_TIMEOUT_MS, TimeUnit.MILLISECONDS) && process.exitValue() > 128) {
            return process.exitValue();
        }
        kill();
        throw new JudgeInfrastructureException(
            "Execution sandbox was lost container=" + containerName + " docker: " + diagnosticText(),
            cause
        );
    }

    private void kill() {
        process.destroyForcibly();
        dockerProcessService.removeContainer(containerName);
    }

    private String diagnosticText() {
        try {
            return diagnostics.get(1, TimeUnit.SECONDS).trim();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            return "(unavailable)";
        } catch (ExecutionException | TimeoutException error) {
            return "(unavailable)";
        }
    }

    /** Keeps the first few KB and discards the rest, so the pipe can never fill up and block. */
    private static String drain(InputStream stream) throws IOException {
        byte[] head = stream.readNBytes(MAX_DIAGNOSTIC_BYTES);
        stream.transferTo(OutputStream.nullOutputStream());
        return new String(head, StandardCharsets.UTF_8);
    }
}
