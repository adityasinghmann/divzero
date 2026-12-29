import type { Language } from './languages';

// The types below are what problem-bank/build_explanations.py writes. Change both together, and
// raise SCHEMA there.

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
  /** Tables and a graph, instead of cells or bars. */
  board?: BoardState;
  /** The rule with this step's numbers in it: [text, tone of the box it comes from]. */
  formula?: [string, BoardTone | ''][];
}

export type BoardTone = 'now' | 'a' | 'b' | 'c' | 'good' | 'bad' | 'base' | 'out' | 'hide' | 'wall';
type Place = [grid: string, row: number, column: number];

export interface BoardGrid {
  rows: (string | number)[][];
  /** By "row,column". */
  tones: Record<string, BoardTone>;
  /** The colours of words without boxes, which need no meaning in the legend. */
  ink?: Record<string, BoardTone>;
  /** Where boxes come from that change their place in this step, by "row,column". */
  moves?: Record<string, [row: number, column: number]>;
  /** A rectangle over bars, as high as this value. */
  area?: [first: number, last: number, height: number];
  /** A dashed line at this place of the number line. */
  at?: number;
  /** The outline of a city: every place where the height changes, with the new height. */
  path?: [x: number, height: number][];
}

export interface GraphState {
  tones: Record<string, BoardTone>;
  edgeTones: Record<string, BoardTone>;
  subs: Record<string, string>;
  /** Nodes that stand somewhere else, or show something else, than the layout says. */
  at?: Record<string, [x: number, y: number]>;
  labels?: Record<string, string>;
}

export interface BoardState {
  grids: BoardGrid[];
  links: [from: Place, to: Place, tone: BoardTone][];
  /** The box being filled. The quiz hides its value. */
  now?: Place;
  graph?: GraphState;
}

/** The parts of a board that stay the same during a case. */
export interface GridLayout {
  id: string;
  title?: string;
  cols?: string[];
  heads?: string[];
  /**
   * marks: small words without boxes, such as the names of the borders under a row.
   * spans: every row [start, end] is a bar over a number line. city: every row [left, right, height] is a building.
   */
  look?: 'bars' | 'stairs' | 'house' | 'round' | 'marks' | 'sudoku' | 'spans' | 'city';
  /** The numbers written on the number line of spans and city. */
  axis?: number[];
  size: [rows: number, columns: number];
  gaps?: [number, number][];
  /** Boxes that reach over several columns. */
  wide?: [row: number, column: number, columns: number][];
}

export interface GraphLayout {
  nodes: [x: number, y: number, label: string][];
  edges: [from: number, to: number, label: string][];
  height: number;
  /** Which edges get an arrow head: every one, or only those with a tone. */
  directed?: 'all' | 'used';
  /** A linked list: how many nodes fit side by side, and how many lines of names stand under a node. */
  chain?: { slots: number; lines: number };
}

export interface BoardLayout {
  grids?: GridLayout[];
  graph?: GraphLayout;
}

export interface Question {
  q: string;
  /** [answer, the mistake behind it, or for the right one why it is right]. */
  options: [string, string][];
  right: number;
  /** What to look at while answering. Without it: the table with the new box covered, or the step before. */
  state?: PictureState;
}

export interface Step {
  /** -1 for a step that belongs to no line of code, such as the opening case. */
  block: number;
  /** Blocks that ran just before this one and are part of the same step. */
  also?: number[];
  text: string;
  state: PictureState;
  ask?: Question;
}

export interface ExplanationCase {
  label: string;
  note: string;
  input: string;
  output: string;
  steps: Step[];
  layout?: BoardLayout;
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
  view: 'cells' | 'bars' | 'board';
  idea: string;
  /** The task in everyday words. */
  plain?: string;
  /** What the obvious solution costs. */
  slow?: string;
  /** The formula of a solution, and the five questions it answers. */
  rule?: [string, BoardTone | ''][];
  recipe?: [question: string, answer: string][];
  /** What the colours mean, where the usual meanings do not fit. */
  legend?: Partial<Record<BoardTone, string>>;
  /** How to use less memory. */
  smaller?: string;
  time: string;
  space: string;
  blocks: CodeBlock[];
  code: Record<Language, Solution>;
  cases: ExplanationCase[];
}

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

/** An arrow along a row is an arc, so that it does not run through the boxes between its ends. */
export const isArc = ([a, b]: BoardState['links'][number], rows: number): boolean =>
  a[0] === b[0] && a[1] === b[1] && (rows === 1 || Math.abs(a[2] - b[2]) > 1);

/** The grids with an arc over their first row, in any step: those need room above. */
export function gridsWithArcs(steps: Step[], layout?: BoardLayout): Set<string> {
  const rows = new Map(layout?.grids?.map((g) => [g.id, g.size[0]]));
  return new Set(
    steps.flatMap(({ state }) =>
      (state.board?.links ?? []).filter((l) => l[0][1] === 0 && isArc(l, rows.get(l[0][0]) ?? 1)).map(([a]) => a[0]),
    ),
  );
}

const LEGEND: [BoardTone, string][] = [
  ['now', 'being filled'],
  ['a', 'read'],
  ['b', 'read'],
  ['c', 'read'],
  ['base', 'known from the start'],
  ['good', 'answer or best way'],
  ['bad', 'not possible'],
];

/** The colours a case uses, with their meaning. */
export function legendOf(steps: Step[], own?: Explanation['legend']): { tones: BoardTone[]; text: string }[] {
  const used = new Set(
    steps.flatMap(({ state: { board } }) => [
      ...(board?.grids ?? []).flatMap((g) => Object.values(g.tones)),
      // Trees and networks speak for themselves unless the explanation says what their colours mean.
      ...(own && board?.graph ? [...Object.values(board.graph.tones), ...Object.values(board.graph.edgeTones)] : []),
    ]),
  );
  const legend: { tones: BoardTone[]; text: string }[] = [];
  const meanings = own ? (Object.entries(own) as [BoardTone, string][]) : LEGEND;
  for (const [tone, text] of meanings) {
    if (!used.has(tone)) continue;
    const same = legend.find((l) => l.text === text);
    if (same) same.tones.push(tone);
    else legend.push({ tones: [tone], text });
  }
  return legend;
}

/** The lines of one block, without the indentation they share. */
export function linesOfBlock({ source, blocks }: Solution, block: number, most = 6): string[] {
  const lines = source.split('\n').filter((_, i) => blocks[i] === block);
  const indent = Math.min(...lines.map((l) => l.search(/\S/)));
  return lines.slice(0, most).map((l) => l.slice(indent));
}

/** The points of a network that have something written under them: "2 time 5, 3 time 2". */
const describeGraph = (board: BoardState, layout?: BoardLayout): string[] => {
  const notes = Object.entries(board.graph?.subs ?? {}).map(([i, sub]) => `${board.graph?.labels?.[i] ?? layout?.graph?.nodes[+i][2] ?? i} ${sub}`);
  return notes.length ? [`Network: ${notes.join(', ')}`] : [];
};

const describeBoard = (board: BoardState, layout?: BoardLayout, hidden = false): string =>
  [...describeGraph(board, layout), ...board.grids
    .map((g, i) => {
      const { id, title } = layout?.grids?.[i] ?? { id: '', title: '' };
      const rows = g.rows.map((row, r) =>
        row.map((v, c) => (hidden && board.now?.[0] === id && board.now[1] === r && board.now[2] === c ? '?' : v)).join(', '),
      );
      return `${title ?? id}: ${rows.join('; ')}`;
    })].join('. ');

export function describePicture({ cells, pointers, values, board }: PictureState, layout?: BoardLayout, hidden = false): string {
  if (board) {
    const named = hidden ? [] : Object.entries(values).map(([name, value]) => `${name} ${value}`);
    return [describeBoard(board, layout, hidden) || (layout?.graph?.directed ? 'Points and arrows' : 'A tree of questions'), ...named].join('. ');
  }
  const at = Object.entries(pointers).map(([name, i]) =>
    i in cells ? `${name} at index ${i}, value ${cells[i]}` : `${name} past the end`,
  );
  const named = Object.entries(values).map(([name, value]) => `${name} ${value}`);
  return [`Values ${cells.join(', ')}`, ...at, ...named].join('. ');
}

export type TokenKind = 'plain' | 'keyword' | 'string' | 'number' | 'comment';

const KEYWORDS: Record<Language, string> = {
  cpp: 'auto bool break char const continue else false for if include int long namespace nullptr queue map set struct pair return true using vector string void while',
  java: 'boolean break char class continue else false final for if import int long new null public return static throws true void while',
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
