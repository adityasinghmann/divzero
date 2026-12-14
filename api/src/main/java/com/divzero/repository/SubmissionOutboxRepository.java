package com.divzero.repository;

import com.divzero.entity.SubmissionOutboxEntity;
import java.time.Instant;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface SubmissionOutboxRepository extends JpaRepository<SubmissionOutboxEntity, String> {

    /**
     * Claims up to {@code limit} due, unfinished rows for the calling transaction. SKIP LOCKED is
     * what makes concurrent relays (one per instance) safe: a row another relay is publishing is
     * skipped rather than waited for or sent twice, and its lock disappears with that relay's
     * transaction, so a relay that crashes mid-batch leaves its rows claimable again.
     * Must run inside a transaction; the locks are held until it ends.
     */
    @Query(value = """
        SELECT * FROM "SubmissionOutbox"
        WHERE "publishedAt" IS NULL
          AND "abandonedAt" IS NULL
          AND "nextAttemptAt" <= :now
        ORDER BY "nextAttemptAt"
        LIMIT :limit
        FOR UPDATE SKIP LOCKED
        """, nativeQuery = true)
    List<SubmissionOutboxEntity> claimDue(@Param("now") Instant now, @Param("limit") int limit);

    /** Deletes at most {@code limit} rows that were published or abandoned before {@code cutoff}. */
    @Modifying
    @Query(value = """
        DELETE FROM "SubmissionOutbox"
        WHERE "submissionId" IN (
            SELECT "submissionId" FROM "SubmissionOutbox"
            WHERE "publishedAt" < :cutoff OR "abandonedAt" < :cutoff
            LIMIT :limit
        )
        """, nativeQuery = true)
    int purgeFinishedBefore(@Param("cutoff") Instant cutoff, @Param("limit") int limit);

    @Query("select count(o) from SubmissionOutboxEntity o where o.publishedAt is null and o.abandonedAt is null")
    long countPending();
}
