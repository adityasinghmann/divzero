import { renderToStaticMarkup } from 'react-dom/server';
import { expect, it } from 'vitest';
import Board from './Board';
import Picture from './Picture';
import Player from './Player';
import { gridsWithArcs, indexRange, type Explanation } from '../../lib/explanations';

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
