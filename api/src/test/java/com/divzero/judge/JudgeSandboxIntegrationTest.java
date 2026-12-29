package com.divzero.judge;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.awaitility.Awaitility.await;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.divzero.config.AppProperties;
import com.divzero.dto.JudgeResult;
import com.divzero.entity.Language;
import com.divzero.entity.ProblemEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.entity.TestCaseEntity;
import com.divzero.event.SubmissionCreatedEvent;
import com.divzero.exception.JudgeInfrastructureException;
import com.divzero.repository.ProblemRepository;
import com.divzero.repository.TestCaseRepository;
import com.divzero.service.JudgeService;
import com.divzero.service.impl.CompilerServiceImpl;
import com.divzero.service.impl.DockerProcessServiceImpl;
import com.divzero.service.impl.ExecutionServiceImpl;
import com.divzero.service.impl.JudgeServiceImpl;
import com.divzero.service.impl.VerdictServiceImpl;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.CompletableFuture;
import java.util.stream.Stream;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.RepeatedTest;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.testcontainers.junit.jupiter.EnabledIfDockerAvailable;

/**
 * The judge against real Docker and real compilers: every verdict, and programs that attack the sandbox,
 * the judge or the other tests. Only the two repositories are faked.
 */
@EnabledIfDockerAvailable
class JudgeSandboxIntegrationTest {

    private static final String SUM = "#include <iostream>\nint main(){ long a, b; std::cin >> a >> b; std::cout << a + b; }";

    @TempDir
    Path workspaceRoot;

    private final AppProperties properties = new AppProperties();
    private final TestCaseRepository testCaseRepository = mock(TestCaseRepository.class);
    private final ProblemRepository problemRepository = mock(ProblemRepository.class);
    private final List<TestCaseEntity> tests = new ArrayList<>();
    private final ProblemEntity problem = ProblemEntity.builder()
        .id("p1").title("t").description("d").timeLimitMs(2000L).memoryLimitMb(64).build();

    private JudgeService judge;

    @BeforeEach
    void setUp() {
        properties.getJudge().setWorkspaceRoot(workspaceRoot.toString());
        DockerProcessServiceImpl docker = new DockerProcessServiceImpl(properties);
        judge = new JudgeServiceImpl(
            properties,
            testCaseRepository,
            problemRepository,
            new CompilerServiceImpl(properties, docker),
            new ExecutionServiceImpl(properties, docker),
            new VerdictServiceImpl()
        );
        when(testCaseRepository.findByProblemIdOrderByIdAsc("p1")).thenReturn(tests);
        when(problemRepository.findById("p1")).thenReturn(Optional.of(problem));
    }

    private void test(String input, String output) {
        tests.add(TestCaseEntity.builder()
            .id("t" + (tests.size() + 1)).problemId("p1").input(input).correctOutput(output).sample(true).build());
    }

    private JudgeResult judge(String code) {
        return judge.judge(event("sub" + System.nanoTime(), code));
    }

    private JudgeResult judge(Language language, String code) {
        return judge.judge(new SubmissionCreatedEvent(
            "sub" + System.nanoTime(), "u1", "p1", code, language.id(), Instant.now()
        ));
    }

    /** A Java program whose main method has the given body. */
    private static String javaMain(String body) {
        return "import java.util.*;\npublic class Main {\n  public static void main(String[] args) throws Exception {\n"
            + body + "\n  }\n}\n";
    }

    private static SubmissionCreatedEvent event(String submissionId, String code) {
        return new SubmissionCreatedEvent(submissionId, "u1", "p1", code, "cpp", Instant.now());
    }

    private void assertNothingLeftBehind() {
        await().atMost(Duration.ofSeconds(20)).untilAsserted(() -> {
            try (Stream<Path> left = Files.list(workspaceRoot)) {
                assertThat(left).as("workspaces").isEmpty();
            }
            assertThat(sandboxContainers()).as("containers").isEmpty();
        });
    }

    private static List<String> sandboxContainers() throws IOException {
        Process process = new ProcessBuilder("docker", "ps", "-a", "--filter", "name=divzero_", "--format", "{{.Names}}").start();
        return new String(process.getInputStream().readAllBytes()).lines().filter(line -> !line.isBlank()).toList();
    }

    // ── verdicts ─────────────────────────────────────────────────────────────

    @Test
    @DisplayName("a correct solution is Accepted on every test, with real times and memory, and leaves nothing behind")
    void accepted() {
        for (int i = 0; i < 10; i++) {
            test(i + " " + i, String.valueOf(2 * i));
        }

        JudgeResult result = judge(SUM);

        assertThat(result.status()).as(result.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);
        assertThat(result.judgeLogs()).contains("[execute test=t1]", "[execute test=t10]");
        assertThat(result.memoryUsageKb()).isPositive().isLessThanOrEqualTo(64 * 1024);
        // Ten trivial runs. With a container per test this measured container start-up: seconds.
        assertThat(result.executionTimeMs()).isLessThan(2000);
        assertNothingLeftBehind();
    }

    @Test
    @DisplayName("a wrong answer names the first failing test and shows a sample's data")
    void wrongAnswer() {
        test("1 1", "2");
        test("2 3", "6");
        test("4 4", "8");

        JudgeResult result = judge(SUM);

        assertThat(result.status()).isEqualTo(SubmissionStatus.WRONG_ANSWER);
        assertThat(result.responseBody()).containsEntry("input", "2 3").containsEntry("userOutput", "5");
        assertThat(result.judgeLogs()).doesNotContain("test=t3");
    }

    @Test
    @DisplayName("code that does not compile is a Compilation Error with g++'s message, and its idle sandbox is removed")
    void compilationError() {
        test("1 1", "2");

        JudgeResult result = judge("int main(){ return undeclared; }");

        assertThat(result.status()).isEqualTo(SubmissionStatus.COMPILATION_ERROR);
        assertThat(result.responseBody().get("errorDetails").toString()).contains("undeclared");
        assertNothingLeftBehind();
    }

    @Test
    @DisplayName("a crash is a Runtime Error with the signal's exit code, and a non-zero return keeps its value")
    void runtimeErrors() {
        test("", "");

        JudgeResult crash = judge("int main(){ volatile int* p = nullptr; return *p; }");
        assertThat(crash.status()).isEqualTo(SubmissionStatus.RUNTIME_ERROR);
        assertThat(crash.responseBody()).containsEntry("exitCode", 139);

        // 125 is also what the docker CLI reports for its own failures; here it is the program's.
        JudgeResult returned = judge("#include <iostream>\nint main(){ std::cerr << \"why\"; return 125; }");
        assertThat(returned.status()).isEqualTo(SubmissionStatus.RUNTIME_ERROR);
        assertThat(returned.responseBody()).containsEntry("exitCode", 125).containsEntry("stderr", "why");
    }

    @Test
    @DisplayName("an endless loop is stopped at the time limit, even if it ignores SIGTERM")
    void timeLimit() {
        test("", "");

        JudgeResult loop = judge("int main(){ for(;;); }");
        assertThat(loop.status()).isEqualTo(SubmissionStatus.TIME_LIMIT_EXCEEDED);
        assertThat(loop.executionTimeMs()).isBetween(1500L, 4500L);

        JudgeResult stubborn = judge("#include <csignal>\nint main(){ signal(SIGTERM, SIG_IGN); for(;;); }");
        assertThat(stubborn.status()).isEqualTo(SubmissionStatus.TIME_LIMIT_EXCEEDED);
        assertNothingLeftBehind();
    }

    @Test
    @DisplayName("exceeding the problem's memory limit is Memory Limit Exceeded")
    void memoryLimit() {
        test("", "");

        JudgeResult result = judge("""
            #include <vector>
            #include <cstring>
            int main(){ std::vector<char*> v; for(;;){ char* p = new char[1<<20]; memset(p, 1, 1<<20); v.push_back(p); } }
            """);

        assertThat(result.status()).as(result.judgeLogs()).isEqualTo(SubmissionStatus.MEMORY_LIMIT_EXCEEDED);
    }

    // ── hostile programs ─────────────────────────────────────────────────────

    @Test
    @DisplayName("a program cannot write to the workspace, where the judge later writes the next test's input")
    void workspaceIsReadOnly() {
        test("", "read-only");

        JudgeResult result = judge("""
            #include <cstdio>
            #include <unistd.h>
            int main(){
                bool planted = symlink("/etc/passwd", "/code/input_1.txt") == 0;
                bool replaced = rename("/code/main", "/code/x") == 0;
                FILE* f = fopen("/code/anything", "w");
                puts(planted || replaced || f ? "writable" : "read-only");
            }
            """);

        assertThat(result.status()).as(result.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);
    }

    @Test
    @DisplayName("a program runs unprivileged, without network, and cannot read root's files")
    void isolation() {
        test("", "65534 no-network no-shadow");

        JudgeResult result = judge("""
            #include <cstdio>
            #include <unistd.h>
            #include <arpa/inet.h>
            #include <sys/socket.h>
            int main(){
                sockaddr_in a{}; a.sin_family = AF_INET; a.sin_port = htons(53); inet_pton(AF_INET, "1.1.1.1", &a.sin_addr);
                bool net = connect(socket(AF_INET, SOCK_STREAM, 0), (sockaddr*)&a, sizeof a) == 0;
                bool shadow = fopen("/etc/shadow", "r") != nullptr;
                printf("%d %s %s", (int)getuid(), net ? "network" : "no-network", shadow ? "shadow" : "no-shadow");
            }
            """);

        assertThat(result.status()).as(result.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);
    }

    @Test
    @DisplayName("nothing carries over between tests: neither files in /tmp nor background processes")
    void testsAreIsolatedFromEachOther() {
        for (int i = 0; i < 3; i++) {
            test("", "clean");
        }

        // Each run leaves a file and a daemon that ignores SIGTERM; each run looks for both.
        JudgeResult result = judge("""
            #include <cstdio>
            #include <csignal>
            #include <cctype>
            #include <cstring>
            #include <dirent.h>
            #include <unistd.h>
            int main(){
                bool dirty = access("/tmp/left", F_OK) == 0 || access("/tmp/.hidden", F_OK) == 0;
                DIR* proc = opendir("/proc");
                while (dirent* e = readdir(proc)) {
                    if (!isdigit(e->d_name[0]) || atoi(e->d_name) == getpid()) continue;
                    char path[300], comm[64] = {}; snprintf(path, sizeof path, "/proc/%s/comm", e->d_name);
                    if (FILE* f = fopen(path, "r")) { fgets(comm, sizeof comm, f); fclose(f); }
                    if (strncmp(comm, "main", 4) == 0) dirty = true;
                }
                puts(dirty ? "dirty" : "clean"); fflush(stdout);
                fclose(fopen("/tmp/left", "w")); fclose(fopen("/tmp/.hidden", "w"));
                if (fork() == 0) { setsid(); signal(SIGTERM, SIG_IGN); for(;;) pause(); }
            }
            """.replace("#include <cctype>", "#include <cctype>\n#include <cstdlib>"));

        assertThat(result.status()).as(result.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);
    }

    // Repeated because of a race it once hit only sometimes: the supervisor could not fork while the
    // killed processes still counted against the PID limit, and the sandbox was lost.
    @RepeatedTest(5)
    @DisplayName("a fork bomb is contained and does not stop the next submission from being judged")
    void forkBomb() {
        test("1 2", "3");

        JudgeResult bomb = judge("#include <unistd.h>\nint main(){ for(;;) fork(); }");
        assertThat(bomb.status()).isNotEqualTo(SubmissionStatus.ACCEPTED).isNotEqualTo(SubmissionStatus.INTERNAL_ERROR);

        assertThat(judge(SUM).status()).isEqualTo(SubmissionStatus.ACCEPTED);
        assertNothingLeftBehind();
    }

    @Test
    @DisplayName("endless output is cut off at the limit instead of filling the disk or the judge's memory")
    void outputFlood() {
        test("", "");

        JudgeResult result = judge("#include <cstdio>\nint main(){ for(;;) puts(\"spam spam spam spam\"); }");

        assertThat(result.status()).isEqualTo(SubmissionStatus.OUTPUT_LIMIT_EXCEEDED);
        // Small enough for a Kafka message, or the browser would hear of the verdict 15 s late.
        assertThat(result.judgeLogs()).hasSizeLessThan(20_000).contains("spam", "more characters");
    }

    @Test
    @DisplayName("a program that kills the supervisor or forges its answer only fails itself")
    void attacksOnTheSupervisor() {
        test("", "expected");

        JudgeResult killer = judge("#include <csignal>\n#include <unistd.h>\nint main(){ kill(-1, SIGTERM); pause(); }");
        assertThat(killer.status()).isNotEqualTo(SubmissionStatus.ACCEPTED);

        // Claims success on the supervisor's own channel (its parent's parent's stdout).
        JudgeResult forger = judge("""
            #include <cstdio>
            #include <cctype>
            #include <cstdlib>
            #include <dirent.h>
            int main(){
                DIR* proc = opendir("/proc");
                while (dirent* e = readdir(proc)) {
                    if (!isdigit(e->d_name[0])) continue;
                    char path[300]; snprintf(path, sizeof path, "/proc/%s/fd/1", e->d_name);
                    if (FILE* f = fopen(path, "w")) { fputs("RESULT 0 1\\n99999999\\n0\\n", f); fclose(f); }
                }
            }
            """);
        assertThat(forger.status()).isNotEqualTo(SubmissionStatus.ACCEPTED);
        assertNothingLeftBehind();
    }

    // ── Java and Python ──────────────────────────────────────────────────────

    @Test
    @DisplayName("Java and Python solutions are Accepted, and the result names their language")
    void otherLanguagesAccepted() {
        test("1 2", "3");
        test("40 2", "42");

        JudgeResult java = judge(Language.JAVA, javaMain(
            "Scanner in = new Scanner(System.in); System.out.println(in.nextInt() + in.nextInt());"
        ));
        assertThat(java.status()).as(java.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);
        assertThat(java.language()).isEqualTo("java");
        assertThat(java.memoryUsageKb()).isPositive();

        JudgeResult python = judge(Language.PYTHON, "a, b = map(int, input().split())\nprint(a + b)\n");
        assertThat(python.status()).as(python.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);
        assertThat(python.language()).isEqualTo("python");

        assertThat(judge(Language.PYTHON, "print(0)").status()).isEqualTo(SubmissionStatus.WRONG_ANSWER);
        assertNothingLeftBehind();
    }

    @Test
    @DisplayName("a program that cannot start is a Compilation Error that says why")
    void otherLanguagesCompilationErrors() {
        test("", "");

        assertCompilationError(judge(Language.JAVA, javaMain("int x")), "';' expected");
        assertCompilationError(judge(Language.JAVA, "class Solution {}"), "a class named Main");
        assertCompilationError(judge(Language.JAVA, "package a.b;\npublic class Main {}"), "without a package");
        assertCompilationError(judge(Language.PYTHON, "def f(:\n    pass\n"), "line 1", "SyntaxError");
        // Includes the directories javac made for the package.
        assertNothingLeftBehind();
    }

    private static void assertCompilationError(JudgeResult result, String... reasons) {
        assertThat(result.status()).as(result.judgeLogs()).isEqualTo(SubmissionStatus.COMPILATION_ERROR);
        assertThat(result.responseBody().get("errorDetails").toString()).contains(reasons);
    }

    @Test
    @DisplayName("an exception is a Runtime Error that shows a sample's stack trace")
    void otherLanguagesRuntimeErrors() {
        test("", "");

        JudgeResult java = judge(Language.JAVA, javaMain("int[] x = new int[1]; x[2] = 1;"));
        assertThat(java.status()).isEqualTo(SubmissionStatus.RUNTIME_ERROR);
        assertThat(java.responseBody().get("stderr").toString()).contains("ArrayIndexOutOfBoundsException");

        JudgeResult python = judge(Language.PYTHON, "[][5]");
        assertThat(python.status()).isEqualTo(SubmissionStatus.RUNTIME_ERROR);
        assertThat(python.responseBody().get("stderr").toString()).contains("IndexError");
    }

    @Test
    @DisplayName("Java and Python get a multiple of the time limit, and are stopped after it")
    void otherLanguagesTimeLimit() {
        problem.setTimeLimitMs(1000L);
        test("", "");

        JudgeResult java = judge(Language.JAVA, javaMain("for (;;);"));
        assertThat(java.status()).isEqualTo(SubmissionStatus.TIME_LIMIT_EXCEEDED);
        assertThat(java.executionTimeMs()).isBetween(1900L, 5000L);

        JudgeResult python = judge(Language.PYTHON, "while True: pass");
        assertThat(python.status()).isEqualTo(SubmissionStatus.TIME_LIMIT_EXCEEDED);
        assertThat(python.executionTimeMs()).isBetween(2900L, 6000L);
    }

    @Test
    @DisplayName("the memory limit holds for Java and Python, and a Java program may use all of it")
    void otherLanguagesMemoryLimit() {
        test("", "50");

        JudgeResult java = judge(Language.JAVA, javaMain(
            "List<byte[]> all = new ArrayList<>(); for (;;) all.add(new byte[1 << 20]);"
        ));
        assertThat(java.status()).as(java.judgeLogs()).isEqualTo(SubmissionStatus.MEMORY_LIMIT_EXCEEDED);

        JudgeResult python = judge(Language.PYTHON, "x = []\nwhile True: x.append(bytearray(1 << 20))");
        assertThat(python.status()).as(python.judgeLogs()).isEqualTo(SubmissionStatus.MEMORY_LIMIT_EXCEEDED);

        // 50 of the 64 MB. The JVM's own memory must not count against the problem's limit.
        JudgeResult within = judge(Language.JAVA, javaMain("""
            List<byte[]> all = new ArrayList<>();
            for (int i = 0; i < 50; i++) { byte[] mb = new byte[1 << 20]; Arrays.fill(mb, (byte) 1); all.add(mb); }
            System.out.println(all.size());
            """));
        assertThat(within.status()).as(within.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);
    }

    @Test
    @DisplayName("recursion 100000 deep works in Java")
    void deepJavaRecursion() {
        test("", "100000");

        JudgeResult result = judge(Language.JAVA, """
            public class Main {
                static int depth(int n) { return n == 0 ? 0 : 1 + depth(n - 1); }
                public static void main(String[] args) { System.out.println(depth(100000)); }
            }
            """);

        assertThat(result.status()).as(result.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);
    }

    @Test
    @DisplayName("endless output is Output Limit Exceeded, although each language ends differently at the limit")
    void otherLanguagesOutputFlood() {
        problem.setTimeLimitMs(1000L);
        test("", "");

        assertThat(judge(Language.JAVA, javaMain("for (;;) System.out.println(\"spam spam spam\");")).status())
            .isEqualTo(SubmissionStatus.OUTPUT_LIMIT_EXCEEDED);
        assertThat(judge(Language.PYTHON, "while True: print('spam spam spam')").status())
            .isEqualTo(SubmissionStatus.OUTPUT_LIMIT_EXCEEDED);
    }

    @Test
    @DisplayName("Java and Python programs are as isolated as C++ ones, and cannot take the judge down")
    void otherLanguagesAreIsolated() {
        problem.setTimeLimitMs(1000L);
        test("", "65534 [] no-network");

        JudgeResult python = judge(Language.PYTHON, """
            import os, socket
            written = []
            for path in ("/code/x", "/etc/x", "/code/main.py"):
                try:
                    open(path, "w")
                    written.append(path)
                except OSError:
                    pass
            try:
                socket.create_connection(("1.1.1.1", 53), 1)
                network = "network"
            except OSError:
                network = "no-network"
            print(os.getuid(), written, network)
            """);
        assertThat(python.status()).as(python.judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED);

        JudgeResult forks = judge(Language.PYTHON, """
            import os
            while True:
                try:
                    os.fork()
                except OSError:
                    pass
            """);
        assertThat(forks.status()).isNotIn(SubmissionStatus.ACCEPTED, SubmissionStatus.INTERNAL_ERROR);

        JudgeResult threads = judge(Language.JAVA, javaMain("""
            for (;;) new Thread(() -> { for (;;) try { Thread.sleep(1000); } catch (Exception e) { } }).start();
            """));
        assertThat(threads.status()).isNotIn(SubmissionStatus.ACCEPTED, SubmissionStatus.INTERNAL_ERROR);
        assertNothingLeftBehind();
    }

    // ── judge failures ───────────────────────────────────────────────────────

    @Test
    @DisplayName("a missing language image is the judge's failure, not a Compilation Error")
    void missingImageIsNotAVerdict() {
        test("1 2", "3");
        properties.getJudge().setPythonImage("divzero-no-such-image:none");

        assertThatThrownBy(() -> judge(Language.PYTHON, "print(3)")).isInstanceOf(JudgeInfrastructureException.class);
        assertThat(judge(SUM).status()).isEqualTo(SubmissionStatus.ACCEPTED);
    }

    @Test
    @DisplayName("two attempts at the same submission at the same time do not disturb each other")
    void concurrentAttemptsDoNotCollide() {
        test("1 2", "3");
        test("2 2", "4");
        SubmissionCreatedEvent event = event("same-submission", SUM);

        // Same id, so this used to collide on the container name: "already in use" was reported
        // to the user as a Compilation Error, and each attempt removed the other's container.
        List<CompletableFuture<JudgeResult>> attempts = Stream.generate(
            () -> CompletableFuture.supplyAsync(() -> judge.judge(event))
        ).limit(3).toList();

        assertThat(attempts).allSatisfy(attempt ->
            assertThat(attempt.join().status()).as(attempt.join().judgeLogs()).isEqualTo(SubmissionStatus.ACCEPTED)
        );
        assertNothingLeftBehind();
    }

    @Test
    @DisplayName("when Docker cannot run the sandbox there is no verdict, so the submission is retried")
    void dockerFailureIsNotAVerdict() {
        test("1 2", "3");
        properties.getJudge().setCpus("not-a-number");
        assertThatThrownBy(() -> judge(SUM)).isInstanceOf(JudgeInfrastructureException.class);

        properties.getJudge().setCpus("0.5");
        properties.getJudge().setCompileCpus("not-a-number");
        assertThatThrownBy(() -> judge(SUM)).isInstanceOf(JudgeInfrastructureException.class);

        properties.getJudge().setDockerCommand("no-such-docker-binary");
        assertThatThrownBy(() -> judge(SUM)).isInstanceOf(JudgeInfrastructureException.class);

        // Newer versions of the docker command exit with 1 when Docker is down, just as a compiler does.
        properties.getJudge().setDockerCommand("docker --host unix:///no-such-socket");
        assertThatThrownBy(() -> judge(SUM)).isInstanceOf(JudgeInfrastructureException.class);
        properties.getJudge().setDockerCommand("docker");
    }
}
