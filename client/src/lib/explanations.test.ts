import { describe, expect, it } from 'vitest';
import { LANGUAGES } from './languages';
import {
  blocksInLines,
  describePicture,
  hasExplanation,
  indexRange,
  loadExplanation,
  nextStepOf,
  stepDuration,
  tokenize,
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
    expect(x.schema).toBe(1);
    expect(['cells', 'bars']).toContain(x.view);
    expect(x.cases.length).toBeGreaterThanOrEqual(3);
  });

  it('maps every line of every language to a block', () => {
    for (const { id } of LANGUAGES) {
      const { source, blocks } = x.code[id];
      expect(blocks).toHaveLength(source.split('\n').length);
      expect(new Set(blocks.filter((b) => b >= 0)).size).toBe(x.blocks.length);
    }
  });

  it('has steps that point at real blocks and cells', () => {
    for (const { steps } of x.cases) {
      expect(new Set(steps.map((s) => s.state.cells.length)).size).toBe(1);
      for (const { block, also = [], state } of steps) {
        for (const b of [block, ...also]) expect(x.blocks[b]).toBeDefined();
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
