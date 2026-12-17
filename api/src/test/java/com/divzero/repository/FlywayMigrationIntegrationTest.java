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
import org.testcontainers.containers.PostgreSQLContainer;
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
    static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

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
    @DisplayName("V6 to V8 apply on top of existing data, leaving old submissions intact with no result details")
    void upgradesAPopulatedDatabase() throws SQLException {
        flyway("5").migrate();
        try (Connection connection = connect(); Statement sql = connection.createStatement()) {
            sql.executeUpdate("INSERT INTO \"User\" (\"id\", \"name\", \"username\", \"password\") VALUES ('u1', 'Old', 'old', 'x')");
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
            .containsExactly("1", "2", "3", "4", "5", "6", "7", "8");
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
    @DisplayName("re-running the migrations is a no-op: nothing pending, nothing failed, checksums valid")
    void migrationsAreStable() {
        flyway("latest").migrate();

        assertThat(flyway("latest").migrate().migrationsExecuted).isZero();
        assertThat(flyway("latest").validateWithResult().validationSuccessful).isTrue();
        assertThat(flyway("latest").info().pending()).isEmpty();
    }
}
