package com.divzero.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.PostLoad;
import jakarta.persistence.PostPersist;
import jakarta.persistence.Table;
import jakarta.persistence.Transient;
import java.time.Instant;
import java.util.Map;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.hibernate.annotations.DynamicUpdate;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;
import org.springframework.data.domain.Persistable;

/**
 * A SubmissionCreated event waiting to be published (see V7__submission_outbox.sql). Written in
 * the same transaction as its submission and drained by SubmissionOutboxRelay.
 *
 * <p>Persistable because the id is the submission's, assigned rather than generated: without it
 * Spring Data would treat every new row as existing and merge it (a needless SELECT per insert).
 */
@Getter
@Setter
@NoArgsConstructor
@Entity
// Marking a row published must not rewrite its payload, which holds the whole source code.
@DynamicUpdate
@Table(name = "`SubmissionOutbox`")
public class SubmissionOutboxEntity implements Persistable<String> {

    @Id
    @Column(name = "`submissionId`", nullable = false)
    private String submissionId;

    /** The SubmissionCreatedEvent exactly as it will be sent; it carries the source code. */
    @JdbcTypeCode(SqlTypes.JSON)
    @Column(name = "`payload`", nullable = false, columnDefinition = "JSONB")
    private Map<String, Object> payload;

    @Column(name = "`createdAt`", nullable = false, columnDefinition = "TIMESTAMPTZ")
    private Instant createdAt;

    /** Failed publication attempts so far. */
    @Column(name = "`attempts`", nullable = false)
    private int attempts;

    @Column(name = "`nextAttemptAt`", nullable = false, columnDefinition = "TIMESTAMPTZ")
    private Instant nextAttemptAt;

    @Column(name = "`lastError`", columnDefinition = "TEXT")
    private String lastError;

    /** Set only once the broker has acknowledged the record. */
    @Column(name = "`publishedAt`", columnDefinition = "TIMESTAMPTZ")
    private Instant publishedAt;

    /** Set when the relay gave up; the submission was made INTERNAL_ERROR in the same transaction. */
    @Column(name = "`abandonedAt`", columnDefinition = "TIMESTAMPTZ")
    private Instant abandonedAt;

    @Transient
    private boolean isNew = true;

    public static SubmissionOutboxEntity pending(String submissionId, Map<String, Object> payload, Instant now) {
        SubmissionOutboxEntity entity = new SubmissionOutboxEntity();
        entity.submissionId = submissionId;
        entity.payload = payload;
        entity.createdAt = now;
        entity.nextAttemptAt = now;
        return entity;
    }

    @Override
    public String getId() {
        return submissionId;
    }

    @Override
    public boolean isNew() {
        return isNew;
    }

    @PostLoad
    @PostPersist
    void markNotNew() {
        isNew = false;
    }
}
