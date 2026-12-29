package com.divzero.repository;

import static org.assertj.core.api.Assertions.assertThat;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Arrays;
import java.util.List;
import org.flywaydb.core.Flyway;
import org.flywaydb.core.api.MigrationInfo;
import org.flywaydb.core.api.MigrationState;
import org.flywaydb.core.api.MigrationVersion;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

/**
 * Upgrading a database that already holds data, rather than migrating an empty one: rows written
 * before V6 (resultDetails) and V7 (the outbox) must survive both unchanged and stay readable.
 * Plain Flyway and JDBC against the PostgreSQL version the stack runs; no Spring context.
 */
@Testcontainers
class FlywayMigrationIntegrationTest {

    @Container
    static final PostgreSQLContainer POSTGRES = new PostgreSQLContainer("postgres:16-alpine");

    private Flyway flyway(String target) {
        return Flyway.configure()
            .dataSource(POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword())
            .locations("classpath:db/migration")
            .target(MigrationVersion.fromVersion(target))
            .load();
    }

    private Connection connect() throws SQLException {
        return DriverManager.getConnection(POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword());
    }

    @Test
    @DisplayName("V6 to V10 apply on top of existing data, leaving old submissions intact with no result details")
    void upgradesAPopulatedDatabase() throws SQLException {
        // Another test may have brought the shared database to the newest version already.
        try (Connection connection = connect(); Statement sql = connection.createStatement()) {
            sql.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public");
        }
        flyway("5").migrate();
        try (Connection connection = connect(); Statement sql = connection.createStatement()) {
            sql.executeUpdate("INSERT INTO \"User\" (\"id\", \"name\", \"username\", \"password\") VALUES ('u1', 'Old', 'old', 'x')");
            // From before usernames ignored capitals; V10 has to live with such a pair.
            sql.executeUpdate("INSERT INTO \"User\" (\"id\", \"name\", \"username\", \"password\") VALUES ('u2', 'Old 2', 'OLD', 'x')");
            sql.executeUpdate("INSERT INTO \"Problem\" (\"id\", \"title\", \"description\") VALUES ('p1', 'T', 'D')");
            sql.executeUpdate("""
                INSERT INTO "Submission" ("id", "userId", "problemId", "verdict", "status", "judgeLogs")
                VALUES ('old-accepted', 'u1', 'p1', 'Accepted', 'ACCEPTED', 'hidden logs'),
                       ('old-queued', 'u1', 'p1', 'Queued', 'QUEUED', '')
                """);
        }

        flyway("latest").migrate();

        List<MigrationInfo> applied = Arrays.asList(flyway("latest").info().applied());
        assertThat(applied).extracting(info -> info.getVersion().getVersion())
            .containsExactly("1", "2", "3", "4", "5", "6", "7", "8", "9", "10");
        assertThat(applied).allSatisfy(info -> assertThat(info.getState()).isEqualTo(MigrationState.SUCCESS));

        try (Connection connection = connect(); Statement sql = connection.createStatement()) {
            try (ResultSet rows = sql.executeQuery(
                "SELECT \"id\", \"status\", \"verdict\", \"judgeLogs\", \"resultDetails\" FROM \"Submission\" ORDER BY \"id\"")) {
                assertThat(rows.next()).isTrue();
                assertThat(rows.getString("id")).isEqualTo("old-accepted");
                assertThat(rows.getString("status")).isEqualTo("ACCEPTED");
                assertThat(rows.getString("judgeLogs")).isEqualTo("hidden logs");
                assertThat(rows.getString("resultDetails")).isNull();
                assertThat(rows.next()).isTrue();
                assertThat(rows.getString("id")).isEqualTo("old-queued");
                assertThat(rows.getString("resultDetails")).isNull();
                assertThat(rows.next()).isFalse();
            }
            // Pre-existing submissions get no outbox rows; the relay never re-sends history.
            try (ResultSet count = sql.executeQuery("SELECT count(*) FROM \"SubmissionOutbox\"")) {
                count.next();
                assertThat(count.getLong(1)).isZero();
            }
            try (ResultSet type = sql.executeQuery("""
                SELECT data_type FROM information_schema.columns
                WHERE table_name = 'Submission' AND column_name = 'resultDetails'
                """)) {
                type.next();
                assertThat(type.getString(1)).isEqualTo("jsonb");
            }
        }
    }

    @Test
    @DisplayName("the problem bank loads, every problem is grouped and has samples and hidden tests, and it reloads")
    void loadsTheProblemBank() throws SQLException {
        Flyway withBank = Flyway.configure()
            .dataSource(POSTGRES.getJdbcUrl(), POSTGRES.getUsername(), POSTGRES.getPassword())
            .locations("classpath:db/migration", "classpath:db/problems")
            .defaultSchema("bank")
            .load();
        withBank.migrate();

        try (Connection connection = connect(); Statement sql = connection.createStatement()) {
            sql.execute("SET search_path TO bank");
            try (ResultSet row = sql.executeQuery("""
                SELECT count(*),
                       count(*) FILTER (WHERE "topic" IS NULL OR "pattern" IS NULL OR "position" IS NULL),
                       count(*) FILTER (WHERE NOT EXISTS (
                           SELECT 1 FROM "Test" t WHERE t."problemId" = p."id" AND t."isSample")),
                       count(*) FILTER (WHERE NOT EXISTS (
                           SELECT 1 FROM "Test" t WHERE t."problemId" = p."id" AND NOT t."isSample"))
                FROM "Problem" p
                """)) {
                row.next();
                assertThat(row.getInt(1)).isGreaterThanOrEqualTo(180);
                assertThat(row.getInt(2)).isZero();
                assertThat(row.getInt(3)).isZero();
                assertThat(row.getInt(4)).isZero();
            }

            // A changed bank is loaded again over a problem that already has submissions.
            sql.executeUpdate("INSERT INTO \"User\" (\"id\", \"name\", \"username\", \"password\") VALUES ('u1', 'A', 'a', 'x')");
            sql.executeUpdate("""
                INSERT INTO "Submission" ("id", "userId", "problemId", "verdict", "status")
                VALUES ('s1', 'u1', 'dsa-two-sum', 'Accepted', 'ACCEPTED')
                """);
            sql.executeUpdate("UPDATE \"Problem\" SET \"title\" = 'Old title' WHERE \"id\" = 'dsa-two-sum'");
            sql.executeUpdate("UPDATE \"flyway_schema_history\" SET \"checksum\" = 1 WHERE \"version\" IS NULL AND \"type\" = 'SQL'");
            assertThat(withBank.migrate().migrationsExecuted).isEqualTo(1);
            try (ResultSet row = sql.executeQuery("""
                SELECT p."title", count(*) FROM "Problem" p JOIN "Submission" s ON s."problemId" = p."id" GROUP BY 1
                """)) {
                row.next();
                assertThat(row.getString(1)).isEqualTo("Two Sum");
                assertThat(row.getLong(2)).isEqualTo(1);
            }
        }
    }

    @Test
    @DisplayName("re-running the migrations is a no-op: nothing pending, nothing failed, checksums valid")
    void migrationsAreStable() {
        flyway("latest").migrate();

        assertThat(flyway("latest").migrate().migrationsExecuted).isZero();
        assertThat(flyway("latest").validateWithResult().validationSuccessful).isTrue();
        assertThat(flyway("latest").info().pending()).isEmpty();
    }
}
