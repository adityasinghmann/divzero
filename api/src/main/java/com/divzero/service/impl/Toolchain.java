package com.divzero.service.impl;

import com.divzero.config.AppProperties;
import com.divzero.entity.Language;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Everything that differs between the languages: the image, how a submission is compiled, how it is
 * run, and how the problem's limits (written with C++ in mind) apply to it. The containers
 * themselves are locked down in the same way for all of them.
 */
final class Toolchain {

    private static final Pattern MEMORY = Pattern.compile("(\\d+)([bkmgBKMG]?)");

    private Toolchain() {
    }

    static String image(Language language, AppProperties.Judge judge) {
        return switch (language) {
            case CPP -> judge.getDockerImage();
            case JAVA -> judge.getJavaImage();
            case PYTHON -> judge.getPythonImage();
        };
    }

    /**
     * Run by {@code sh -c} in a container that may write to /code. It must fail when the program
     * cannot be started, with the reason on stderr, and never with 125 to 127, which mean that the
     * image itself is broken.
     */
    static String compileScript(Language language) {
        return switch (language) {
            case CPP -> "g++ /code/main.cpp -o /code/main && chmod +x /code/main";
            // -proc:none: no annotation processor, so submitted code never runs at compile time.
            // A package puts Main.class into a directory. Nothing else creates one, and only this
            // user can remove it.
            case JAVA -> """
                javac -J-XX:+UseSerialGC -J-XX:TieredStopAtLevel=1 -J-XX:-UsePerfData \\
                  -proc:none -encoding UTF-8 -d /code /code/Main.java || exit $?
                [ -f /code/Main.class ] && exit 0
                rm -rf /code/*/
                echo "The program must have a class named Main, without a package declaration." >&2
                exit 1
                """;
            // Python has no compiler to run, but a syntax error is found without running anything.
            case PYTHON -> """
                python3 -I -c '
                import sys, traceback
                try:
                    with open("/code/main.py", "rb") as source:
                        compile(source.read(), "main.py", "exec")
                except (SyntaxError, ValueError) as error:
                    sys.exit("".join(traceback.format_exception_only(error)).rstrip())
                '
                """;
        };
    }

    /**
     * What the supervisor runs for every test.
     *
     * @param memoryLimit the problem's limit in Docker format
     */
    static List<String> runCommand(Language language, String memoryLimit) {
        return switch (language) {
            case CPP -> List.of("/code/main");
            // The heap gets the problem's whole limit; see sandboxMemory for the JVM's own needs.
            // A deep stack because recursion that is fine in C++ overflows Java's default 1 MB.
            // No perf data: it is a file in /tmp that nobody reads.
            case JAVA -> List.of(
                "java",
                "-Xmx" + megabytes(memoryLimit) + "m",
                "-Xss64m",
                "-XX:+UseSerialGC",
                "-XX:-UsePerfData",
                "-cp",
                "/code",
                "Main"
            );
            case PYTHON -> List.of("python3", "-B", "/code/main.py");
        };
    }

    /**
     * The container's memory limit. The JVM needs memory besides the heap (its code, class data and
     * stacks), and without room for it the kernel would kill programs that stay within their limit.
     */
    static String sandboxMemory(Language language, AppProperties.Judge judge, String memoryLimit) {
        return language == Language.JAVA
            ? megabytes(memoryLimit) + judge.getJavaMemoryOverheadMb() + "m"
            : memoryLimit;
    }

    static long timeLimitMs(Language language, AppProperties.Judge judge, long problemLimitMs) {
        return switch (language) {
            case CPP -> problemLimitMs;
            case JAVA -> problemLimitMs * judge.getJavaTimeFactor();
            case PYTHON -> problemLimitMs * judge.getPythonTimeFactor();
        };
    }

    private static long megabytes(String memoryLimit) {
        Matcher matcher = MEMORY.matcher(memoryLimit.trim());
        if (!matcher.matches()) {
            throw new IllegalArgumentException("Not a Docker memory limit: " + memoryLimit);
        }
        long value = Long.parseLong(matcher.group(1));
        return Math.max(1, switch (matcher.group(2).toLowerCase()) {
            case "g" -> value * 1024;
            case "m" -> value;
            case "k" -> value / 1024;
            default -> value / (1024 * 1024);
        });
    }
}
