package com.divzero.entity;

public enum SubmissionStatus {
    QUEUED("Queued"),
    RUNNING("Running"),
    ACCEPTED("Accepted"),
    WRONG_ANSWER("Wrong Answer"),
    COMPILATION_ERROR("Compilation Error"),
    RUNTIME_ERROR("Runtime Error"),
    TIME_LIMIT_EXCEEDED("Time Limit Exceeded"),
    MEMORY_LIMIT_EXCEEDED("Memory Limit Exceeded"),
    OUTPUT_LIMIT_EXCEEDED("Output Limit Exceeded"),
    INTERNAL_ERROR("Internal Error");

    private final String displayVerdict;

    SubmissionStatus(String displayVerdict) {
        this.displayVerdict = displayVerdict;
    }

    public String displayVerdict() {
        return displayVerdict;
    }

    public boolean terminal() {
        return switch (this) {
            case ACCEPTED,
                 WRONG_ANSWER,
                 COMPILATION_ERROR,
                 RUNTIME_ERROR,
                 TIME_LIMIT_EXCEEDED,
                 MEMORY_LIMIT_EXCEEDED,
                 OUTPUT_LIMIT_EXCEEDED,
                 INTERNAL_ERROR -> true;
            case QUEUED, RUNNING -> false;
        };
    }

    /**
     * The only legal moves are QUEUED to RUNNING, QUEUED or RUNNING to any terminal status, and
     * RUNNING to RUNNING (a judge re-running a submission whose event was redelivered after a
     * crash or a rebalance). A terminal status is final: the first verdict to commit wins, and
     * neither a late verdict nor a late RUNNING may replace it. Nothing ever moves back to QUEUED.
     */
    public boolean canTransitionTo(SubmissionStatus next) {
        if (next == null || terminal()) {
            return false;
        }
        return next == RUNNING || next.terminal();
    }
}
