import { describe, expect, it } from 'vitest';
import { readSseStream, type SseMessage } from './sse';

function streamOf(chunks: string[]): ReadableStream<Uint8Array> {
  const encoder = new TextEncoder();
  return new ReadableStream({
    start(controller) {
      for (const chunk of chunks) controller.enqueue(encoder.encode(chunk));
      controller.close();
    },
  });
}

async function collect(chunks: string[]): Promise<SseMessage[]> {
  const messages: SseMessage[] = [];
  await readSseStream(streamOf(chunks), (m) => {
    messages.push(m);
  });
  return messages;
}

describe('readSseStream', () => {
  it('parses named events and skips heartbeat comments', async () => {
    const messages = await collect([
      ':heartbeat\n\n',
      'event:submission-status\nid:s1:QUEUED\ndata:{"a":1}\n\n',
    ]);
    expect(messages).toEqual([{ event: 'submission-status', id: 's1:QUEUED', data: '{"a":1}' }]);
  });

  it('reassembles events split across chunks, including a split CRLF', async () => {
    const messages = await collect(['event: x\r', '\ndata: hel', 'lo\r\n\r\n']);
    expect(messages).toEqual([{ event: 'x', data: 'hello', id: undefined }]);
  });

  it('joins multi-line data and defaults the event name to "message"', async () => {
    const messages = await collect(['data:one\ndata:two\n\n']);
    expect(messages).toEqual([{ event: 'message', data: 'one\ntwo', id: undefined }]);
  });

  it('does not dispatch an event that the stream cut off before its blank line', async () => {
    expect(await collect(['data:partial'])).toEqual([]);
  });

  it('stops reading when the consumer asks it to', async () => {
    const seen: string[] = [];
    await readSseStream(streamOf(['data:1\n\n', 'data:2\n\n']), (m) => {
      seen.push(m.data);
      return true;
    });
    expect(seen).toEqual(['1']);
  });

  it('parses the same result wherever the network splits the bytes', async () => {
    const text =
      ':heartbeat\n\nevent:submission-status\nid:s1:QUEUED\ndata:{"v":"café"}\n\n' +
      ':heartbeat\r\n\r\nevent:submission-status\r\ndata:{"v":2}\r\ndata:{"w":3}\r\n\r\n';
    const bytes = new TextEncoder().encode(text);
    const expected = [
      { event: 'submission-status', id: 's1:QUEUED', data: '{"v":"café"}' },
      { event: 'submission-status', id: 's1:QUEUED', data: '{"v":2}\n{"w":3}' },
    ];
    // Every split point, including inside the two-byte UTF-8 character and inside a CRLF.
    for (let cut = 1; cut < bytes.length; cut++) {
      const body = new ReadableStream<Uint8Array>({
        start(controller) {
          controller.enqueue(bytes.slice(0, cut));
          controller.enqueue(bytes.slice(cut));
          controller.close();
        },
      });
      const messages: SseMessage[] = [];
      await readSseStream(body, (m) => {
        messages.push(m);
      });
      expect(messages, `split at byte ${cut}`).toEqual(expected);
    }
  });

  it('dispatches several events delivered in one chunk, in order', async () => {
    const messages = await collect(['data:1\n\n:c\n\ndata:2\n\nevent:e\ndata:3\n\n']);
    expect(messages.map((m) => m.data)).toEqual(['1', '2', '3']);
    expect(messages[2].event).toBe('e');
  });

  it('ignores an event with no data and fields it does not know', async () => {
    expect(await collect(['event:only-a-name\n\nretry:100\nfoo:bar\n\n'])).toEqual([]);
  });

  it('rethrows a network error that is not an abort', async () => {
    const failing = new ReadableStream<Uint8Array>({
      start(controller) {
        controller.error(new TypeError('connection reset'));
      },
    });
    await expect(readSseStream(failing, () => undefined)).rejects.toThrow('connection reset');
  });

  it('returns promptly when aborted, even on a stream that never ends', async () => {
    const controller = new AbortController();
    const neverEnds = new ReadableStream<Uint8Array>({ pull: () => new Promise(() => {}) });
    const reading = readSseStream(neverEnds, () => undefined, controller.signal);
    controller.abort();
    await expect(reading).resolves.toBeUndefined();
  });
});
