import { describe, expect, it } from 'vitest';
import type { SubmissionResult, SubmissionStatus, SubmissionStatusView } from './submissions';
import { verdictFromStatus } from './verdict';

function terminal(status: SubmissionStatus, verdict: string, result: SubmissionResult | null): SubmissionStatusView {
  return {
    submissionId: 's1',
    problemId: 'p1',
    language: 'cpp',
    status,
    verdict,
    terminal: true,
    compileTimeMs: 10,
    executionTimeMs: 20,
    memoryUsageKb: 1024,
    submittedAt: null,
    result,
  };
}

describe('verdictFromStatus', () => {
  it('maps Accepted', () => {
    expect(verdictFromStatus(terminal('ACCEPTED', 'Accepted', { message: 'Accepted' }))).toEqual({ status: 'accepted' });
  });

  it('shows the sample test that failed with its input and outputs', () => {
    const view = terminal('WRONG_ANSWER', 'Wrong Answer', {
      message: 'Failed on test t1 (Wrong Answer)',
      input: '1 2',
      correctOutput: '3',
      userOutput: '4',
    });
    expect(verdictFromStatus(view)).toEqual({
      status: 'wrong_answer',
      testId: 't1',
      io: { input: '1 2', expected: '3', got: '4' },
    });
  });

  it('shows no data for a failed hidden test', () => {
    const view = terminal('WRONG_ANSWER', 'Wrong Answer', { message: 'Failed on test t9 (Wrong Answer)' });
    expect(verdictFromStatus(view)).toEqual({ status: 'wrong_answer', testId: 't9', io: null });
  });

  it('keeps compiler output, runtime stderr and the failing test id', () => {
    expect(verdictFromStatus(terminal('COMPILATION_ERROR', 'Compilation Error', {
      message: 'Compilation Error', errorDetails: 'main.cpp:1: error',
    }))).toEqual({ status: 'compile_error', details: 'main.cpp:1: error' });

    expect(verdictFromStatus(terminal('RUNTIME_ERROR', 'Runtime Error', {
      message: 'Runtime Error on test t2', stderr: 'segfault', exitCode: 139,
    }))).toEqual({ status: 'runtime_error', testId: 't2', stderr: 'segfault' });

    expect(verdictFromStatus(terminal('TIME_LIMIT_EXCEEDED', 'Time Limit Exceeded', {
      message: 'Time Limit Exceeded on test t3',
    }))).toEqual({ status: 'time_limit', testId: 't3' });

    expect(verdictFromStatus(terminal('MEMORY_LIMIT_EXCEEDED', 'Memory Limit Exceeded', {
      message: 'Memory Limit Exceeded on test t4',
    }))).toEqual({ status: 'memory_limit', testId: 't4' });

    expect(verdictFromStatus(terminal('OUTPUT_LIMIT_EXCEEDED', 'Output Limit Exceeded', {
      message: 'Output Limit Exceeded on test t5',
    }))).toEqual({ status: 'output_limit', testId: 't5' });
  });

  it('reports an internal error as an error, never as success', () => {
    expect(verdictFromStatus(terminal('INTERNAL_ERROR', 'Internal Error', { message: 'Error while submitting code' })))
      .toEqual({ status: 'error', message: 'Error while submitting code' });
  });

  it('falls back to the bare verdict when no details were stored', () => {
    expect(verdictFromStatus(terminal('WRONG_ANSWER', 'Wrong Answer', null)))
      .toEqual({ status: 'verdict_only', verdict: 'Wrong Answer' });
  });

  it('treats a non-terminal status as still queued', () => {
    const running = { ...terminal('RUNNING', 'Running', null), terminal: false };
    expect(verdictFromStatus(running)).toEqual({ status: 'queued', current: 'Running' });
  });
});
