import type { ApiResponse } from './api';
import { readSseStream } from './sse';

// ─── API types (mirror SubmissionStatusResponse on the server) ────────────────

export type SubmissionStatus =
  | 'QUEUED'
  | 'RUNNING'
  | 'ACCEPTED'
  | 'WRONG_ANSWER'
  | 'COMPILATION_ERROR'
  | 'RUNTIME_ERROR'
  | 'TIME_LIMIT_EXCEEDED'
  | 'MEMORY_LIMIT_EXCEEDED'
  | 'OUTPUT_LIMIT_EXCEEDED'
  | 'INTERNAL_ERROR';

/** The judge's client-safe result body. Sample-test fields are absent for hidden tests. */
export interface SubmissionResult {
  message?: string;
  status?: string;
  errorDetails?: string;
  input?: string;
  correctOutput?: string;
  userOutput?: string;
  stderr?: string;
  exitCode?: number;
}

export interface SubmissionStatusView {
  submissionId: string;
  problemId: string;
  language: string;
  status: SubmissionStatus;
  verdict: string;
  terminal: boolean;
  compileTimeMs: number | null;
  executionTimeMs: number | null;
  memoryUsageKb: number | null;
  submittedAt: string | null;
  /** Null until terminal, and for submissions judged before details were stored. */
  result: SubmissionResult | null;
}

/** SSE event name carrying a SubmissionStatusView as JSON. */
export const SUBMISSION_STATUS_EVENT = 'submission-status';

export const submissionEventsPath = (submissionId: string) =>
  `/submission-events?submissionId=${encodeURIComponent(submissionId)}`;

export const submissionStatusPath = (submissionId: string) =>
  `/view-submission?submissionId=${encodeURIComponent(submissionId)}`;

// ─── Watching a submission ────────────────────────────────────────────────────

export type StreamOpenResult =
  | { ok: true; body: ReadableStream<Uint8Array> }
  | { ok: false; status: number; message: string };

/** Injected so the watch logic can be tested without a network or real timers. */
export interface WatchDeps {
  openStream: (path: string, signal: AbortSignal) => Promise<StreamOpenResult>;
  getStatus: (path: string) => Promise<ApiResponse<SubmissionStatusView>>;
  sleep: (ms: number, signal: AbortSignal) => Promise<void>;
  now: () => number;
}

export type ConnectionState = 'live' | 'reconnecting' | 'polling';

export interface WatchOptions {
  signal: AbortSignal;
  /** Called for every new status, in order, never moving backwards. */
  onStatus: (status: SubmissionStatusView) => void;
  onConnectionChange?: (state: ConnectionState) => void;
  /** Consecutive failed stream attempts before falling back to polling. */
  maxReconnectAttempts?: number;
  pollIntervalMs?: number;
  /** Length of one polling phase; afterwards streaming is tried again. */
  pollTimeoutMs?: number;
  /** Upper bound on the whole watch. Past it the caller is told the submission is still judging. */
  maxWatchMs?: number;
}

export type WatchOutcome =
  | { kind: 'terminal'; status: SubmissionStatusView }
  | { kind: 'aborted' }
  | { kind: 'failed'; message: string; status?: number }
  // Not an error: the verdict did not arrive within maxWatchMs (e.g. a long judge queue).
  | { kind: 'still_judging'; message: string };

/** Not worth retrying: the caller is not allowed to see this submission, or it does not exist. */
const isPermanent = (status: number) => status === 400 || status === 401 || status === 403 || status === 404;

const rank = (status: SubmissionStatus) =>
  status === 'QUEUED' ? 0 : status === 'RUNNING' ? 1 : 2;

const backoffMs = (attempt: number) => Math.min(1000 * 2 ** (attempt - 1), 10000);

export const STILL_JUDGING_MESSAGE = 'Still judging. Check your submissions list in a moment.';

/**
 * Follows one submission to its verdict.
 *
 * SSE is only the notification channel; the database (via the status endpoint) is the source of
 * truth. Each stream starts with a snapshot of the persisted status, so a verdict published
 * before the stream opened is not lost. When a stream ends without a verdict (server timeout,
 * dropped connection) the status endpoint is read to reconcile, and a new stream is opened with
 * exponential backoff. Polling is used only once streaming has failed repeatedly, for one bounded
 * phase, after which streaming is tried again: an outage longer than the polling phase must not
 * make a slow verdict unobservable. The whole watch is bounded by maxWatchMs.
 * 401/403/404 end the watch immediately instead of retrying forever.
 */
export async function watchSubmission(
  submissionId: string,
  options: WatchOptions,
  deps: WatchDeps,
): Promise<WatchOutcome> {
  const {
    signal,
    onStatus,
    onConnectionChange,
    maxReconnectAttempts = 5,
    pollIntervalMs = 2000,
    pollTimeoutMs = 60000,
    maxWatchMs = 30 * 60 * 1000,
  } = options;
  const deadline = deps.now() + maxWatchMs;

  // An object rather than two lets: these are written from callbacks, which TypeScript's
  // narrowing does not follow.
  const state: { lastRank: number; terminal: SubmissionStatusView | null } = { lastRank: -1, terminal: null };

  // Ignores other submissions' events, stale (older) states, and anything after an abort.
  const accept = (view: SubmissionStatusView | null | undefined): void => {
    if (!view || signal.aborted || state.terminal || view.submissionId !== submissionId) return;
    const r = rank(view.status);
    if (r <= state.lastRank) return;
    state.lastRank = r;
    if (view.terminal) state.terminal = view;
    onStatus(view);
  };

  const reconcile = async (): Promise<WatchOutcome | null> => {
    const res = await deps.getStatus(submissionStatusPath(submissionId));
    if (signal.aborted) return { kind: 'aborted' };
    if (res.ok) {
      accept(res.data);
    } else if (isPermanent(res.status)) {
      return { kind: 'failed', message: res.message, status: res.status };
    }
    return state.terminal ? { kind: 'terminal', status: state.terminal } : null;
  };

  while (deps.now() < deadline) {
    const settled = await streamPhase();
    if (settled) return settled;
    if (signal.aborted) return { kind: 'aborted' };

    // Streaming is unavailable (e.g. a proxy that blocks it): poll for one bounded phase, then
    // go back to streaming rather than giving up.
    onConnectionChange?.('polling');
    const pollUntil = Math.min(deadline, deps.now() + pollTimeoutMs);
    while (deps.now() < pollUntil) {
      await deps.sleep(pollIntervalMs, signal);
      if (signal.aborted) return { kind: 'aborted' };
      const polled = await reconcile();
      if (polled) return polled;
    }
  }
  return { kind: 'still_judging', message: STILL_JUDGING_MESSAGE };

  /** Streams (reconnecting with backoff) until a verdict, a permanent error, or too many failures. */
  async function streamPhase(): Promise<WatchOutcome | null> {
    let failures = 0;
    while (failures <= maxReconnectAttempts && deps.now() < deadline) {
      if (signal.aborted) return { kind: 'aborted' };

      const opened = await deps.openStream(submissionEventsPath(submissionId), signal);
      if (signal.aborted) return { kind: 'aborted' };

      if (opened.ok) {
        let received = false;
        onConnectionChange?.('live');
        try {
          await readSseStream(
            opened.body,
            (message) => {
              if (message.event !== SUBMISSION_STATUS_EVENT) return false;
              let view: SubmissionStatusView;
              try {
                view = JSON.parse(message.data) as SubmissionStatusView;
              } catch {
                return false;
              }
              if (view.submissionId === submissionId) received = true;
              accept(view);
              return state.terminal !== null;
            },
            signal,
          );
        } catch {
          // Dropped mid-stream; handled below exactly like a server-side close.
        }
        if (signal.aborted) return { kind: 'aborted' };
        if (state.terminal) return { kind: 'terminal', status: state.terminal };
        // A stream that delivered events was healthy and merely ended (e.g. its timeout).
        failures = received ? 1 : failures + 1;
      } else {
        if (isPermanent(opened.status)) {
          return { kind: 'failed', message: opened.message, status: opened.status };
        }
        failures += 1;
      }

      const settled = await reconcile();
      if (settled) return settled;
      if (failures > maxReconnectAttempts) break;

      onConnectionChange?.('reconnecting');
      await deps.sleep(backoffMs(failures), signal);
    }
    return null;
  }
}

/** setTimeout that resolves early when aborted. */
export function abortableSleep(ms: number, signal: AbortSignal): Promise<void> {
  return new Promise((resolve) => {
    if (signal.aborted) return resolve();
    const timer = setTimeout(done, ms);
    function done() {
      clearTimeout(timer);
      signal.removeEventListener('abort', done);
      resolve();
    }
    signal.addEventListener('abort', done, { once: true });
  });
}
