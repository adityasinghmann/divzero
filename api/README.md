# DIV/ZERO API

Spring Boot 3.3 backend for DIV/ZERO.

## Requirements

- Java 17
- Maven 3.9+
- PostgreSQL, Kafka, Redis
- Docker, used by the judge sandbox **and** by the Testcontainers-based tests

## Run Locally

`JWT_SECRET` is mandatory - see [Environment variables](#environment-variables).

```bash
JWT_SECRET=replace-with-a-random-32-plus-char-value mvn spring-boot:run
```

The API runs on `http://localhost:3000`. Flyway applies migrations at startup;
`spring.jpa.hibernate.ddl-auto` is `validate`, so every entity field must have a matching
column or the application will not start.

## Docker Compose

From the repository root:

```bash
docker compose up --build
```

Compose starts PostgreSQL, Kafka, Redis, the public API, a separate judge worker and the client.
Only the judge container mounts the host Docker socket (to run `docker run` for C++ submissions);
the public API runs with `JUDGE_WORKER_ENABLED=false` and has no socket.

## Endpoints

**16 routes.** Auth is a JWT in the `Authorization` header; a `Bearer ` prefix is accepted but
not required. "Public" means the route is in the `permitAll` list in `SecurityConfig`; "User"
means any authenticated caller; "Admin" is enforced by `@PreAuthorize("hasRole('ADMIN')")`.

| Method | Route | Auth | Description |
| --- | --- | --- | --- |
| POST | `/api/signup` | Public | Register. 201 on success, 409 if the username is taken |
| POST | `/api/signin` | Public | Log in. 200 with a JWT, 401 on bad credentials |
| GET | `/api/health` | Public | Health check |
| GET | `/api/leaderboard` | Public | Global ranking, top 100 |
| GET | `/api/view-leaderboard` | User | Same handler as `/api/leaderboard`, but this path is not in the public list |
| GET | `/api/view-problems` | User | List all problems |
| GET | `/api/view-problem?problemId=` | User | One problem plus its test cases (samples only unless admin) |
| GET | `/api/view-tests?problemId=` | User | Test cases for a problem (samples only unless admin) |
| POST | `/api/submit-code` | User | Queue C++ for judging. 202 with the queued status as soon as the submission and its outbox event are committed (Kafka is not on the request path), 400 for invalid code (including NUL characters), 429 if rate-limited |
| GET | `/api/view-submission?submissionId=` | User | Persisted status of one of the caller's submissions; 404 for anyone else's |
| GET | `/api/submission-events?submissionId=` | User | SSE stream of the caller's submission status (`submission-status` events); 404 for anyone else's, 429 past the per-user stream cap |
| GET | `/api/view-submissions?problemId=` | User | The caller's own submissions |
| POST | `/api/create-problem` | Admin | Create a problem |
| POST | `/api/create-test` | Admin | Add a test case |
| GET | `/api/view-users` | Admin | List users |
| GET | `/api/me` | User | The caller's own profile and role |

`POST /api/submit-code` accepts only `code` and `problemId`; the owner is the authenticated
principal. `GET /api/view-submissions` ignores any `userId` parameter and always scopes results
to the caller. The submission status and event endpoints are owner-only; the lifecycle, payload
schema and reconnect behaviour are documented in the
[root README](../README.md#submission-lifecycle-and-live-updates).

### Status codes

| Situation | Status |
| --- | --- |
| Unauthenticated request to a protected route | 401, JSON body |
| Authenticated but lacking `ROLE_ADMIN` | 403, JSON body |
| Bean-validation failure | 400 with per-field messages under `errors` |
| Signup with a taken username | 409 |
| Signup with a username outside 3-32 of `[A-Za-z0-9_.-]`, or a password outside 8-72 characters | 400 with per-field messages |
| Wrong HTTP method / non-JSON body | 405 / 415, JSON body (never a 500) |
| Submission to an unknown problem / a problem with no test cases | 404 / 409 |
| Test case for an unknown problem | 404 |
| Signin with an unknown username or a wrong password | 401, identical body for both (no username enumeration) |
| Submission, sign-in or sign-up rate limit exceeded | 429 with a `Retry-After` header |
| Kafka unavailable on submit | Still 202: the event waits in the outbox and is retried; after `OUTBOX_MAX_ATTEMPTS` failures the submission becomes `INTERNAL_ERROR` |
| Status or events for another user's / an unknown submission | 404, identical for both |
| More than `SSE_MAX_STREAMS_PER_USER` open event streams | 429 |

No response body ever contains a raw exception string.

## Environment variables

All 56 variables read by `src/main/resources/application.yml`, with their defaults.

### Server, datastores

| Variable | Default |
| --- | --- |
| `PORT` | `3000` |
| `DATABASE_URL` | `jdbc:postgresql://localhost:5432/divzero` |
| `DATABASE_USERNAME` | `postgres` |
| `DATABASE_PASSWORD` | `postgres` |
| `REDIS_HOST` | `localhost` |
| `REDIS_PORT` | `6379` |
| `REDIS_PASSWORD` | *(empty)* |
| `REDIS_TIMEOUT_MS` | `2000` |
| `KAFKA_BOOTSTRAP_SERVERS` | `localhost:9092` |

### Auth

| Variable | Default |
| --- | --- |
| `JWT_SECRET` | **none - required.** Startup fails if unset or shorter than 32 characters |
| `JWT_EXPIRATION_MS` | `604800000` (7 days) |
| `FRONTEND_URL` | `http://localhost:5173` - comma-separated list of allowed CORS origins |

### Judge sandbox

| Variable | Default |
| --- | --- |
| `DOCKER_COMMAND` | `docker` |
| `JUDGE_WORKER_ENABLED` | `true` - set `false` on API instances that must not run submissions or touch Docker |
| `JUDGE_DOCKER_IMAGE` | `frolvlad/alpine-gxx` |
| `JUDGE_JAVA_IMAGE` | `eclipse-temurin:21-jdk-alpine` |
| `JUDGE_PYTHON_IMAGE` | `python:3.13-alpine` |
| `JUDGE_JAVA_TIME_FACTOR` | `2` |
| `JUDGE_PYTHON_TIME_FACTOR` | `3` |
| `JUDGE_JAVA_MEMORY_OVERHEAD_MB` | `128` |
| `JUDGE_WORKSPACE_ROOT` | *(empty - uses the system temp directory)* |
| `JUDGE_MEMORY` | `256m` - compile-time budget, and the fallback execution limit |
| `JUDGE_CPUS` | `0.5` - CPU quota of the submitted program |
| `JUDGE_COMPILE_CPUS` | `1.0` - CPU quota of the compiler (compile time is not scored) |
| `JUDGE_CONCURRENCY` | `1` - submissions judged in parallel; more than `KAFKA_TOPIC_PARTITIONS` has no effect |
| `JUDGE_MAX_POLL_INTERVAL_MS` | `900000` - longest a single judgement may take before Kafka gives it to another worker; must exceed the compile timeout plus every test's limit |
| `JUDGE_EXECUTION_TIMEOUT_MS` | `10000` - fallback only; the problem's `timeLimitMs` wins |
| `JUDGE_COMPILE_TIMEOUT_MS` | `30000` |
| `JUDGE_OUTPUT_LIMIT_BYTES` | `1048576` - a program that prints more is stopped with a Runtime Error |
| `JUDGE_VOLUME_LABEL` | *(empty)* - appended to the `/code` bind mount, e.g. `z` for SELinux |
| `JUDGE_PIDS_LIMIT` | `64` |
| `JUDGE_READ_ONLY_ROOTFS` | `true` |
| `JUDGE_RUN_AS_USER` | `65534:65534` |
| `JUDGE_TMPFS_SIZE_BYTES` | `67108864` (64 MB) |

### Kafka

| Variable | Default |
| --- | --- |
| `KAFKA_JUDGE_GROUP_ID` | `divzero-judge-workers` |
| `KAFKA_COMPLETION_GROUP_ID` | `divzero-submission-completion` - a random UUID is appended per instance |
| `KAFKA_DLT_GROUP_ID` | `divzero-dead-letter-handler` |
| `KAFKA_RETRY_MAX_ATTEMPTS` | `3` |
| `KAFKA_RETRY_BACKOFF_MS` | `2000` |
| `KAFKA_PUBLISH_TIMEOUT_MS` | `10000` - how long the outbox relay (and the judge) wait for the broker to acknowledge one record; a timeout counts as a failed attempt |
| `KAFKA_TOPIC_PARTITIONS` | `3` |
| `KAFKA_TOPIC_REPLICAS` | `1` |
| `KAFKA_TOPIC_SUBMISSION_CREATED` | `divzero.submission.created` |
| `KAFKA_TOPIC_SUBMISSION_COMPLETED` | `divzero.submission.completed` |
| `KAFKA_TOPIC_SUBMISSION_CREATED_DLT` | `divzero.submission.created.DLT` |
| `KAFKA_TOPIC_SUBMISSION_COMPLETED_DLT` | `divzero.submission.completed.DLT` |

### Server-sent events

| Variable | Default |
| --- | --- |
| `SSE_EMITTER_TIMEOUT_MS` | `300000` - lifetime of one stream; the client reconciles and reconnects after it |
| `SSE_HEARTBEAT_INTERVAL_MS` | `15000` - heartbeat comment and database reconciliation for open streams; keep it below any proxy idle timeout |
| `SSE_MAX_STREAMS_PER_USER` | `10` - concurrent streams per user per instance |

### Submission outbox

| Variable | Default and meaning |
| --- | --- |
| `OUTBOX_RELAY_ENABLED` | `true` - whether this process publishes the outbox; any number may, at least one must |
| `OUTBOX_POLL_INTERVAL_MS` | `1000` - pause between passes (a commit wakes the relay sooner) |
| `OUTBOX_BATCH_SIZE` | `200` - rows claimed and sent per pass |
| `OUTBOX_MAX_ATTEMPTS` | `10` - failed attempts before the submission is made `INTERNAL_ERROR` |
| `OUTBOX_INITIAL_BACKOFF_MS` / `OUTBOX_MAX_BACKOFF_MS` | `1000` / `60000` - retry backoff, doubling per failure |
| `OUTBOX_RETENTION_MS` | `86400000` - how long published and abandoned rows (which hold source code) are kept |

### Rate limiting and caching

| Variable | Default |
| --- | --- |
| `RATE_LIMIT_SUBMISSIONS_PER_WINDOW` | `10` |
| `RATE_LIMIT_MAX_ACTIVE_SUBMISSIONS` | `3` - submissions one user may have waiting or running at once |
| `RATE_LIMIT_WINDOW_SECONDS` | `60` |
| `RATE_LIMIT_SIGNINS_PER_ACCOUNT` | `10` - sign-in attempts per window for one username from one address |
| `RATE_LIMIT_SIGNINS_PER_ADDRESS` | `100` - sign-in attempts per window from one address (a campus may share one) |
| `RATE_LIMIT_SIGNUPS_PER_ADDRESS` | `30` - new accounts per window from one address |
| `CACHE_PROBLEM_LIST_TTL_SECONDS` | `300` |
| `CACHE_PROBLEM_DETAILS_TTL_SECONDS` | `300` |
| `CACHE_LEADERBOARD_TTL_SECONDS` | `120` |

## Migrations

Flyway, in `src/main/resources/db/migration`. Applied migrations are immutable - add a new
versioned file rather than editing one.

| Version | Contents |
| --- | --- |
| `V1__init_schema.sql` | `User`, `Problem`, `Submission`, `Test` and the `Roles` enum |
| `V2__submission_lifecycle_metadata.sql` | Submission status, timings, language, judge logs |
| `V3__submission_indexes.sql` | Indexes for submission history and the leaderboard aggregate |
| `V4__problem_limits.sql` | Per-problem `timeLimitMs`, `memoryLimitMb`, `difficulty` |
| `V5__test_sample_flag.sql` | `Test.isSample`; only sample tests are shown to non-admins |
| `V6__submission_result_details.sql` | `Submission.resultDetails` (JSONB): the sanitised client result, so a client that connects after the verdict still gets its details |
| `V7__submission_outbox.sql` | `SubmissionOutbox`: events written with their submission and published by the relay |
| `V8__test_problem_index.sql` | Index on `Test.problemId`, used by every submit, judgement and problem page |
| `V9__problem_topics.sql` | `Problem.topic`, `pattern` and `position`: grouping and order of the problem list |

`src/main/resources/db/problems/R__dsa_problem_bank.sql` is the built-in problem bank. It is
repeatable: Flyway loads it on the first start and again whenever it changes. It is generated by
`problem-bank/build.py` in the repository root - do not edit it by hand. Set
`FLYWAY_LOCATIONS=classpath:db/migration` on a new database to start without it.

Column names are quoted camelCase (`"userId"`, `"problemId"`, `"executionTimeMs"`) and must be
matched exactly in `@Column(name = "\`...\`")`, or `ddl-auto: validate` fails at startup.

## Tests

```bash
mvn test
```

| Suite | Type | Covers |
| --- | --- | --- |
| `VerdictServiceTest` | Plain JUnit | Compilation error, wrong answer on the second of three tests, TLE, runtime error, all-passing, and output normalisation |
| `RateLimiterTest` | Plain JUnit + Mockito | Password guessing per account and per address, sign-up floods, submissions waiting at once, and Redis being down |
| `JwtServiceTest` | Plain JUnit | Token round-trip, foreign secret, expiry, tampering, every `extractToken` header shape |
| `SubmissionRepositoryTest` | `@DataJpaTest` + Postgres Testcontainer | The distinct-problem scoring rule and the best-run-per-problem tiebreaker |
| `SubmissionPipelineIntegrationTest` | `@SpringBootTest` + Postgres and Kafka Testcontainers | Submit through the outbox relay to a verdict with `JudgeService` mocked; a send reported failed that was delivered (retried, duplicate skipped, judged once); an abandoned row whose event arrives late (never judged); duplicate and contradictory completions; a lost completion notification (verdict still persisted, delivered by SSE reconciliation) |
| `JudgeSandboxIntegrationTest` | Plain JUnit against real Docker and g++ | Every verdict; hostile programs (fork bomb, output flood, background daemons, symlink planting, network, killing or impersonating the supervisor); concurrent attempts at one submission; Docker failures are never a verdict |
| `JudgeBacklogIntegrationTest` | `@SpringBootTest` + Postgres and Kafka Testcontainers | A backlog longer than `max.poll.interval.ms` is judged exactly once per submission with two threads; a Docker failure is retried, then dead-lettered |
| `SubmissionStatusRaceIntegrationTest` | `@SpringBootTest` + Postgres Testcontainer | Each interleaving of a failure verdict against the judge's `markRunning` and of concurrent completions, under real row locks; SSE notification only after commit (never for a rollback); NUL in program output |
| `SecurityRulesTest` | `@SpringBootTest` + MockMvc | 401 unauthenticated, 403 for a USER token on admin routes, public routes, owner-only submission status and events, the SSE async dispatch |
| `SubmissionServiceImplTest` | Plain JUnit + Mockito | 202 without waiting or Kafka, row and outbox event in one transaction, 401/404/409/429 paths, state transitions, first verdict wins, non-terminal completions ignored, NUL sanitising, owner-only status without judge logs |
| `SubmissionStatusStreamServiceTest` | Plain JUnit + Mockito | Owner-only subscribe, snapshot, the connect race, forward-only ordering under concurrency, multi-tab fan-out, cleanup on completion/timeout/error/disconnect, heartbeat reconciliation, per-user cap |
| `CompletionGroupIdEnvironmentPostProcessorTest` | Plain JUnit | Distinct completion consumer groups per instance, which SSE fan-out across instances relies on |
| `SubmissionOutboxIntegrationTest` | `@SpringBootTest` + Postgres Testcontainer, publisher mocked | Atomic row + outbox write, recovery after a crash before publishing, retry with backoff, abandonment, four concurrent relays sending each row exactly once (`SKIP LOCKED`), a crashed relay releasing its claim, retention purge |
| `AuthServiceImplTest` | Plain JUnit + Mockito | The user resolved by the JWT filter is reused only for the very same token |
| `SubmissionOutboxRelayTest`, `SubmissionOutboxTest` | Plain JUnit + Mockito | Relay ordering, partial failure within a batch, single-row probing during an outage, backoff cap, abandonment, bounded error text; payload round trip |
| `MultiInstanceSseIntegrationTest` | Three full API instances (real HTTP) + Postgres and Kafka Testcontainers | The instance holding a client's SSE stream delivers a verdict produced elsewhere, both consumer groups receive the event, idempotent application across instances, an instance that missed the event reconciles, reconnecting to another instance after the verdict |
| `FlywayMigrationIntegrationTest` | Flyway + JDBC on Postgres | V6 to V9 applied on top of existing rows; old submissions keep `resultDetails` NULL; re-running is a no-op; the problem bank loads, and reloads over existing submissions |
| `SubmissionStatusTest` | Plain JUnit | The full transition table |

Postgres uses `@ServiceConnection`. Kafka does not: Spring Boot 3.3 only ships connection-details
factories for the older Confluent-based `KafkaContainer`, and support for
`org.testcontainers.kafka.KafkaContainer` arrives in Boot 3.4, so the pipeline test registers
`spring.kafka.bootstrap-servers` through `@DynamicPropertySource` in order to keep using
`apache/kafka:3.7.0` - the same broker image compose runs.

**Docker API version.** The surefire configuration pins `api.version` to `1.41`. docker-java,
which Testcontainers uses internally, otherwise talks to the daemon at API v1.32, and Docker
Engine 29 rejects anything below v1.40 - `/v1.32/info` answers 400 and Testcontainers reports
"Could not find a valid Docker environment" even though Docker is running. Override with
`-Ddocker.api.version=` if a daemon needs something else.
