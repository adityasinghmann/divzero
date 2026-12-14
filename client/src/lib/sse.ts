/**
 * Minimal Server-Sent Events reader over a fetch() response body.
 *
 * Native EventSource cannot send an Authorization header, and this app authenticates with a
 * bearer token, not a cookie. Putting the token in the URL would leak it into proxy and server
 * logs, so the stream is read with fetch instead, which carries the header like every other call.
 */

export interface SseMessage {
  event: string;
  data: string;
  id?: string;
}

/**
 * Reads `body` until the server closes it, `signal` aborts, or `onMessage` returns true (stop).
 * Comment lines (heartbeats) are skipped. Network errors other than an abort are rethrown.
 */
export async function readSseStream(
  body: ReadableStream<Uint8Array>,
  onMessage: (message: SseMessage) => boolean | void,
  signal?: AbortSignal,
): Promise<void> {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  let event = '';
  let data: string[] = [];
  let id: string | undefined;

  const dispatch = (): boolean => {
    let stop = false;
    if (data.length > 0) {
      stop = onMessage({ event: event || 'message', data: data.join('\n'), id }) === true;
    }
    event = '';
    data = [];
    return stop;
  };

  // Returns true when the consumer asked to stop.
  const processLine = (line: string): boolean => {
    if (line === '') return dispatch();
    if (line.startsWith(':')) return false;
    const colon = line.indexOf(':');
    const field = colon === -1 ? line : line.slice(0, colon);
    let value = colon === -1 ? '' : line.slice(colon + 1);
    if (value.startsWith(' ')) value = value.slice(1);
    if (field === 'event') event = value;
    else if (field === 'data') data.push(value);
    else if (field === 'id') id = value;
    return false;
  };

  // fetch() already tears the body down on abort; cancelling here as well makes the reader
  // stop promptly for any stream, and resolves a pending read instead of leaving it hanging.
  const onAbort = () => {
    reader.cancel().catch(() => undefined);
  };
  signal?.addEventListener('abort', onAbort, { once: true });

  try {
    for (;;) {
      if (signal?.aborted) return;
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      // Lines may end in \n, \r\n or \r; a trailing \r may be the first half of a split \r\n.
      let start = 0;
      for (let i = 0; i < buffer.length; i++) {
        const ch = buffer[i];
        if (ch !== '\n' && ch !== '\r') continue;
        if (ch === '\r' && i === buffer.length - 1) break;
        const line = buffer.slice(start, i);
        if (ch === '\r' && buffer[i + 1] === '\n') i++;
        start = i + 1;
        if (processLine(line)) {
          await reader.cancel().catch(() => undefined);
          return;
        }
      }
      buffer = buffer.slice(start);
    }
  } catch (err) {
    if (signal?.aborted) return;
    throw err;
  } finally {
    signal?.removeEventListener('abort', onAbort);
    try {
      reader.releaseLock();
    } catch {
      // Older engines throw while a read is still pending; the stream is finished either way.
    }
  }
}
