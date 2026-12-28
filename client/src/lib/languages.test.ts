import { afterEach, describe, expect, it, vi } from 'vitest';
import { LANGUAGES, languageInfo, languageLabel, savedLanguage, saveLanguage } from './languages';

afterEach(() => vi.unstubAllGlobals());

describe('languages', () => {
  it('starts Java in the class the judge runs', () => {
    expect(languageInfo('java').starter).toContain('public class Main');
    expect(languageInfo('java').starter).not.toContain('package ');
  });

  it('gives every language its own file, so that each keeps its own code in the editor', () => {
    expect(new Set(LANGUAGES.map((l) => l.file)).size).toBe(LANGUAGES.length);
  });

  it('names languages it does not know', () => {
    expect(languageLabel('cpp')).toBe('C++');
    expect(languageLabel('rust')).toBe('RUST');
  });

  it('remembers the last language, and ignores anything else it finds', () => {
    const store = new Map<string, string>();
    vi.stubGlobal('localStorage', {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => store.set(k, v),
    });
    expect(savedLanguage()).toBe('cpp');
    saveLanguage('python');
    expect(savedLanguage()).toBe('python');
    store.set([...store.keys()][0], 'cobol');
    expect(savedLanguage()).toBe('cpp');
  });

  it('works when the browser blocks storage', () => {
    const blocked = () => {
      throw new Error('denied');
    };
    vi.stubGlobal('localStorage', { getItem: blocked, setItem: blocked });
    expect(() => saveLanguage('java')).not.toThrow();
    expect(savedLanguage()).toBe('cpp');
  });
});
