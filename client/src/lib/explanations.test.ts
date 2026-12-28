import { describe, expect, it } from 'vitest';
import { LANGUAGES } from './languages';
import {
  blocksInLines,
  describePicture,
  gridsWithArcs,
  hasExplanation,
  indexRange,
  isArc,
  legendOf,
  linesOfBlock,
  loadExplanation,
  nextStepOf,
  stepDuration,
  tokenize,
  type BoardLayout,
  type BoardState,
  type BoardTone,
  type Explanation,
  type Step,
} from './explanations';

const files = import.meta.glob<Explanation>('../explanations/*.json', { import: 'default', eager: true });
const all = Object.entries(files);

const step = (block: number, also?: number[]): Step => ({
  block,
  also,
  text: 'x'.repeat(100),
  state: { cells: [1, 2], pointers: {}, values: {} },
});

describe('loadExplanation', () => {
  it('finds a problem by its id', async () => {
    expect(hasExplanation('dsa-container-with-most-water')).toBe(true);
    expect((await loadExplanation('dsa-container-with-most-water')).title).toBe('Container With Most Water');
  });

  it('knows which problems have none, whatever their id is', async () => {
    for (const id of ['clx123', '', 'constructor', '../dsa-3sum']) expect(hasExplanation(id)).toBe(false);
    await expect(loadExplanation('clx123')).rejects.toThrow();
  });
});

describe('nextStepOf', () => {
  const steps = [step(0), step(2, [1]), step(3), step(2)];

  it('goes to the next step that shows the block, and wraps around', () => {
    expect(nextStepOf(steps, 2, 0)).toBe(1);
    expect(nextStepOf(steps, 2, 1)).toBe(3);
    expect(nextStepOf(steps, 2, 3)).toBe(1);
    expect(nextStepOf(steps, 0, 0)).toBe(0);
  });

  it('counts blocks that ran as part of a step, and reports the ones that never ran', () => {
    expect(nextStepOf(steps, 1, 2)).toBe(1);
    expect(nextStepOf(steps, 7, 0)).toBe(-1);
  });
});

describe('blocksInLines', () => {
  const lines = [-1, 0, 1, 1, -1, 2];

  it('returns each block once, in either direction of selection', () => {
    expect(blocksInLines(lines, 1, 3)).toEqual([0, 1]);
    expect(blocksInLines(lines, 5, 2)).toEqual([1, 2]);
  });

  it('is empty for lines that belong to no block', () => {
    expect(blocksInLines(lines, 0, 0)).toEqual([]);
  });
});

it('shows a step for longer when its caption is longer, and for less at a higher speed', () => {
  expect(stepDuration(step(0), 1)).toBe(4700);
  expect(stepDuration(step(0), 2)).toBe(2350);
});

it('leaves room for pointers past either end', () => {
  const at = (pointers: Record<string, number>): Step => ({ ...step(0), state: { cells: [1, 2, 3], pointers, values: {} } });
  expect(indexRange([at({ low: 0, high: 2 })])).toEqual([0, 2]);
  expect(indexRange([at({ low: 0 }), at({ low: 3, high: -1 })])).toEqual([-1, 3]);
});

it('describes the picture in words', () => {
  expect(describePicture({ cells: [5, 8], pointers: { left: 0, right: 2 }, values: { best: 8 } })).toBe(
    'Values 5, 8. left at index 0, value 5. right past the end. best 8',
  );
});

describe('tokenize', () => {
  it('colours keywords, strings, numbers and comments', () => {
    expect(tokenize('while (i < 10) // go', 'cpp')).toEqual([
      { text: 'while', kind: 'keyword' },
      { text: ' (i < ', kind: 'plain' },
      { text: '10', kind: 'number' },
      { text: ') ', kind: 'plain' },
      { text: '// go', kind: 'comment' },
    ]);
    expect(tokenize('print("while", x)', 'python')[1]).toEqual({ text: '"while"', kind: 'string' });
  });

  it.each(all)('loses nothing in %s', (_, { code }) => {
    for (const { id } of LANGUAGES) {
      for (const line of code[id].source.split('\n')) {
        expect(tokenize(line, id).map((t) => t.text).join('')).toBe(line);
      }
    }
  });
});

// The build script checks the content; this checks that the client and the script agree on its shape.
describe.each(all)('%s', (path, x) => {
  it('is stored under its own id, in the shape this client reads', () => {
    expect(path).toBe(`../explanations/${x.id}.json`);
    expect(x.schema).toBe(2);
    expect(['cells', 'bars', 'board']).toContain(x.view);
    expect(x.plain).toBeTruthy();
    // A dynamic programming solution answers the same five questions every time.
    if (x.view === 'board') expect(x.recipe).toHaveLength(5);
    expect(x.cases.length).toBeGreaterThanOrEqual(3);
  });

  it('maps every line of every language to a block', () => {
    for (const { id } of LANGUAGES) {
      const { source, blocks } = x.code[id];
      expect(blocks).toHaveLength(source.split('\n').length);
      expect(new Set(blocks.filter((b) => b >= 0)).size).toBe(x.blocks.length);
    }
  });

  it('says what every colour means', () => {
    if (!x.legend) return;
    for (const { steps } of x.cases) {
      for (const { grids, graph } of steps.map((s) => s.state.board!)) {
        const tones = [...grids.map((g) => g.tones), graph?.tones ?? {}, graph?.edgeTones ?? {}].flatMap((t) => Object.values(t));
        for (const tone of tones) if (tone !== 'hide') expect(x.legend).toHaveProperty(tone);
      }
    }
  });

  it('has steps that point at real blocks and cells', () => {
    for (const [n, { steps, layout }] of x.cases.entries()) {
      expect(new Set(steps.map((s) => s.state.cells.length)).size).toBe(1);
      for (const { block, also = [], state } of steps) {
        // Only the opening case, which comes before the code, may belong to no block.
        if (block === -1) expect([n, x.view]).toEqual([0, 'board']);
        else for (const b of [block, ...also]) expect(x.blocks[b]).toBeDefined();
        if (x.view === 'board') {
          expect(state.board!.grids.map((g) => [g.rows.length, g.rows[0].length])).toEqual((layout!.grids ?? []).map((g) => g.size));
        }
        const order = state.cells.map((_, i) => i);
        expect([...(state.ids ?? order)].sort((a, b) => a - b)).toEqual(order);
        for (const i of Object.values(state.pointers)) {
          expect(i).toBeGreaterThanOrEqual(-1);
          expect(i).toBeLessThanOrEqual(state.cells.length);
        }
      }
    }
  });
});

describe('boards', () => {
  const step = (links: BoardState['links'], tones: Record<string, BoardTone> = {}): Step => ({
    block: 0,
    text: '',
    state: { cells: [], pointers: {}, values: {}, board: { grids: [{ rows: [[1, 2, 3]], tones }], links, now: ['dp', 0, 2] } },
  });
  const layout: BoardLayout = { grids: [{ id: 'dp', title: 'ways', size: [1, 3] }] };

  it('draws an arc along a single row, and a straight arrow between neighbours of a table', () => {
    expect(isArc([['dp', 0, 0], ['dp', 0, 1], 'a'], 1)).toBe(true);
    expect(isArc([['dp', 0, 0], ['dp', 0, 1], 'a'], 4)).toBe(false);
    expect(isArc([['dp', 1, 0], ['dp', 1, 2], 'a'], 4)).toBe(true);
    expect(isArc([['dp', 0, 0], ['other', 0, 2], 'a'], 1)).toBe(false);
  });

  it('makes room only above grids that have an arc in their first row', () => {
    expect([...gridsWithArcs([step([[['dp', 0, 0], ['dp', 0, 2], 'a']])], layout)]).toEqual(['dp']);
    expect(gridsWithArcs([step([])], layout).size).toBe(0);
  });

  it('explains only the colours in use, and puts the ones that mean the same together', () => {
    expect(legendOf([step([], { '0,0': 'a', '0,1': 'b', '0,2': 'now' })])).toEqual([
      { tones: ['now'], text: 'being filled' },
      { tones: ['a', 'b'], text: 'read' },
    ]);
  });

  it('uses the meanings an explanation brings along, also for the colours of its network', () => {
    const drawn = step([], { '0,0': 'now' });
    drawn.state.board!.graph = { tones: { 0: 'good' }, edgeTones: { 1: 'bad' }, subs: { 0: 'time 5' } };
    const own = { now: 'current node', a: 'waiting', good: 'final', bad: 'final' };
    expect(legendOf([drawn], own)).toEqual([
      { tones: ['now'], text: 'current node' },
      { tones: ['good', 'bad'], text: 'final' },
    ]);
    const net: BoardLayout = { ...layout, graph: { nodes: [[0, 0, 'A']], edges: [], height: 90, directed: 'all' } };
    expect(describePicture(drawn.state, net)).toBe('Network: A time 5. ways: 1, 2, 3');
  });

  it('does not give the answer away to a screen reader while a question is open', () => {
    const { state } = step([]);
    expect(describePicture(state, layout)).toBe('ways: 1, 2, 3');
    expect(describePicture(state, layout, true)).toBe('ways: 1, 2, ?');
  });

  it('shows the lines of a block without their common indentation', () => {
    const solution = { source: 'a\n    if x:\n        y\nb', blocks: [0, 1, 1, 2] };
    expect(linesOfBlock(solution, 1)).toEqual(['if x:', '    y']);
  });
});

describe('questions', () => {
  const asked = all.flatMap(([, x]) => x.cases.flatMap((c) => c.steps.filter((s) => s.ask).map((s) => [x.title, c, s] as const)));

  it('have one right answer, no doubles, and a reason for every wrong one', () => {
    expect(asked.length).toBeGreaterThan(300);
    for (const [title, , s] of asked) {
      const { options, right } = s.ask!;
      expect(new Set(options.map(([o]) => o)).size, title).toBe(options.length);
      expect(options[right], title).toBeDefined();
      options.forEach(([, reason], i) => i !== right && expect(reason, `${title}: ${s.ask!.q}`).not.toBe(''));
    }
  });

  it('agree with the box they are about', () => {
    for (const [title, c, s] of asked) {
      const board = s.state.board;
      if (!board?.now) continue;
      const [grid, r, k] = board.now;
      const value = String(board.grids[c.layout!.grids!.findIndex((g) => g.id === grid)].rows[r][k]);
      const { options, right } = s.ask!;
      if (options.every(([o]) => /^(-?\d+|T|F|∞)$/.test(o))) expect(options[right][0], `${title}: ${s.ask!.q}`).toBe(value);
    }
  });
});
