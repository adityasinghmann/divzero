import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { loadDraft, MAX_DRAFTS, saveDraft, type DraftKey } from './drafts';

function memoryStorage() {
  const items = new Map<string, string>();
  return {
    get length() {
      return items.size;
    },
    key: (i: number) => [...items.keys()][i] ?? null,
    getItem: (k: string) => items.get(k) ?? null,
    setItem: (k: string, v: string) => void items.set(k, v),
    removeItem: (k: string) => void items.delete(k),
  };
}

const ada: DraftKey = { userId: 'ada', problemId: 'dsa-3sum', language: 'cpp' };

beforeEach(() => {
  vi.stubGlobal('localStorage', memoryStorage());
  vi.useFakeTimers();
});
afterEach(() => {
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

it('gives back the code of this user, problem and language only', () => {
  saveDraft(ada, 'int x;', 'starter');
  expect(loadDraft(ada)).toBe('int x;');
  expect(loadDraft({ ...ada, userId: 'bob' })).toBeNull();
  expect(loadDraft({ ...ada, problemId: 'dsa-lcs' })).toBeNull();
  expect(loadDraft({ ...ada, language: 'java' })).toBeNull();
});

it('forgets the draft when the editor is empty or holds the starter again', () => {
  for (const back of ['', '  \n', 'starter']) {
    saveDraft(ada, 'int x;', 'starter');
    saveDraft(ada, back, 'starter');
    expect(loadDraft(ada)).toBeNull();
  }
});

it('drops the oldest drafts and never the newest', () => {
  for (let i = 0; i < MAX_DRAFTS + 5; i++) {
    vi.advanceTimersByTime(1000);
    saveDraft({ ...ada, problemId: `p${i}` }, 'code', 'starter');
  }
  expect(localStorage.length).toBe(MAX_DRAFTS);
  expect(loadDraft({ ...ada, problemId: 'p4' })).toBeNull();
  expect(loadDraft({ ...ada, problemId: 'p5' })).toBe('code');
  expect(loadDraft({ ...ada, problemId: `p${MAX_DRAFTS + 4}` })).toBe('code');
});

it('ignores damaged entries and blocked or full storage', () => {
  localStorage.setItem('divzero.draft.ada.dsa-3sum.cpp', '{broken');
  expect(loadDraft(ada)).toBeNull();
  const full = () => {
    throw new Error('QuotaExceededError');
  };
  vi.stubGlobal('localStorage', { ...memoryStorage(), getItem: full, setItem: full });
  expect(() => saveDraft(ada, 'int x;', 'starter')).not.toThrow();
  expect(loadDraft(ada)).toBeNull();
});
