package com.divzero.repository;

import com.divzero.entity.SubmissionEntity;
import com.divzero.entity.SubmissionStatus;
import jakarta.persistence.LockModeType;
import java.time.LocalDateTime;
import java.util.Collection;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface SubmissionRepository extends JpaRepository<SubmissionEntity, String> {

    /** The latest attempts only: a history has no upper bound, and nobody reads past these. */
    List<SubmissionSummary> findTop100ByProblemIdAndUserIdOrderByTimeDesc(String problemId, String userId);

    /**
     * SELECT ... FOR UPDATE. Every status transition reads through this, so "is it terminal yet?"
     * and the write that follows happen under one row lock and cannot interleave with another
     * transition (judge markRunning, a completion on another instance, a failed publish). Must be
     * called inside a transaction; the lock is held until it commits.
     */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select s from SubmissionEntity s where s.id = :id")
    Optional<SubmissionEntity> findByIdForUpdate(@Param("id") String id);

    /** How many of a user's submissions are still waiting or running. */
    long countByUserIdAndStatusInAndTimeAfter(String userId, Collection<SubmissionStatus> statuses, LocalDateTime since);

    boolean existsByUserIdAndProblemIdAndStatus(String userId, String problemId, SubmissionStatus status);

    /**
     * Ranking is by distinct problems solved, so re-solving a problem cannot inflate the score.
     * The tiebreaker sums the single best (minimum) accepted run time per problem for the same
     * reason: repeated accepted attempts must neither inflate nor deflate it.
     *
     * <p>The top 100 only. Returning every account made this public response grow with sign-ups.
     */
    @Query(value = """
        WITH "bestPerProblem" AS (
            SELECT
                s."userId" AS "userId",
                s."problemId" AS "problemId",
                MIN(s."executionTimeMs") AS "bestExecutionTimeMs"
            FROM "Submission" s
            WHERE s."status" = 'ACCEPTED'
            GROUP BY s."userId", s."problemId"
        ),
        "solved" AS (
            SELECT
                b."userId" AS "userId",
                COUNT(*) AS "problemsSolved",
                COALESCE(SUM(b."bestExecutionTimeMs"), 0) AS "totalExecutionTimeMs"
            FROM "bestPerProblem" b
            GROUP BY b."userId"
        ),
        "attempts" AS (
            SELECT
                s."userId" AS "userId",
                COUNT(*) AS "totalSubmissions"
            FROM "Submission" s
            GROUP BY s."userId"
        )
        SELECT
            u."id" AS "userId",
            u."name" AS "name",
            u."username" AS "username",
            COALESCE(sv."problemsSolved", 0) AS "problemsSolved",
            COALESCE(a."totalSubmissions", 0) AS "totalSubmissions",
            COALESCE(sv."totalExecutionTimeMs", 0) AS "totalExecutionTimeMs"
        FROM "User" u
        LEFT JOIN "solved" sv ON sv."userId" = u."id"
        LEFT JOIN "attempts" a ON a."userId" = u."id"
        ORDER BY
            "problemsSolved" DESC,
            "totalExecutionTimeMs" ASC,
            "totalSubmissions" ASC,
            u."username" ASC
        LIMIT 100
        """, nativeQuery = true)
    List<LeaderboardRow> findLeaderboard();
}
