package com.divzero.dto;

import java.nio.file.Path;

/**
 * What differs between the sandbox's two uses; everything else (no network, unprivileged user,
 * read-only rootfs, PID cap) is the same for every container.
 *
 * @param containerName     unique per attempt, so two attempts can never collide or remove each other
 * @param memoryLimit       Docker-format limit, for example "256m"
 * @param cpus              Docker-format CPU quota, for example "0.5"
 * @param writableWorkspace whether /code is writable. Only the compiler needs that; a submitted
 *                          program must never be able to write where the judge later reads or writes
 * @param interactive       keep stdin attached, for the execution supervisor's command channel
 */
public record SandboxSpec(
    Path workDir,
    String containerName,
    String memoryLimit,
    String cpus,
    boolean writableWorkspace,
    boolean interactive
) {
}
