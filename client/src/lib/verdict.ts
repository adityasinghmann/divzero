import type { SubmissionStatusView } from './submissions';

export type VerdictState =
  | { status: 'idle' }
  // The POST is in flight; it returns as soon as the submission is queued.
  | { status: 'submitting' }
  | { status: 'queued'; current: string }
  // Terminal, but the server holds no result details (submissions judged before they were stored).
  | { status: 'verdict_only'; verdict: string }
  | { status: 'accepted' }
  // io is null when the failing test is hidden: the API withholds its data.
  | { status: 'wrong_answer'; testId: string; io: { input: string; expected: string; got: string } | null }
  | { status: 'compile_error'; details: string }
  | { status: 'runtime_error'; testId: string; stderr?: string }
  | { status: 'time_limit'; testId: string }
  | { status: 'memory_limit'; testId: string }
  | { status: 'output_limit'; testId: string }
  // The watch ended without a verdict (e.g. a long queue). Not an error; the history list has it later.
  | { status: 'pending'; message: string }
  | { status: 'error'; message: string };

/** Maps a terminal submission status to what the verdict dialog shows. */
export function verdictFromStatus(view: SubmissionStatusView): VerdictState {
  if (!view.terminal) return { status: 'queued', current: view.verdict };
  if (view.status === 'ACCEPTED') return { status: 'accepted' };

  const result = view.result;
  if (view.status === 'INTERNAL_ERROR') {
    return { status: 'error', message: result?.message ?? view.verdict };
  }
  if (!result) return { status: 'verdict_only', verdict: view.verdict };

  const testId = result.message?.match(/test (\S+)/)?.[1] ?? '?';
  switch (view.status) {
    case 'WRONG_ANSWER':
      return {
        status: 'wrong_answer',
        testId,
        // The API only includes these fields when the failing test is a sample.
        io:
          result.input === undefined
            ? null
            : { input: result.input, expected: result.correctOutput ?? '', got: result.userOutput ?? '' },
      };
    case 'COMPILATION_ERROR':
      return { status: 'compile_error', details: result.errorDetails ?? '' };
    case 'RUNTIME_ERROR':
      return { status: 'runtime_error', testId, stderr: result.stderr };
    case 'TIME_LIMIT_EXCEEDED':
      return { status: 'time_limit', testId };
    case 'MEMORY_LIMIT_EXCEEDED':
      return { status: 'memory_limit', testId };
    case 'OUTPUT_LIMIT_EXCEEDED':
      return { status: 'output_limit', testId };
    default:
      return { status: 'verdict_only', verdict: view.verdict };
  }
}
