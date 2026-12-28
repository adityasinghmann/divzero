/** Mirrors com.divzero.entity.Language on the server. */
export type Language = 'cpp' | 'java' | 'python';

export interface LanguageInfo {
  id: Language;
  label: string;
  /** What the judge saves the code as. Also names the editor's model, which picks the highlighting. */
  file: string;
  /** Shown next to the picker. The multiples are the server's JUDGE_*_TIME_FACTOR defaults. */
  hint: string;
  starter: string;
}

export const LANGUAGES: LanguageInfo[] = [
  {
    id: 'cpp',
    label: 'C++',
    file: 'main.cpp',
    hint: 'g++',
    starter: `#include <bits/stdc++.h>
using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    
    // your solution here
    
    return 0;
}
`,
  },
  {
    id: 'java',
    label: 'JAVA',
    file: 'Main.java',
    hint: 'Java 21 · class Main · 2× time',
    starter: `import java.io.*;
import java.util.*;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        
        // your solution here
        
    }
}
`,
  },
  {
    id: 'python',
    label: 'PYTHON',
    file: 'main.py',
    hint: 'Python 3.13 · 3× time',
    starter: `import sys


def main():
    data = sys.stdin.read().split()

    # your solution here


main()
`,
  },
];

export const languageInfo = (id: Language): LanguageInfo => LANGUAGES.find((l) => l.id === id)!;

/** The name of a language in the submission history; the server may know more than this client. */
export const languageLabel = (id: string): string => LANGUAGES.find((l) => l.id === id)?.label ?? id.toUpperCase();

const STORAGE_KEY = 'divzero.language';

// Storage can be blocked by the browser; the choice is then simply not remembered.
export function savedLanguage(): Language {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    return LANGUAGES.find((l) => l.id === saved)?.id ?? 'cpp';
  } catch {
    return 'cpp';
  }
}

export function saveLanguage(language: Language) {
  try {
    localStorage.setItem(STORAGE_KEY, language);
  } catch {
    // see savedLanguage
  }
}
