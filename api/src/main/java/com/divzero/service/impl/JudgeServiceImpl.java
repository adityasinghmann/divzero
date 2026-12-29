package com.divzero.service.impl;

import com.divzero.config.AppProperties;
import com.divzero.dto.CompileResult;
import com.divzero.dto.ExecutionResult;
import com.divzero.dto.JudgeResult;
import com.divzero.dto.JudgeWorkspace;
import com.divzero.entity.Language;
import com.divzero.entity.ProblemEntity;
import com.divzero.entity.TestCaseEntity;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.repository.ProblemRepository;
import com.divzero.repository.TestCaseRepository;
import com.divzero.exception.JudgeInfrastructureException;
import com.divzero.service.CompilerService;
import com.divzero.service.ExecutionSandbox;
import com.divzero.service.ExecutionService;
import com.divzero.service.JudgeService;
import com.divzero.service.VerdictService;
import jakarta.annotation.PreDestroy;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryIteratorException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.attribute.FileTime;
import java.nio.file.attribute.PosixFileAttributeView;
import java.nio.file.attribute.PosixFilePermissions;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class JudgeServiceImpl implements JudgeService {

    private static final String WORKSPACE_PREFIX = "divzero_";

    /** Far longer than any submission takes. */
    private static final Duration ABANDONED_AFTER = Duration.ofHours(1);

    private final AppProperties appProperties;
    private final TestCaseRepository testCaseRepository;
    private final ProblemRepository problemRepository;
    private final CompilerService compilerService;
    private final ExecutionService executionService;
    private final VerdictService verdictService;

    /** Long enough ago that the first submission after a start looks for leftovers. */
    private final AtomicLong lastSweep = new AtomicLong(System.nanoTime() - ABANDONED_AFTER.toNanos());

    /** Sandbox teardown says nothing about the verdict, so the verdict does not wait for it. */
    private final ExecutorService cleanup = Executors.newCachedThreadPool(
        runnable -> new Thread(runnable, "judge-cleanup")
    );

    @PreDestroy
    void finishCleanup() throws InterruptedException {
        cleanup.shutdown();
        if (!cleanup.awaitTermination(15, TimeUnit.SECONDS)) {
            log.warn("Judge cleanup did not finish before shutdown");
        }
    }

    @Override
    public JudgeResult judge(SubmissionCreatedEvent event) {
        return compileAndRun(event).withLanguage(event.language());
    }

    private JudgeResult compileAndRun(SubmissionCreatedEvent event) {
        JudgeWorkspace workspace = null;
        ExecutionSandbox sandbox = null;
        CompileResult compileResult = null;
        List<ExecutionResult> executions = new ArrayList<>();

        try {
            Language language = Language.of(event.language());
            workspace = createWorkspace(event.submissionId(), language);
            Files.writeString(workspace.sourcePath(), event.code(), StandardCharsets.UTF_8);

            List<TestCaseEntity> tests = testCaseRepository.findByProblemIdOrderByIdAsc(event.problemId());
            // Never judge against an empty suite: the loop below would run nothing and fall through
            // to Accepted. Submit rejects this up front; this guards events already in flight.
            if (tests.isEmpty()) {
                throw new IllegalStateException("Problem " + event.problemId() + " has no test cases");
            }

            // SubmissionCreatedEvent does not carry the limits, so they are read from the problem
            // row here. The configured app.judge values are only a fallback for a problem row that
            // is missing or has no value.
            ProblemEntity problem = problemRepository.findById(event.problemId()).orElse(null);
            long timeLimitMs = Toolchain.timeLimitMs(
                language, appProperties.getJudge(), resolveTimeLimitMs(problem)
            );
            String memoryLimit = resolveMemoryLimit(problem);

            log.info(
                "Starting judge submissionId={} userId={} problemId={} language={} tests={} timeLimitMs={} memory={}",
                event.submissionId(),
                event.userId(),
                event.problemId(),
                language.id(),
                tests.size(),
                timeLimitMs,
                memoryLimit
            );

            // Started first so that its container comes up while the compiler is running.
            sandbox = executionService.open(workspace, memoryLimit);
            compileResult = compilerService.compile(workspace);
            if (!compileResult.successful()) {
                return verdictService.compilationError(compileResult);
            }

            for (int i = 0; i < tests.size(); i++) {
                executions.add(sandbox.execute(tests.get(i), i, timeLimitMs));

                Optional<JudgeResult> verdict = verdictService.evaluateExecution(compileResult, executions);
                if (verdict.isPresent()) {
                    return verdict.get();
                }
            }

            return verdictService.accepted(compileResult, executions);
        } catch (JudgeInfrastructureException error) {
            // Not a verdict: the Kafka listener retries the submission, then dead-letters it.
            throw error;
        } catch (Exception error) {
            if (error instanceof InterruptedException) {
                Thread.currentThread().interrupt();
            }
            return verdictService.internalError(compileResult, executions, error);
        } finally {
            cleanUpInBackground(sandbox, workspace);
        }
    }

    private void cleanUpInBackground(ExecutionSandbox sandbox, JudgeWorkspace workspace) {
        cleanup.execute(() -> {
            // In this order: the workspace is mounted in the sandbox.
            if (sandbox != null) {
                sandbox.close();
            }
            if (workspace != null) {
                cleanupWorkspace(workspace.directory());
            }
            removeAbandonedWorkspaces();
        });
    }

    /**
     * A judge that was killed in the middle of a submission never came to delete its workspace, with
     * somebody's code in it. Looks for such directories at most once an hour, and leaves alone any
     * that is young enough to belong to a submission still being judged, here or by another judge.
     */
    private void removeAbandonedWorkspaces() {
        String workspaceRoot = appProperties.getJudge().getWorkspaceRoot();
        long now = System.nanoTime();
        long last = lastSweep.get();
        if (workspaceRoot == null || workspaceRoot.isBlank()
            || now - last < ABANDONED_AFTER.toNanos() || !lastSweep.compareAndSet(last, now)) {
            return;
        }
        FileTime limit = FileTime.from(Instant.now().minus(ABANDONED_AFTER));
        try (var directories = Files.newDirectoryStream(Paths.get(workspaceRoot), WORKSPACE_PREFIX + "*")) {
            for (Path directory : directories) {
                if (Files.getLastModifiedTime(directory).compareTo(limit) < 0) {
                    log.info("Removing abandoned judge workspace {}", directory);
                    cleanupWorkspace(directory);
                }
            }
        } catch (IOException | DirectoryIteratorException error) {
            log.warn("Could not look for abandoned judge workspaces in {}", workspaceRoot, error);
        }
    }

    private long resolveTimeLimitMs(ProblemEntity problem) {
        if (problem != null && problem.getTimeLimitMs() != null) {
            return problem.getTimeLimitMs();
        }
        return appProperties.getJudge().getExecutionTimeoutMs();
    }

    private String resolveMemoryLimit(ProblemEntity problem) {
        if (problem != null && problem.getMemoryLimitMb() != null) {
            return problem.getMemoryLimitMb() + "m";
        }
        return appProperties.getJudge().getMemory();
    }

    @Override
    public JudgeWorkspace createWorkspace(String submissionId, Language language) throws IOException {
        String workspaceRoot = appProperties.getJudge().getWorkspaceRoot();
        Path directory;
        if (workspaceRoot == null || workspaceRoot.isBlank()) {
            directory = Files.createTempDirectory(WORKSPACE_PREFIX + submissionId + "_");
        } else {
            Path root = Paths.get(workspaceRoot).toAbsolutePath().normalize();
            Files.createDirectories(root);
            directory = Files.createTempDirectory(root, WORKSPACE_PREFIX + submissionId + "_");
        }
        makeWorkspaceWritableBySandboxUser(directory);
        return new JudgeWorkspace(submissionId, UUID.randomUUID().toString().substring(0, 8), directory, language);
    }

    /**
     * The sandbox runs as an unprivileged uid (app.judge.run-as-user), which will not match the
     * uid that owns this freshly created directory, so the compiler could not write its output
     * into the bind mount. (Only the compiler's mount is writable; the submitted program sees the
     * same directory read-only.) Widening the directory to rwxrwxrwx is safe because it lives under a
     * private per-submission temp directory that is deleted after judging.
     * Skipped on filesystems without POSIX attribute support (Windows), where the Docker Desktop
     * bind-mount layer already presents the mount as world-writable.
     */
    private void makeWorkspaceWritableBySandboxUser(Path directory) {
        try {
            if (!Files.getFileStore(directory).supportsFileAttributeView(PosixFileAttributeView.class)) {
                return;
            }
            Files.setPosixFilePermissions(directory, PosixFilePermissions.fromString("rwxrwxrwx"));
        } catch (IOException | UnsupportedOperationException error) {
            log.warn("Could not relax permissions on judge workspace {}", directory, error);
        }
    }

    @Override
    public void cleanupWorkspace(Path workDir) {
        if (workDir == null) {
            return;
        }
        try (var paths = Files.walk(workDir)) {
            paths.sorted(Comparator.reverseOrder()).forEach(path -> {
                try {
                    Files.deleteIfExists(path);
                } catch (IOException error) {
                    log.warn("Failed to delete temporary path {}", path, error);
                }
            });
        } catch (IOException error) {
            log.warn("Failed to cleanup temporary judge directory {}", workDir, error);
        }
    }
}
