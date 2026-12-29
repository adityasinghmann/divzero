import type { Language } from './languages';

/**
 * Code that was typed but perhaps never submitted, kept in this browser. Phones throw background
 * tabs away and reload them later; without this, whatever was in the editor would be gone.
 */
const PREFIX = 'divzero.draft.';

/** The oldest drafts beyond this many are dropped, so that the browser's quota never fills up. */
export const MAX_DRAFTS = 60;

interface Draft {
  code: string;
  savedAt: number;
}

export interface DraftKey {
  userId: string;
  problemId: string;
  language: Language;
}

const keyOf = ({ userId, problemId, language }: DraftKey) => `${PREFIX}${userId}.${problemId}.${language}`;

function parse(raw: string | null): Draft | null {
  try {
    const draft = JSON.parse(raw ?? '') as Draft;
    return typeof draft?.code === 'string' ? draft : null;
  } catch {
    return null;
  }
}

// Storage can be blocked or full. The code is then simply not kept, as in savedLanguage.
export function loadDraft(key: DraftKey): string | null {
  try {
    return parse(localStorage.getItem(keyOf(key)))?.code ?? null;
  } catch {
    return null;
  }
}

/** An empty editor, or one with only the starter, is no draft: next time the starter is back. */
export function saveDraft(key: DraftKey, code: string, starter: string): void {
  try {
    const name = keyOf(key);
    if (code.trim() === '' || code === starter) {
      localStorage.removeItem(name);
      return;
    }
    const isNew = localStorage.getItem(name) === null;
    localStorage.setItem(name, JSON.stringify({ code, savedAt: Date.now() } satisfies Draft));
    if (isNew) dropOldest();
  } catch {
    // see loadDraft
  }
}

function dropOldest(): void {
  const names = Array.from({ length: localStorage.length }, (_, i) => localStorage.key(i)).filter(
    (name): name is string => name !== null && name.startsWith(PREFIX),
  );
  if (names.length <= MAX_DRAFTS) return;
  names
    .map((name) => ({ name, savedAt: parse(localStorage.getItem(name))?.savedAt ?? 0 }))
    .sort((a, b) => a.savedAt - b.savedAt)
    .slice(0, names.length - MAX_DRAFTS)
    .forEach(({ name }) => localStorage.removeItem(name));
}
