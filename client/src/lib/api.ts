import { config } from './config';
import { abortableSleep, type StreamOpenResult, type SubmissionStatusView, type WatchDeps } from './submissions';

export const API_BASE = config.apiBase;

export type ApiResponse<T = unknown> =
  | { ok: true; data: T; status: number }
  | { ok: false; message: string; status: number };

let unauthorizedHandler: (() => void) | null = null;

/**
 * Registered by AuthProvider. A 401 on a request that carried a token means the session has
 * expired or been revoked, so the app should log out rather than show an error on every page.
 */
export function setUnauthorizedHandler(handler: (() => void) | null): void {
  unauthorizedHandler = handler;
}

function errorMessage(body: unknown, status: number): string {
  if (body && typeof body === 'object') {
    const { message, error, errors } = body as { message?: unknown; error?: unknown; errors?: unknown };
    const base = typeof message === 'string' ? message : typeof error === 'string' ? error : null;
    // Validation failures carry per-field reasons; show them instead of a bare "Validation failed".
    if (errors && typeof errors === 'object') {
      const details = Object.entries(errors as Record<string, unknown>)
        .map(([field, reason]) => `${field} ${String(reason)}`)
        .join('; ');
      if (details) return base ? `${base}: ${details}` : details;
    }
    if (base) return base;
  }
  // No body of our own: Caddy answers these while the API restarts, for example during an update.
  if (status === 502 || status === 503 || status === 504) {
    return 'The server is not answering right now. Please try again in a minute.';
  }
  return `HTTP ${status}`;
}

/** The browsers' own words ("Failed to fetch", "Load failed") tell a visitor nothing. */
const UNREACHABLE = 'Could not reach the server. Check your connection and try again.';

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string | null,
): Promise<ApiResponse<T>> {
  const headers: Record<string, string> = { ...(options.headers as Record<string, string>) };
  if (options.body !== undefined) {
    headers['Content-Type'] = 'application/json';
  }
  if (token) {
    headers['Authorization'] = token;
  }

  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  } catch {
    return { ok: false, message: UNREACHABLE, status: 0 };
  }

  // Parsed defensively: an empty body or a proxy's HTML error page must not turn a real HTTP
  // status into a JSON parse error.
  const text = await res.text().catch(() => '');
  let body: unknown = null;
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = null;
    }
  }

  if (!res.ok) {
    if (res.status === 401 && token) {
      unauthorizedHandler?.();
    }
    return { ok: false, message: errorMessage(body, res.status), status: res.status };
  }
  // status is surfaced so callers can tell 202 (accepted, judging asynchronously) from 200.
  return { ok: true, data: body as T, status: res.status };
}

/**
 * Opens a Server-Sent Events stream with the same bearer token as every other request (native
 * EventSource cannot send headers, and the token must never go in the URL). Errors before the
 * stream starts come back as JSON, so both media types are accepted.
 */
async function openEventStream(
  path: string,
  token: string | null | undefined,
  signal: AbortSignal,
): Promise<StreamOpenResult> {
  const headers: Record<string, string> = { Accept: 'text/event-stream, application/json' };
  if (token) {
    headers['Authorization'] = token;
  }

  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, { method: 'GET', headers, signal, cache: 'no-store' });
  } catch {
    return { ok: false, message: UNREACHABLE, status: 0 };
  }

  const contentType = res.headers.get('Content-Type') ?? '';
  if (res.ok && res.body && contentType.startsWith('text/event-stream')) {
    return { ok: true, body: res.body };
  }

  const text = await res.text().catch(() => '');
  let body: unknown = null;
  try {
    body = text ? JSON.parse(text) : null;
  } catch {
    body = null;
  }
  if (res.status === 401 && token) {
    unauthorizedHandler?.();
  }
  // A 2xx that is not an event stream (e.g. a buffering proxy) is treated as a transient failure.
  return { ok: false, message: errorMessage(body, res.status), status: res.ok ? 0 : res.status };
}

export const api = {
  get: <T>(path: string, token?: string | null) =>
    request<T>(path, { method: 'GET' }, token),

  post: <T>(path: string, body: unknown, token?: string | null) =>
    request<T>(path, { method: 'POST', body: JSON.stringify(body) }, token),

  openEventStream,
};

/** Network bindings for watchSubmission, authenticated as `token`. */
export function submissionWatchDeps(token: string | null): WatchDeps {
  return {
    openStream: (path, signal) => openEventStream(path, token, signal),
    getStatus: (path) => request<SubmissionStatusView>(path, { method: 'GET', cache: 'no-store' }, token),
    sleep: abortableSleep,
    now: () => Date.now(),
  };
}
