import { describe, expect, it } from 'vitest';
import type { ApiResponse } from './api';
import {
  STILL_JUDGING_MESSAGE,
  watchSubmission,
  type ConnectionState,
  type StreamOpenResult,
  type SubmissionStatus,
  type SubmissionStatusView,
  type WatchDeps,
} from './submissions';

const TERMINAL: SubmissionStatus[] = [
  'ACCEPTED', 'WRONG_ANSWER', 'COMPILATION_ERROR', 'RUNTIME_ERROR',
  'TIME_LIMIT_EXCEEDED', 'MEMORY_LIMIT_EXCEEDED', 'OUTPUT_LIMIT_EXCEEDED', 'INTERNAL_ERROR',
];

function view(submissionId: string, status: SubmissionStatus): SubmissionStatusView {
  const terminal = TERMINAL.includes(status);
  return {
    submissionId,
    problemId: 'p1',
    language: 'cpp',
    status,
    verdict: status,
    terminal,
    compileTimeMs: null,
    executionTimeMs: null,
    memoryUsageKb: null,
    submittedAt: null,
    result: terminal ? { message: status } : null,
  };
}

const encoder = new TextEncoder();
const frame = (v: SubmissionStatusView) => `event:submission-status\ndata:${JSON.stringify(v)}\n\n`;

/** An open stream that sends `views`, then closes (or stays open if `holdOpen`). */
function stream(views: SubmissionStatusView[], holdOpen = false): StreamOpenResult {
  const body = new ReadableStream<Uint8Array>({
    start(controller) {
      controller.enqueue(encoder.encode(':heartbeat\n\n'));
      for (const v of views) controller.enqueue(encoder.encode(frame(v)));
      if (!holdOpen) controller.close();
    },
  });
  return { ok: true, body };
}

const httpError = (status: number): StreamOpenResult => ({ ok: false, status, message: `HTTP ${status}` });
const statusOk = (v: SubmissionStatusView): ApiResponse<SubmissionStatusView> => ({ ok: true, data: v, status: 200 });

function fakeDeps(streams: StreamOpenResult[], statuses: ApiResponse<SubmissionStatusView>[] = []) {
  const calls = { open: 0, status: 0, sleeps: [] as number[] };
  let clock = 0;
  const deps: WatchDeps = {
    openStream: async () => streams[calls.open++] ?? httpError(503),
    getStatus: async () =>
      statuses[Math.min(calls.status++, statuses.length - 1)] ?? { ok: false, status: 503, message: 'down' },
    sleep: async (ms) => {
      calls.sleeps.push(ms);
      clock += ms;
    },
    now: () => clock,
  };
  return { deps, calls };
}

function recorder() {
  const statuses: SubmissionStatus[] = [];
  const connection: ConnectionState[] = [];
  return {
    statuses,
    connection,
    onStatus: (v: SubmissionStatusView) => statuses.push(v.status),
    onConnectionChange: (c: ConnectionState) => connection.push(c),
  };
}

describe('watchSubmission', () => {
  it('reports each status from the stream and resolves with the verdict', async () => {
    const { deps, calls } = fakeDeps([
      stream([view('s1', 'QUEUED'), view('s1', 'RUNNING'), view('s1', 'WRONG_ANSWER')], true),
    ]);
    const rec = recorder();

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, ...rec }, deps);

    expect(rec.statuses).toEqual(['QUEUED', 'RUNNING', 'WRONG_ANSWER']);
    expect(outcome).toMatchObject({ kind: 'terminal', status: { status: 'WRONG_ANSWER' } });
    // The verdict ends the watch even though the server had not closed the stream yet.
    expect(calls.open).toBe(1);
    expect(calls.status).toBe(0);
  });

  it("ignores events for other submissions, so results never cross over", async () => {
    const { deps } = fakeDeps([
      stream([view('s1', 'QUEUED'), view('other', 'ACCEPTED'), view('s1', 'RUNTIME_ERROR')]),
    ]);
    const rec = recorder();

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, ...rec }, deps);

    expect(rec.statuses).toEqual(['QUEUED', 'RUNTIME_ERROR']);
    expect(outcome).toMatchObject({ kind: 'terminal', status: { submissionId: 's1' } });
  });

  it('never moves backwards: an older status after a newer one is dropped', async () => {
    const { deps } = fakeDeps([
      stream([view('s1', 'RUNNING'), view('s1', 'QUEUED'), view('s1', 'ACCEPTED')]),
    ]);
    const rec = recorder();

    await watchSubmission('s1', { signal: new AbortController().signal, ...rec }, deps);

    expect(rec.statuses).toEqual(['RUNNING', 'ACCEPTED']);
  });

  it('after an abort it reports nothing and resolves as aborted', async () => {
    const controller = new AbortController();
    const { deps } = fakeDeps([stream([view('s1', 'QUEUED')], true)]);
    const rec = recorder();
    const watching = watchSubmission('s1', { signal: controller.signal, ...rec }, deps);

    await new Promise((resolve) => setTimeout(resolve, 0));
    controller.abort();

    await expect(watching).resolves.toEqual({ kind: 'aborted' });
    expect(rec.statuses).toEqual(['QUEUED']);
  });

  it('when the stream drops, reconciles from the status endpoint and stops if the verdict is in', async () => {
    const { deps, calls } = fakeDeps(
      [stream([view('s1', 'QUEUED')])],
      [statusOk(view('s1', 'ACCEPTED'))],
    );
    const rec = recorder();

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, ...rec }, deps);

    expect(outcome).toMatchObject({ kind: 'terminal', status: { status: 'ACCEPTED' } });
    expect(rec.statuses).toEqual(['QUEUED', 'ACCEPTED']);
    expect(calls.open).toBe(1);
  });

  it('when the stream drops before the verdict, reconnects with backoff and finishes on the new stream', async () => {
    const { deps, calls } = fakeDeps(
      [httpError(503), stream([view('s1', 'RUNNING')]), stream([view('s1', 'RUNNING'), view('s1', 'ACCEPTED')])],
      [statusOk(view('s1', 'QUEUED')), statusOk(view('s1', 'RUNNING'))],
    );
    const rec = recorder();

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, ...rec }, deps);

    expect(outcome.kind).toBe('terminal');
    expect(rec.statuses).toEqual(['QUEUED', 'RUNNING', 'ACCEPTED']);
    expect(calls.open).toBe(3);
    // Backoff grows on failure and resets once a stream proves healthy.
    expect(calls.sleeps).toEqual([1000, 1000]);
    expect(rec.connection).toContain('reconnecting');
  });

  it.each([401, 403, 404])('gives up at once on HTTP %i instead of retrying', async (status) => {
    const { deps, calls } = fakeDeps([httpError(status)]);

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, onStatus: () => {} }, deps);

    expect(outcome).toMatchObject({ kind: 'failed', status });
    expect(calls.open).toBe(1);
    expect(calls.status).toBe(0);
  });

  it('falls back to bounded polling only after streaming keeps failing', async () => {
    const { deps, calls } = fakeDeps(
      [],
      [
        statusOk(view('s1', 'QUEUED')),
        statusOk(view('s1', 'QUEUED')),
        statusOk(view('s1', 'QUEUED')),
        statusOk(view('s1', 'RUNNING')),
        statusOk(view('s1', 'TIME_LIMIT_EXCEEDED')),
      ],
    );
    const rec = recorder();

    const outcome = await watchSubmission(
      's1',
      { signal: new AbortController().signal, maxReconnectAttempts: 2, ...rec },
      deps,
    );

    expect(calls.open).toBe(3);
    expect(rec.connection).toEqual(['reconnecting', 'reconnecting', 'polling']);
    expect(outcome).toMatchObject({ kind: 'terminal', status: { status: 'TIME_LIMIT_EXCEEDED' } });
    expect(rec.statuses).toEqual(['QUEUED', 'RUNNING', 'TIME_LIMIT_EXCEEDED']);
  });

  it('after a polling phase it tries streaming again, and only gives up at the overall deadline', async () => {
    const { deps, calls } = fakeDeps([], [statusOk(view('s1', 'RUNNING'))]);
    const rec = recorder();

    const outcome = await watchSubmission(
      's1',
      {
        signal: new AbortController().signal,
        ...rec,
        maxReconnectAttempts: 0,
        pollIntervalMs: 1000,
        pollTimeoutMs: 5000,
        maxWatchMs: 20000,
      },
      deps,
    );

    // Not an error: the verdict may still arrive, it just took longer than the watch.
    expect(outcome).toEqual({ kind: 'still_judging', message: STILL_JUDGING_MESSAGE });
    expect(calls.open).toBeGreaterThan(1);
    expect(rec.connection.filter((c) => c === 'polling').length).toBeGreaterThan(1);
  });

  it('a verdict produced after a long outage is still observed: streaming recovers after polling', async () => {
    const streams: StreamOpenResult[] = [httpError(502), httpError(502), stream([view('s1', 'ACCEPTED')], true)];
    const { deps } = fakeDeps(streams, [statusOk(view('s1', 'RUNNING'))]);

    const outcome = await watchSubmission(
      's1',
      { signal: new AbortController().signal, onStatus: () => {}, maxReconnectAttempts: 0, pollIntervalMs: 1000, pollTimeoutMs: 3000 },
      deps,
    );

    expect(outcome).toMatchObject({ kind: 'terminal', status: { status: 'ACCEPTED' } });
  });

  it('ignores a malformed event and keeps reading the stream', async () => {
    const body = new ReadableStream<Uint8Array>({
      start(controller) {
        controller.enqueue(encoder.encode('event:submission-status\ndata:{not json\n\n'));
        controller.enqueue(encoder.encode(frame(view('s1', 'ACCEPTED'))));
      },
    });
    const { deps } = fakeDeps([{ ok: true, body }]);
    const rec = recorder();

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, ...rec }, deps);

    expect(outcome).toMatchObject({ kind: 'terminal' });
    expect(rec.statuses).toEqual(['ACCEPTED']);
  });

  it('a connection that errors mid-stream is reconciled from the status endpoint', async () => {
    let pulls = 0;
    const body = new ReadableStream<Uint8Array>({
      pull(controller) {
        if (pulls++ === 0) controller.enqueue(encoder.encode(frame(view('s1', 'RUNNING'))));
        else controller.error(new TypeError('network error'));
      },
    });
    const { deps, calls } = fakeDeps([{ ok: true, body }], [statusOk(view('s1', 'WRONG_ANSWER'))]);
    const rec = recorder();

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, ...rec }, deps);

    expect(outcome).toMatchObject({ kind: 'terminal', status: { status: 'WRONG_ANSWER' } });
    expect(rec.statuses).toEqual(['RUNNING', 'WRONG_ANSWER']);
    expect(calls.status).toBe(1);
  });

  it('stops at once when reconciliation reports the session is no longer valid', async () => {
    const { deps, calls } = fakeDeps([stream([view('s1', 'QUEUED')])], [{ ok: false, status: 401, message: 'Authentication required' }]);

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, onStatus: () => {} }, deps);

    expect(outcome).toMatchObject({ kind: 'failed', status: 401 });
    expect(calls.open).toBe(1);
    expect(calls.sleeps).toEqual([]);
  });

  it('a terminal snapshot after reconnecting is not overwritten by a stale RUNNING from the old stream', async () => {
    const { deps } = fakeDeps(
      [stream([view('s1', 'RUNNING')]), stream([view('s1', 'COMPILATION_ERROR'), view('s1', 'RUNNING')], true)],
      [statusOk(view('s1', 'RUNNING'))],
    );
    const rec = recorder();

    const outcome = await watchSubmission('s1', { signal: new AbortController().signal, ...rec }, deps);

    expect(outcome).toMatchObject({ kind: 'terminal', status: { status: 'COMPILATION_ERROR' } });
    expect(rec.statuses).toEqual(['RUNNING', 'COMPILATION_ERROR']);
  });

  it('an abort during the reconnect backoff ends the watch without another request', async () => {
    const controller = new AbortController();
    const { deps, calls } = fakeDeps([httpError(503)], [statusOk(view('s1', 'QUEUED'))]);
    deps.sleep = async () => {
      controller.abort();
    };

    const outcome = await watchSubmission('s1', { signal: controller.signal, onStatus: () => {} }, deps);

    expect(outcome).toEqual({ kind: 'aborted' });
    expect(calls.open).toBe(1);
  });
});
