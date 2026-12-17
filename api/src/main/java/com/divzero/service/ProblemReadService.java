package com.divzero.service;

import com.divzero.dto.ProblemDetailsResponse;
import com.divzero.dto.ProblemResponse;
import java.util.List;

public interface ProblemReadService {

    List<ProblemResponse> getProblemList();

    /** With every test, hidden ones included: for admins only. */
    ProblemDetailsResponse getProblemDetails(String problemId);

    /**
     * With the sample tests only. Cached on its own: hidden tests can be large, and reading them
     * from the cache on every page view only to drop them cost more than the query it saved.
     */
    ProblemDetailsResponse getPublicProblemDetails(String problemId);
}
