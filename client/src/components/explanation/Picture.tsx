import { describePicture, type CellTone, type PictureState } from '../../lib/explanations';

const WIDTH = 360;
const SIDE = 14; // room for a pointer's name at the first and last cell
const BARS = 132;
const POINTER_ROW = 14;

const FILL: Record<CellTone, string> = {
  '': 'fill-white/10 stroke-white/30',
  active: 'fill-yellow-400/25 stroke-yellow-400',
  good: 'fill-green-400/25 stroke-green-400',
  bad: 'fill-red-400/25 stroke-red-400',
  out: 'fill-white/5 stroke-white/10',
  done: 'fill-white/10 stroke-white/20',
  zero: 'fill-red-500/40 stroke-red-400',
  one: 'fill-white/70 stroke-white',
  two: 'fill-sky-500/40 stroke-sky-400',
};

const TEXT: Partial<Record<CellTone, string>> = { out: 'fill-white/40', done: 'fill-white/60', one: 'fill-black' };

const MOVES = 'motion-safe:transition-transform motion-safe:duration-300';
const GROWS = 'motion-safe:transition-all motion-safe:duration-300';

interface PictureProps {
  view: 'cells' | 'bars';
  state: PictureState;
  /** First and last index that needs a place, over the whole animation. */
  range: [number, number];
  /** The most pointers any step has, so that the picture keeps its height. */
  pointerRows?: number;
}

/** Draws one step. Everything it needs is in the step, so steps can be shown in any order. */
export default function Picture({ view, state, range, pointerRows = 1 }: PictureProps) {
  const { cells, pointers, tones, span, pool } = state;
  const slots = range[1] - range[0] + 1;
  const slot = Math.min(view === 'bars' ? 40 : 46, (WIDTH - 2 * SIDE) / slots);
  const start = (WIDTH - slot * slots) / 2 - range[0] * slot;
  const x = (i: number) => start + i * slot + slot / 2;

  const names = Object.keys(pointers);
  // A pointer's line starts below the last name already standing at the same cell.
  const spots = Object.values(pointers);
  const lineStart = (row: number) => 14 + (spots.slice(0, row).lastIndexOf(spots[row]) + 1) * POINTER_ROW;
  const box = Math.min(slot, 34);
  const top = view === 'bars' ? BARS + 16 : box + 4;
  const highest = view === 'bars' ? Math.max(1, ...cells.map((c, i) => Number(c) + (pool?.[i] ?? 0))) : 1;
  const tall = (value: number) => (value / highest) * (BARS - 4);
  const ground = BARS + 16;
  // Rooms that hold water touch each other; walls stand apart.
  const barWidth = pool ? slot - 1 : slot * 0.5;

  // Drawn in order of identity, not of position: the elements then keep their place in the document
  // when values are swapped, which is what lets the browser animate the move.
  const placed = cells
    .map((value, index) => ({ value, index, id: state.ids?.[index] ?? index }))
    .sort((a, b) => a.id - b.id);

  return (
    <svg
      viewBox={`0 0 ${WIDTH} ${top + 24 + Math.max(pointerRows, names.length) * POINTER_ROW}`}
      role="img"
      aria-label={describePicture(state)}
      className="w-full max-w-xl mx-auto block font-mono select-none"
    >
      {span && (
        <rect
          x={x(span[0])}
          width={x(span[1]) - x(span[0])}
          y={ground - tall(span[2])}
          height={tall(span[2])}
          className={`fill-sky-500/40 ${GROWS}`}
        />
      )}

      {placed.map(({ value, index, id }) => {
        const tone = tones?.[index] ?? '';
        const text = TEXT[tone] ?? 'fill-white';
        if (view === 'cells') {
          return (
            <g key={id} className={MOVES} style={{ transform: `translateX(${x(index)}px)` }}>
              <rect x={-box / 2 + 1} y={2} width={box - 2} height={box - 2} className={FILL[tone]} />
              <text y={box / 2 + 5} textAnchor="middle" fontSize={slot < 24 ? 11 : 13} className={text}>
                {value}
              </text>
            </g>
          );
        }
        const height = Math.max(tall(Number(value)), 1.5);
        const water = tall(pool?.[index] ?? 0);
        return (
          <g key={id}>
            {pool && (
              <rect
                x={x(index) - slot / 2}
                width={slot}
                y={ground - height - water}
                height={water}
                className={`fill-sky-500/50 ${GROWS}`}
              />
            )}
            <rect
              x={x(index) - barWidth / 2}
              width={barWidth}
              y={ground - height}
              height={height}
              className={FILL[tone]}
            />
            <text
              x={x(index)}
              y={ground - height - 4}
              textAnchor="middle"
              fontSize={11}
              className={tone === 'out' ? TEXT.out : 'fill-white'}
            >
              {value}
            </text>
          </g>
        );
      })}

      {view === 'bars' && (
        <line x1={SIDE - 6} x2={WIDTH - SIDE + 6} y1={ground} y2={ground} className="stroke-white/40" />
      )}
      {cells.map((_, i) => (
        <text key={i} x={x(i)} y={top + 11} textAnchor="middle" fontSize={9} className="fill-white/50">
          {i}
        </text>
      ))}

      {/* Each pointer has a row of its own, so names never overlap when pointers meet. */}
      {names.map((name, row) => (
        <g key={name} className={MOVES} style={{ transform: `translateX(${x(pointers[name])}px)` }}>
          <line y1={top + lineStart(row)} y2={top + 16 + row * POINTER_ROW} className="stroke-white/50" />
          <text y={top + 26 + row * POINTER_ROW} textAnchor="middle" fontSize={11} className="fill-white font-bold">
            {name}
          </text>
        </g>
      ))}
    </svg>
  );
}
