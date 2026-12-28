/** What problem-bank/build_explanations.py writes. Change both together, and raise SCHEMA there. */
export type Language = 'cpp' | 'java' | 'python';

export type CellTone = '' | 'active' | 'good' | 'bad' | 'out' | 'done' | 'zero' | 'one' | 'two';

export interface PictureState {
  cells: (string | number)[];
  /** The identity of the value in each cell, so that a swap can be drawn as a move. */
  ids?: number[];
  /** Index per pointer. -1 and cells.length are allowed: just past either end. */
  pointers: Record<string, number>;
  values: Record<string, string | number>;
  tones?: CellTone[];
  /** Water between two bars: from, to, level. */
  span?: [number, number, number];
  /** Water standing on each bar. */
  pool?: number[];
  out?: string[];
}

export interface Step {
  block: number;
  /** Blocks that ran just before this one and are part of the same step. */
  also?: number[];
  text: string;
  state: PictureState;
}

export interface ExplanationCase {
  label: string;
  note: string;
  input: string;
  output: string;
  steps: Step[];
}

export interface CodeBlock {
  title: string;
  does: string;
  why?: string;
  without?: string;
  /** Never part of the animation, such as reading the input. */
  fixed?: boolean;
}

export interface Solution {
  source: string;
  /** Block index of each line, -1 for none. */
  blocks: number[];
  note?: string;
}

export interface Explanation {
  schema: number;
  id: string;
  title: string;
  view: 'cells' | 'bars';
  idea: string;
  time: string;
  space: string;
  blocks: CodeBlock[];
  code: Record<Language, Solution>;
  cases: ExplanationCase[];
}

export const LANGUAGES: { id: Language; label: string }[] = [
  { id: 'cpp', label: 'C++' },
  { id: 'java', label: 'JAVA' },
  { id: 'python', label: 'PYTHON' },
];

// One lazy chunk per problem: opening a problem downloads nothing until its solution is shown, and
// the hashed file names are covered by nginx's long-lived cache for /assets/.
const files = import.meta.glob<Explanation>('../explanations/*.json', { import: 'default' });
const pathOf = (problemId: string) => `../explanations/${problemId}.json`;

export const hasExplanation = (problemId: string): boolean => Object.hasOwn(files, pathOf(problemId));

export function loadExplanation(problemId: string): Promise<Explanation> {
  if (!hasExplanation(problemId)) return Promise.reject(new Error(`No explanation for ${problemId}`));
  return files[pathOf(problemId)]();
}

export const stepShows = (step: Step, block: number): boolean =>
  step.block === block || (step.also?.includes(block) ?? false);

/** The next step after `from` that shows the block, wrapping around; -1 if this input never runs it. */
export function nextStepOf(steps: Step[], block: number, from: number): number {
  for (let k = 1; k <= steps.length; k++) {
    const i = (from + k) % steps.length;
    if (stepShows(steps[i], block)) return i;
  }
  return -1;
}

/** The blocks that a selection of lines (0-based, both included, in either order) touches. */
export function blocksInLines(lineBlocks: number[], a: number, b: number): number[] {
  const touched = lineBlocks.slice(Math.min(a, b), Math.max(a, b) + 1).filter((block) => block >= 0);
  return [...new Set(touched)];
}

/** How long a step stays on screen while playing: long enough to read its caption. */
export const stepDuration = (step: Step, speed: number): number => (900 + step.text.length * 38) / speed;

/** The widest index range any step needs, so that the picture does not jump between steps. */
export function indexRange(steps: Step[]): [number, number] {
  let low = 0;
  let high = 0;
  for (const { state } of steps) {
    const at = Object.values(state.pointers);
    low = Math.min(low, ...at);
    high = Math.max(high, state.cells.length - 1, ...at);
  }
  return [low, high];
}

export function describePicture({ cells, pointers, values }: PictureState): string {
  const at = Object.entries(pointers).map(([name, i]) =>
    i in cells ? `${name} at index ${i}, value ${cells[i]}` : `${name} past the end`,
  );
  const named = Object.entries(values).map(([name, value]) => `${name} ${value}`);
  return [`Values ${cells.join(', ')}`, ...at, ...named].join('. ');
}

export type TokenKind = 'plain' | 'keyword' | 'string' | 'number' | 'comment';

const KEYWORDS: Record<Language, string> = {
  cpp: 'auto bool break char const continue else false for if include int long namespace nullptr return true using vector string void while',
  java: 'boolean break char class continue else false final for if import int long new public return static throws true void while',
  python: 'and break continue def elif else False for from if import in not or return True while',
};

const SCANNERS = Object.fromEntries(
  (Object.keys(KEYWORDS) as Language[]).map((language) => [
    language,
    new RegExp(
      [
        `(?<comment>${language === 'python' ? '#' : '//'}.*$)`,
        `(?<string>"(?:\\\\.|[^"\\\\])*"|'(?:\\\\.|[^'\\\\])*')`,
        `(?<keyword>\\b(?:${KEYWORDS[language].split(' ').join('|')})\\b)`,
        `(?<number>\\b\\d+\\b)`,
      ].join('|'),
      'g',
    ),
  ]),
) as Record<Language, RegExp>;

/** Enough colouring for these short programs, without loading the editor's highlighter. */
export function tokenize(line: string, language: Language): { text: string; kind: TokenKind }[] {
  const tokens: { text: string; kind: TokenKind }[] = [];
  let end = 0;
  for (const match of line.matchAll(SCANNERS[language])) {
    if (match.index > end) tokens.push({ text: line.slice(end, match.index), kind: 'plain' });
    const kind = Object.entries(match.groups!).find(([, text]) => text !== undefined)![0] as TokenKind;
    tokens.push({ text: match[0], kind });
    end = match.index + match[0].length;
  }
  if (end < line.length) tokens.push({ text: line.slice(end), kind: 'plain' });
  return tokens;
}
