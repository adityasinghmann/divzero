package com.divzero.service;

import com.divzero.dto.CompileResult;
import com.divzero.dto.JudgeWorkspace;

public interface CompilerService {

    CompileResult compile(JudgeWorkspace workspace) throws InterruptedException;
}
