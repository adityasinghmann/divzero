package com.divzero.security;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.startsWith;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doReturn;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.asyncDispatch;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.request;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.divzero.dto.RateLimitDecision;
import com.divzero.entity.ProblemEntity;
import com.divzero.entity.Role;
import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionStatus;
import com.divzero.entity.TestCaseEntity;
import com.divzero.entity.UserEntity;
import com.divzero.repository.ProblemRepository;
import com.divzero.repository.SubmissionOutboxRepository;
import com.divzero.repository.SubmissionRepository;
import com.divzero.repository.TestCaseRepository;
import com.divzero.repository.UserRepository;
import com.divzero.service.AuthRateLimiter;
import com.divzero.service.JwtService;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.http.MediaType;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.ResultActions;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import tools.jackson.databind.json.JsonMapper;

/**
 * Asserts that authorization is enforced by the filter chain and method security, rather than by
 * ad-hoc header checks inside services.
 *
 * <p>Kafka listeners are disabled: none of these routes publish or consume, and starting them
 * would require a broker this test has no use for.
 */
@SpringBootTest
@AutoConfigureMockMvc
@Testcontainers
@TestPropertySource(properties = {
    "app.jwt.secret=security-rules-test-secret-0123456789abc",
    "spring.kafka.listener.auto-startup=false",
    // KafkaAdmin would otherwise spend its full timeout trying to create the NewTopic beans
    // against a broker this test does not run.
    "spring.kafka.admin.auto-create=false",
    "spring.cache.type=none",
    // Submissions made here stay in the outbox; there is no broker to publish them to.
    "app.outbox.relay-enabled=false"
})
class SecurityRulesTest {

    @Container
    @ServiceConnection
    static final PostgreSQLContainer POSTGRES = new PostgreSQLContainer("postgres:16-alpine");

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private ProblemRepository problemRepository;

    @Autowired
    private TestCaseRepository testCaseRepository;

    @Autowired
    private JwtService jwtService;

    @Autowired
    private SubmissionRepository submissionRepository;

    @Autowired
    private SubmissionOutboxRepository outboxRepository;

    @MockitoSpyBean
    private AuthRateLimiter authRateLimiter;

    private String userId;
    private String userToken;
    private String otherUserToken;
    private String adminToken;

    @BeforeEach
    void issueTokens() {
        UserEntity user = persist("Uma", Role.USER);
        userId = user.getId();
        userToken = "Bearer " + jwtService.generateToken(user);
        otherUserToken = "Bearer " + jwtService.generateToken(persist("Otto", Role.USER));
        adminToken = "Bearer " + jwtService.generateToken(persist("Adam", Role.ADMIN));
    }

    /** A submission owned by the USER token's account. */
    private String submissionOwnedByUser(SubmissionStatus status) {
        ProblemEntity problem = problemRepository.save(
            ProblemEntity.builder().title("S").description("D").build()
        );
        SubmissionEntity submission = SubmissionEntity.builder()
            .userId(userId)
            .problemId(problem.getId())
            .status(status)
            .verdict(status.displayVerdict())
            .language("cpp")
            .judgeLogs("hidden-input-never-leaves")
            .build();
        if (status.terminal()) {
            submission.setResultDetails(Map.of("message", status.displayVerdict()));
        }
        return submissionRepository.save(submission).getId();
    }

    private UserEntity persist(String name, Role role) {
        return userRepository.save(UserEntity.builder()
            .name(name)
            .username(name.toLowerCase() + "-" + System.nanoTime())
            .password("hashed")
            .role(role)
            .build());
    }

    private static String problemJson() {
        return "{\"title\":\"T\",\"description\":\"D\"}";
    }

    // ── unauthenticated ──────────────────────────────────────────────────────

    @Test
    @DisplayName("unauthenticated GET /api/view-problems is 401 with a JSON body")
    void unauthenticatedViewProblemsIsUnauthorized() throws Exception {
        mockMvc.perform(get("/api/view-problems"))
            .andExpect(status().isUnauthorized())
            .andExpect(jsonPath("$.message").exists());
    }

    @Test
    @DisplayName("a garbage token is still unauthenticated, not a server error")
    void garbageTokenIsUnauthorized() throws Exception {
        mockMvc.perform(get("/api/view-problems").header("Authorization", "Bearer not-a-jwt"))
            .andExpect(status().isUnauthorized());
    }

    // ── admin-only routes ────────────────────────────────────────────────────

    @Test
    @DisplayName("a USER token on POST /api/create-problem is 403")
    void userTokenCannotCreateProblem() throws Exception {
        mockMvc.perform(post("/api/create-problem")
                .header("Authorization", userToken)
                .contentType(MediaType.APPLICATION_JSON)
                .content(problemJson()))
            .andExpect(status().isForbidden())
            .andExpect(jsonPath("$.message").exists());
    }

    @Test
    @DisplayName("an ADMIN token on POST /api/create-problem is not 403")
    void adminTokenMayCreateProblem() throws Exception {
        mockMvc.perform(post("/api/create-problem")
                .header("Authorization", adminToken)
                .contentType(MediaType.APPLICATION_JSON)
                .content(problemJson()))
            .andExpect(result ->
                org.assertj.core.api.Assertions
                    .assertThat(result.getResponse().getStatus())
                    .isNotEqualTo(403));
    }

    @Test
    @DisplayName("a USER token on GET /api/view-users is 403")
    void userTokenCannotListUsers() throws Exception {
        mockMvc.perform(get("/api/view-users").header("Authorization", userToken))
            .andExpect(status().isForbidden());
    }

    @Test
    @DisplayName("an ADMIN token on GET /api/view-users is not 403")
    void adminTokenMayListUsers() throws Exception {
        mockMvc.perform(get("/api/view-users").header("Authorization", adminToken))
            .andExpect(result ->
                org.assertj.core.api.Assertions
                    .assertThat(result.getResponse().getStatus())
                    .isNotEqualTo(403));
    }

    @Test
    @DisplayName("GET /api/view-users never includes password hashes")
    void viewUsersOmitsPasswords() throws Exception {
        mockMvc.perform(get("/api/view-users").header("Authorization", adminToken))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$[0].role").exists())
            .andExpect(jsonPath("$[*].password").isEmpty());
    }

    // ── authenticated, non-admin routes ──────────────────────────────────────

    @Test
    @DisplayName("GET /api/me returns the caller's role and no password")
    void meReturnsOwnRole() throws Exception {
        mockMvc.perform(get("/api/me").header("Authorization", userToken))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.name").value("Uma"))
            .andExpect(jsonPath("$.role").value("USER"))
            .andExpect(jsonPath("$.password").doesNotExist());
        mockMvc.perform(get("/api/me").header("Authorization", adminToken))
            .andExpect(jsonPath("$.role").value("ADMIN"));
    }

    @Test
    @DisplayName("GET /api/me without a token is 401")
    void meRequiresAuthentication() throws Exception {
        mockMvc.perform(get("/api/me")).andExpect(status().isUnauthorized());
    }

    @Test
    @DisplayName("a wrong HTTP method is 405, not a logged 500")
    void wrongMethodIsMethodNotAllowed() throws Exception {
        mockMvc.perform(get("/api/submit-code").header("Authorization", userToken))
            .andExpect(status().isMethodNotAllowed())
            .andExpect(jsonPath("$.message").value("Method not allowed"));
    }

    private ResultActions account(String path, String username, String name, String password)
        throws Exception {
        return mockMvc.perform(post(path).contentType(MediaType.APPLICATION_JSON).content(JsonMapper.builder().build()
            .writeValueAsString(Map.of("username", username, "name", name, "password", password))));
    }

    @Test
    @DisplayName("a password in any script works up to BCrypt's 72 bytes, and a longer one is refused, not a 500")
    void signupCountsPasswordBytes() throws Exception {
        String hindi = "\u092A\u093E\u0938\u0935\u0930\u094D\u0921\u0939\u0948"; // 9 characters, 27 bytes
        account("/api/signup", "bytes_ok", "N", hindi).andExpect(status().isCreated());
        account("/api/signin", "bytes_ok", "N", hindi).andExpect(status().isOk());
        account("/api/signup", "bytes_long", "N", hindi.repeat(3))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.errors.password").value(startsWith("is too long")));
    }

    @Test
    @DisplayName("a display name may use any script, but no control characters and nothing invisible or reversed")
    void signupChecksDisplayName() throws Exception {
        int i = 0;
        for (String good : new String[] {"\u0906\u0926\u093F\u0924\u094D\u092F", "\uD835\uDD4F \uD83D\uDE42", "O'Neil-Smith Jr."}) {
            account("/api/signup", "good_name" + i++, good, "long-enough-1").andExpect(status().isCreated());
        }
        for (String bad : new String[] {"a\u0000b", "a\nb", "\u202Eevil", "\u200B"}) {
            account("/api/signup", "bad_name" + i++, bad, "long-enough-1")
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.errors.name").exists());
        }
    }

    @Test
    @DisplayName("a username is taken in every spelling of its capitals, and signs in in any of them")
    void usernamesIgnoreCapitals() throws Exception {
        account("/api/signup", "Case.Ada", "Ada", "long-enough-1").andExpect(status().isCreated());
        account("/api/signup", "case.ada", "Not Ada", "long-enough-2").andExpect(status().isConflict());
        account("/api/signin", "case.ADA ", "", "long-enough-1").andExpect(status().isOk());
        account("/api/signin", "case.ada", "", "long-enough-2").andExpect(status().isUnauthorized());
    }

    @Test
    @DisplayName("a problem id with a NUL in it is unknown, not a server error")
    void nulInProblemId() throws Exception {
        mockMvc.perform(get("/api/view-problem").param("problemId", "a\0b").header("Authorization", userToken))
            .andExpect(status().isNotFound());
    }

    @Test
    @DisplayName("signup rejects a short password and an invalid username with field errors")
    void signupValidatesCredentials() throws Exception {
        mockMvc.perform(post("/api/signup")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"username\":\"bad name!\",\"name\":\"N\",\"password\":\"short\"}"))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.errors.username").exists())
            .andExpect(jsonPath("$.errors.password").exists());
    }

    @Test
    @DisplayName("submitting to an unknown problem is 404; to a problem without tests is 409")
    void submitRequiresAJudgeableProblem() throws Exception {
        mockMvc.perform(post("/api/submit-code")
                .header("Authorization", userToken)
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"code\":\"int main(){}\",\"problemId\":\"does-not-exist\"}"))
            .andExpect(status().isNotFound());

        ProblemEntity empty = problemRepository.save(
            ProblemEntity.builder().title("Empty").description("no tests").build()
        );
        mockMvc.perform(post("/api/submit-code")
                .header("Authorization", userToken)
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"code\":\"int main(){}\",\"problemId\":\"" + empty.getId() + "\"}"))
            .andExpect(status().isConflict())
            .andExpect(jsonPath("$.message").value("This problem has no test cases yet"));
    }

    @Test
    @DisplayName("a USER sees only sample tests; an ADMIN sees hidden ones too")
    void hiddenTestsAreVisibleToAdminsOnly() throws Exception {
        ProblemEntity problem = problemRepository.save(
            ProblemEntity.builder().title("P").description("D").build()
        );
        testCaseRepository.save(TestCaseEntity.builder()
            .problemId(problem.getId()).input("1").correctOutput("1").sample(true).build());
        testCaseRepository.save(TestCaseEntity.builder()
            .problemId(problem.getId()).input("hidden-in").correctOutput("hidden-out").build());

        mockMvc.perform(get("/api/view-tests").param("problemId", problem.getId())
                .header("Authorization", userToken))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.length()").value(1))
            .andExpect(jsonPath("$[0].sample").value(true));
        mockMvc.perform(get("/api/view-problem").param("problemId", problem.getId())
                .header("Authorization", userToken))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.tests.length()").value(1))
            .andExpect(jsonPath("$.tests[0].input").value("1"));

        mockMvc.perform(get("/api/view-tests").param("problemId", problem.getId())
                .header("Authorization", adminToken))
            .andExpect(jsonPath("$.length()").value(2));
        mockMvc.perform(get("/api/view-problem").param("problemId", problem.getId())
                .header("Authorization", adminToken))
            .andExpect(jsonPath("$.tests.length()").value(2));
    }

    @Test
    @DisplayName("a USER token may read the problem list")
    void userTokenMayViewProblems() throws Exception {
        mockMvc.perform(get("/api/view-problems").header("Authorization", userToken))
            .andExpect(status().isOk());
    }

    // ── submission status and events ─────────────────────────────────────────

    private static final String SSE_ACCEPT = "text/event-stream, application/json";

    @Test
    @DisplayName("GET /api/view-submission answers the owner and 404s anyone else, without judge logs")
    void submissionStatusIsOwnerOnly() throws Exception {
        String submissionId = submissionOwnedByUser(SubmissionStatus.WRONG_ANSWER);

        mockMvc.perform(get("/api/view-submission").param("submissionId", submissionId)
                .header("Authorization", userToken))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.submissionId").value(submissionId))
            .andExpect(jsonPath("$.status").value("WRONG_ANSWER"))
            .andExpect(jsonPath("$.terminal").value(true))
            .andExpect(jsonPath("$.result.message").value("Wrong Answer"))
            .andExpect(jsonPath("$.judgeLogs").doesNotExist());

        mockMvc.perform(get("/api/view-submission").param("submissionId", submissionId)
                .header("Authorization", otherUserToken))
            .andExpect(status().isNotFound())
            .andExpect(jsonPath("$.message").value("Submission not found"));
        mockMvc.perform(get("/api/view-submission").param("submissionId", submissionId))
            .andExpect(status().isUnauthorized());
    }

    @Test
    @DisplayName("GET /api/submission-events is 401 without a token and 404 for another user's submission")
    void submissionEventsRequireOwnership() throws Exception {
        String submissionId = submissionOwnedByUser(SubmissionStatus.QUEUED);

        mockMvc.perform(get("/api/submission-events").param("submissionId", submissionId)
                .header("Accept", SSE_ACCEPT))
            .andExpect(status().isUnauthorized());
        mockMvc.perform(get("/api/submission-events").param("submissionId", submissionId)
                .header("Accept", SSE_ACCEPT)
                .header("Authorization", otherUserToken))
            .andExpect(status().isNotFound())
            .andExpect(jsonPath("$.message").value("Submission not found"));
    }

    @Test
    @DisplayName("the owner's stream for a judged submission sends the verdict snapshot and completes")
    void submissionEventsStreamTerminalSnapshot() throws Exception {
        String submissionId = submissionOwnedByUser(SubmissionStatus.ACCEPTED);

        MvcResult result = mockMvc.perform(get("/api/submission-events").param("submissionId", submissionId)
                .header("Accept", SSE_ACCEPT)
                .header("Authorization", userToken))
            .andExpect(request().asyncStarted())
            .andReturn();

        // The ASYNC dispatch that finishes the stream must not be rejected by the filter chain.
        mockMvc.perform(asyncDispatch(result))
            .andExpect(status().isOk())
            .andExpect(header().string("Content-Type", startsWith("text/event-stream")));

        String body = result.getResponse().getContentAsString();
        assertThat(body).contains("event:submission-status");
        assertThat(body).contains("\"status\":\"ACCEPTED\"");
        assertThat(body).doesNotContain("hidden-input-never-leaves");
    }

    @Test
    @DisplayName("an ADMIN gets the same 404 as anyone else for another user's submission (owner-only, as before)")
    void adminCannotReadOthersSubmissions() throws Exception {
        String submissionId = submissionOwnedByUser(SubmissionStatus.ACCEPTED);

        mockMvc.perform(get("/api/view-submission").param("submissionId", submissionId)
                .header("Authorization", adminToken))
            .andExpect(status().isNotFound())
            .andExpect(jsonPath("$.message").value("Submission not found"));
        mockMvc.perform(get("/api/submission-events").param("submissionId", submissionId)
                .header("Accept", SSE_ACCEPT)
                .header("Authorization", adminToken))
            .andExpect(status().isNotFound());
    }

    @Test
    @DisplayName("a missing, a foreign and a nonexistent id answer alike, so ids cannot be probed")
    void probingAnswersUniformly() throws Exception {
        String theirs = submissionOwnedByUser(SubmissionStatus.QUEUED);

        String foreign = mockMvc.perform(get("/api/view-submission").param("submissionId", theirs)
                .header("Authorization", otherUserToken))
            .andExpect(status().isNotFound()).andReturn().getResponse().getContentAsString();
        String missing = mockMvc.perform(get("/api/view-submission").param("submissionId", "does-not-exist")
                .header("Authorization", otherUserToken))
            .andExpect(status().isNotFound()).andReturn().getResponse().getContentAsString();
        assertThat(foreign).isEqualTo(missing);

        mockMvc.perform(get("/api/submission-events").header("Accept", SSE_ACCEPT)
                .header("Authorization", userToken))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.message").value("Missing submissionId"));
    }

    @Test
    @DisplayName("a token in the query string is not a credential: the stream still answers 401")
    void tokenInUrlIsIgnored() throws Exception {
        String submissionId = submissionOwnedByUser(SubmissionStatus.QUEUED);
        String bareToken = userToken.substring("Bearer ".length());

        mockMvc.perform(get("/api/submission-events").param("submissionId", submissionId)
                .param("token", bareToken).param("access_token", bareToken)
                .header("Accept", SSE_ACCEPT))
            .andExpect(status().isUnauthorized());
    }

    @Test
    @DisplayName("POST /api/submit-code answers 202 with a QUEUED status and Location, and leaves an outbox row")
    void submitAnswers202() throws Exception {
        ProblemEntity problem = problemRepository.save(ProblemEntity.builder().title("P").description("D").build());
        testCaseRepository.save(TestCaseEntity.builder()
            .problemId(problem.getId()).input("1").correctOutput("1").sample(true).build());

        MvcResult result = mockMvc.perform(post("/api/submit-code")
                .header("Authorization", userToken)
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"code\":\"int main(){}\",\"problemId\":\"" + problem.getId() + "\"}"))
            .andExpect(status().isAccepted())
            .andExpect(jsonPath("$.status").value("QUEUED"))
            .andExpect(jsonPath("$.terminal").value(false))
            .andExpect(jsonPath("$.result").doesNotExist())
            .andExpect(header().string("Location", startsWith("/api/view-submission?submissionId=")))
            .andReturn();

        String submissionId = com.jayway.jsonpath.JsonPath.read(result.getResponse().getContentAsString(), "$.submissionId");
        assertThat(submissionRepository.findById(submissionId)).get()
            .extracting(SubmissionEntity::getUserId).isEqualTo(userId);
        assertThat(outboxRepository.findById(submissionId)).isPresent();
    }

    @Test
    @DisplayName("source code containing NUL is rejected with a field error, and nothing is stored")
    void submitRejectsNul() throws Exception {
        ProblemEntity problem = problemRepository.save(ProblemEntity.builder().title("P").description("D").build());
        long before = submissionRepository.count();

        mockMvc.perform(post("/api/submit-code")
                .header("Authorization", userToken)
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"code\":\"int main(){}\\u0000\",\"problemId\":\"" + problem.getId() + "\"}"))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.errors.code").value("must not contain NUL characters"));
        assertThat(submissionRepository.count()).isEqualTo(before);
    }

    @Test
    @DisplayName("a submission judged before result details existed reads back with result null")
    void legacySubmissionHasNoResult() throws Exception {
        String submissionId = submissionOwnedByUser(SubmissionStatus.WRONG_ANSWER);
        SubmissionEntity legacy = submissionRepository.findById(submissionId).orElseThrow();
        legacy.setResultDetails(null);
        submissionRepository.save(legacy);

        mockMvc.perform(get("/api/view-submission").param("submissionId", submissionId)
                .header("Authorization", userToken))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.status").value("WRONG_ANSWER"))
            .andExpect(jsonPath("$.terminal").value(true))
            .andExpect(jsonPath("$.result").doesNotExist());
    }

    // ── public routes ────────────────────────────────────────────────────────

    @Test
    @DisplayName("GET /api/health is public")
    void healthIsPublic() throws Exception {
        mockMvc.perform(get("/api/health")).andExpect(status().isOk());
    }

    @Test
    @DisplayName("GET /api/leaderboard is public")
    void leaderboardIsPublic() throws Exception {
        mockMvc.perform(get("/api/leaderboard")).andExpect(status().isOk());
    }

    @Test
    @DisplayName("POST /api/signin is public and rejects bad credentials with 401")
    void signinIsPublicAndRejectsBadCredentials() throws Exception {
        mockMvc.perform(post("/api/signin")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"username\":\"nobody\",\"password\":\"wrong-password\"}"))
            .andExpect(status().isUnauthorized())
            .andExpect(jsonPath("$.message").value("Invalid username or password"));
    }

    @Test
    @DisplayName("sign-in and sign-up answer 429 with Retry-After once the caller is over the limit")
    void authEndpointsAreRateLimited() throws Exception {
        doReturn(RateLimitDecision.reject(42)).when(authRateLimiter).checkSignin(any(), any());
        doReturn(RateLimitDecision.reject(42)).when(authRateLimiter).checkSignup(any());

        mockMvc.perform(post("/api/signin")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"username\":\"nobody\",\"password\":\"wrong-password\"}"))
            .andExpect(status().isTooManyRequests())
            .andExpect(header().string("Retry-After", "42"))
            .andExpect(jsonPath("$.message").value("Too many attempts. Try again in 42 seconds."));
        mockMvc.perform(post("/api/signup")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"username\":\"flood\",\"name\":\"Flood\",\"password\":\"long-enough\"}"))
            .andExpect(status().isTooManyRequests());
    }
}
