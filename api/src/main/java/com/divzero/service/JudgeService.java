package com.divzero.service;

import com.divzero.dto.JudgeResult;
import com.divzero.dto.JudgeWorkspace;
import com.divzero.entity.Language;
import com.divzero.event.SubmissionCreatedEvent;
import java.io.IOException;
import java.nio.file.Path;

public interface JudgeService {

    JudgeResult judge(SubmissionCreatedEvent event);

    JudgeWorkspace createWorkspace(String submissionId, Language language) throws IOException;

    void cleanupWorkspace(Path workDir);
}
