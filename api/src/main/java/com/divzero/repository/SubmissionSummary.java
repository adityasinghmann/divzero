package com.divzero.repository;

import java.time.LocalDateTime;

/** The columns a history list shows. The code and judge logs, up to 160 KB a row, stay in the database. */
public record SubmissionSummary(String id, String verdict, String language, LocalDateTime time) {
}
