import { renderToStaticMarkup } from 'react-dom/server';
import { expect, it } from 'vitest';
import Board from './Board';
import Picture from './Picture';
import Player from './Player';
import { gridsWithArcs, indexRange, type BoardState, type BoardTone, type Explanation, type GraphLayout } from '../../lib/explanations';

const all = Object.values(
  import.meta.glob<Explanation>('../../explanations/*.json', { import: 'default', eager: true }),
);

it.each(all.map((x) => [x.title, x] as const))('draws every step of %s with finite coordinates', (_, x) => {
  for (const { steps, layout } of x.cases) {
    const range = indexRange(steps);
    const arcs = gridsWithArcs(steps, layout);
    for (const { state } of steps) {
      const svg = renderToStaticMarkup(
        layout && state.board ? (
          <Board layout={layout} board={state.board} arcs={arcs} label="" />
        ) : (
          <Picture view={x.view === 'bars' ? 'bars' : 'cells'} state={state} range={range} />
        ),
      );
      expect(svg).not.toMatch(/NaN|Infinity|undefined/);
      expect(svg).not.toMatch(/(?:width|height)="-/);
    }
  }
});

it.each(all.map((x) => [x.title, x] as const))('renders the player for %s on its first step', (_, x) => {
  const html = renderToStaticMarkup(<Player explanation={x} />);
  expect(html).toContain('PLAY');
  expect(html).toContain('aria-label="Previous step"');
  for (const c of x.cases) expect(html).toContain(c.label);
});

it('lets boxes and nodes start where they come from', () => {
  const grid = { rows: [[1, 2]], tones: {}, moves: { '0,0': [0, 1], '0,1': [0, 0] } as Record<string, [number, number]> };
  const boxes = renderToStaticMarkup(
    <Board layout={{ grids: [{ id: 'g', size: [1, 2] }] }} board={{ grids: [grid], links: [] }} arcs={new Set()} label="" />,
  );
  const shifts = [...boxes.matchAll(/--dx:(-?[\d.]+)px/g)].map((m) => Number(m[1]));
  expect(shifts).toHaveLength(2);
  expect(shifts[0]).toBeGreaterThan(0);
  expect(shifts[1]).toBe(-shifts[0]);

  const nodes = { nodes: [[0, 0, 'A'], [1, 1, 'B']] as [number, number, string][], edges: [] as [number, number, string][], height: 100 };
  const draw = (graph: BoardState['graph']) =>
    renderToStaticMarkup(<Board layout={{ grids: [], graph: nodes }} board={{ grids: [], links: [], graph }} arcs={new Set()} label="" />);
  const still = { tones: {}, edgeTones: {}, subs: {} };
  expect(draw({ ...still, labels: { 0: 'new' } })).toContain('new');
  expect(draw({ ...still, at: { 0: [1, 0.5] } })).not.toBe(draw(still));
});

it('draws linked lists: hidden arrows, bows over other nodes, and several names under one node', () => {
  const graph: GraphLayout = {
    nodes: [[0, 0, 'A'], [0, 0, 'B'], [0, 0, 'C']],
    edges: [[0, 1, ''], [0, 2, ''], [1, 0, '']],
    height: 120,
    directed: 'all',
    chain: { slots: 3, lines: 2 },
  };
  const at: Record<string, [number, number]> = { 0: [0, 0.5], 1: [0.5, 0.5], 2: [1, 0.5] };
  const draw = (edgeTones: Record<string, BoardTone>, subs = {}) =>
    renderToStaticMarkup(
      <Board layout={{ grids: [], graph }} board={{ grids: [], links: [], graph: { tones: {}, edgeTones, subs, at } }} arcs={new Set()} label="" />,
    );
  const straight = draw({ 1: 'hide', 2: 'hide' });
  expect(straight).toContain('<line');
  expect(straight).not.toContain(' Q');
  const bow = draw({ 0: 'hide', 2: 'hide' }, { 0: 'slow\nfast' });
  expect(bow).toContain(' Q');
  expect(bow).not.toContain('<line');
  expect(bow.match(/<tspan/g)).toHaveLength(2);
});

it('draws names without boxes, and a rectangle over bars', () => {
  const html = renderToStaticMarkup(
    <Board
      layout={{ grids: [{ id: 'h', look: 'bars', size: [1, 3] }, { id: 'm', look: 'marks', size: [1, 3] }] }}
      board={{ grids: [{ rows: [[1, 4, 2]], tones: {}, area: [1, 2, 2] }, { rows: [['', 'mid', '']], tones: {}, ink: { '0,1': 'now' } }], links: [] }}
      arcs={new Set()}
      label=""
    />,
  );
  expect(html).toContain('stroke-dasharray');
  expect(html).toContain('mid');
  // Three bars and the rectangle, but no boxes around the names.
  expect(html.match(/<rect/g)).toHaveLength(4);
});

it('draws thick lines around the boxes of a Sudoku', () => {
  const rows = Array.from({ length: 9 }, () => Array<number>(9).fill(5));
  const html = (look?: 'sudoku') =>
    renderToStaticMarkup(
      <Board layout={{ grids: [{ id: 's', size: [9, 9], ...(look && { look }) }] }} board={{ grids: [{ rows, tones: {} }], links: [] }} arcs={new Set()} label="" />,
    );
  expect(html('sudoku').match(/<line/g)).toHaveLength(8);
  expect(html()).not.toContain('<line');
});

it('draws a box over several columns', () => {
  const html = renderToStaticMarkup(
    <Board
      layout={{ grids: [{ id: 't', size: [2, 4], wide: [[0, 0, 4]], gaps: [[0, 1], [0, 2], [0, 3]] }] }}
      board={{ grids: [{ rows: [['all', '', '', ''], [1, 2, 3, 4]], tones: {} }], links: [] }}
      arcs={new Set()}
      label=""
    />,
  );
  const widths = [...html.matchAll(/<rect[^>]* width="([\d.]+)"/g)].map((match) => Number(match[1]) + 2);
  // One box for the whole range, above four single ones.
  expect(widths).toHaveLength(5);
  expect(widths[0]).toBeCloseTo(4 * widths[1]);
});

it('draws intervals and buildings over a number line', () => {
  const html = renderToStaticMarkup(
    <Board
      layout={{
        grids: [
          { id: 'i', look: 'spans', size: [2, 2], axis: [1, 3, 6] },
          { id: 'c', look: 'city', size: [1, 3], axis: [1, 6] },
        ],
      }}
      board={{
        grids: [
          { rows: [[1, 3], ['', '']], tones: { '0,0': 'now' }, at: 3 },
          { rows: [[1, 6, 4]], tones: {}, path: [[1, 4], [6, 0]] },
        ],
        links: [],
      }}
      arcs={new Set()}
      label=""
    />,
  );
  // One bar and one building: the empty line draws nothing.
  expect(html.match(/<rect/g)).toHaveLength(2);
  expect(html).toContain('1–3');
  expect(html.match(/stroke-dasharray/g)).toHaveLength(1);
  // Up at the first key point, down again at the last one.
  expect(html).toMatch(/d="M [\d.]+ [\d.]+ H [\d.]+ V [\d.]+ H [\d.]+ V [\d.]+"/);
});
