package com.divzero.config;

public final class CacheNames {

    public static final String PROBLEM_LIST = "problemList";
    public static final String PROBLEM_DETAILS = "problemDetails";
    public static final String LEADERBOARD = "leaderboard";

    /** Suffix of the PROBLEM_DETAILS entry that holds only a problem's sample tests. */
    public static final String SAMPLES_ONLY = ":samples";

    private CacheNames() {
    }
}
