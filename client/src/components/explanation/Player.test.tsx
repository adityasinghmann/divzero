import { renderToStaticMarkup } from 'react-dom/server';
import { expect, it } from 'vitest';
import Board from './Board';
import Picture from './Picture';
import Player from './Player';
import { gridsWithArcs, indexRange, type BoardState, type Explanation } from '../../lib/explanations';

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
