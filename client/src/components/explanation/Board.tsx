import { useEffect, useRef, useState, type CSSProperties } from 'react';
import {
  isArc,
  type BoardGrid,
  type BoardLayout,
  type BoardState,
  type BoardTone,
  type GraphLayout,
  type GraphState,
  type GridLayout,
} from '../../lib/explanations';

const WIDTH = 360;
const BAR_ROOM = 62;
const ROOF = 9;
const MARK_ROW = 14;
const CITY = 130;
/** Drawn over a number line of its own instead of in columns. */
const onLine = (look: GridLayout['look']) => look === 'spans' || look === 'city';

const FILL: Record<BoardTone, string> = {
  now: 'fill-yellow-400/35 stroke-yellow-300',
  a: 'fill-sky-500/35 stroke-sky-300',
  b: 'fill-fuchsia-500/35 stroke-fuchsia-300',
  c: 'fill-orange-500/35 stroke-orange-300',
  good: 'fill-green-500/35 stroke-green-300',
  bad: 'fill-red-500/30 stroke-red-300',
  base: 'fill-white/20 stroke-white/60',
  out: 'fill-white/5 stroke-white/10',
  hide: 'invisible',
  wall: 'fill-white/35 stroke-white/40',
};
const LINE: Partial<Record<BoardTone, string>> = {
  now: 'stroke-yellow-300 fill-yellow-300',
  a: 'stroke-sky-300 fill-sky-300',
  b: 'stroke-fuchsia-300 fill-fuchsia-300',
  c: 'stroke-orange-300 fill-orange-300',
  good: 'stroke-green-300 fill-green-300',
  bad: 'stroke-red-300 fill-red-300',
};
const TEXT: Partial<Record<BoardTone, string>> = {
  now: 'fill-yellow-300',
  a: 'fill-sky-300',
  b: 'fill-fuchsia-300',
  c: 'fill-orange-300',
  good: 'fill-green-300',
  bad: 'fill-red-300',
  out: 'fill-white/40',
};
const PLAIN = 'fill-white/5 stroke-white/30';

/** The size at which a text of this length fits the width, in a monospaced font. */
const fit = (text: string | number, width: number, largest: number) =>
  Math.min(largest, width / (Math.max(1, String(text).length) * 0.62));

interface Placed extends GridLayout {
  y: number; // top of the first row
  titleY: number;
  titleLines: string[];
  row: number;
  rise: number;
  /** Column headings stand below a single row with arrows, which would otherwise cross them. */
  below: boolean;
}

/** How many columns a box takes. */
const span = (grid: GridLayout, r: number, c: number) => grid.wide?.find(([row, column]) => row === r && column === c)?.[2] ?? 1;

/** Puts the grids below each other, with room for what stands above their first row. */
function stack(layout: BoardLayout, arcs: Set<string>): { placed: Placed[]; height: number } {
  let y = layout.graph ? layout.graph.height + 6 : 2;
  const placed: Placed[] = [];
  for (const [i, g] of (layout.grids ?? []).entries()) {
    const row = g.look === 'marks' ? MARK_ROW : g.look === 'spans' ? 20 : g.look === 'city' ? CITY / g.size[0] : g.size[0] > 7 ? 24 : 28;
    const rise = g.look === 'stairs' ? Math.min(9, 72 / g.size[1]) : 0;
    const titleY = y + 11;
    const lines = g.title ? titleLines(g.title) : [];
    if (g.title) y += 4 + 13 * lines.length;
    if (arcs.has(g.id)) y += 24;
    const below = g.cols !== undefined && g.size[0] === 1 && arcs.has(g.id);
    if (g.cols && !below) y += 12;
    if (g.look === 'house') y += ROOF;
    if (g.look === 'bars') y += BAR_ROOM - row;
    y += rise * (g.size[1] - 1);
    placed.push({ ...g, y, titleY, titleLines: lines, row, rise, below });
    // Marks belong to the grid above them.
    y += row * g.size[0] + (onLine(g.look) ? 22 : below ? 21 : layout.grids?.[i + 1]?.look === 'marks' ? 1 : 9);
  }
  return { placed, height: y };
}

/** A long title takes a second line rather than smaller letters. */
function titleLines(title: string, most = 54): string[] {
  if (title.length <= most) return [title];
  const cut = title.lastIndexOf(' ', Math.max(most, title.length / 2));
  return [title.slice(0, cut), title.slice(cut + 1)];
}

interface BoardProps {
  layout: BoardLayout;
  board: BoardState;
  /** Names of the grids that have an arrow within one row somewhere in this case. */
  arcs: Set<string>;
  /** Shows a question mark instead of the value being filled. */
  hidden?: boolean;
  label: string;
}

/** Draws tables, the graph above them, and arrows from the boxes that are read to the one being filled. */
export default function Board({ layout, board, arcs, hidden, label }: BoardProps) {
  const layouts = layout.grids ?? [];
  const columns = Math.max(1, ...layouts.filter((g) => !onLine(g.look)).map((g) => g.size[1]));
  const headWidth = Math.min(116, Math.max(0, ...layouts.flatMap((g) => g.heads ?? []).map((h) => h.length * 6.1 + 8)));
  const cell = Math.min(42, (WIDTH - headWidth - 4) / columns);
  const left = headWidth + (WIDTH - headWidth - cell * columns) / 2;

  const { placed, height } = stack(layout, arcs);

  const byName = new Map(placed.map((g) => [g.id, g]));
  const topOf = (g: Placed, r: number, c: number) => g.y + r * g.row - c * g.rise;
  const centre = ([name, r, c]: [string, number, number]) => {
    const g = byName.get(name)!;
    return { x: left + c * cell + (cell * span(g, r, c)) / 2, y: topOf(g, r, c) + g.row / 2, top: topOf(g, r, c) + 1 };
  };

  return (
    <svg
      viewBox={`0 0 ${WIDTH} ${Math.ceil(height)}`}
      role="img"
      aria-label={label}
      className="w-full max-w-xl mx-auto block font-mono select-none"
    >
      {layout.graph && board.graph && <Graph layout={layout.graph} state={board.graph} />}
      {placed.map((g, i) => onLine(g.look) ? (
        <OnLine key={g.id} grid={g} state={board.grids[i]} />
      ) : (
        <Grid
          key={g.id}
          grid={g}
          state={board.grids[i]}
          left={left}
          cell={cell}
          now={board.now?.[0] === g.id ? [board.now[1], board.now[2]] : undefined}
          hidden={hidden}
          topOf={topOf}
        />
      ))}
      {board.links.map((link) => {
        const [from, to, tone] = link;
        const a = centre(from);
        const b = centre(to);
        const arc = isArc(link, byName.get(from[0])!.size[0]);
        const sameGrid = from[0] === to[0];
        const near = sameGrid && Math.abs(from[1] - to[1]) < 2 && Math.abs(from[2] - to[2]) < 2;
        return <Arrow key={`${from}>${to}>${board.now ?? ''}`} a={a} b={b} arc={arc} near={near} faint={!sameGrid} tone={tone} />;
      })}
    </svg>
  );
}

type Point = { x: number; y: number; top: number };

interface ArrowProps {
  a: Point;
  b: Point;
  arc: boolean;
  /** Between touching boxes: a short arrow across their border, clear of the values. */
  near: boolean;
  /** Between two grids: it passes over other things, so it stays in the background. */
  faint: boolean;
  tone: BoardTone;
}

function Arrow({ a, b, arc, near, faint, tone }: ArrowProps) {
  let path: string;
  let end: { x: number; y: number };
  let angle: number;
  if (arc) {
    const middle = { x: (a.x + b.x) / 2, y: Math.min(a.top, b.top) - Math.min(38, 10 + Math.abs(b.x - a.x) * 0.22) };
    end = { x: b.x, y: b.top - 1 };
    path = `M${a.x} ${a.top} Q${middle.x} ${middle.y} ${end.x} ${end.y}`;
    angle = Math.atan2(end.y - middle.y, end.x - middle.x);
  } else if (near) {
    angle = Math.atan2(b.y - a.y, b.x - a.x);
    const middle = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
    const reach = 7.5;
    end = { x: middle.x + Math.cos(angle) * reach, y: middle.y + Math.sin(angle) * reach };
    path = `M${middle.x - Math.cos(angle) * reach} ${middle.y - Math.sin(angle) * reach} L${end.x} ${end.y}`;
  } else {
    angle = Math.atan2(b.y - a.y, b.x - a.x);
    // Kept further from the middle sideways than up and down, because the values are wider than tall.
    const start = { x: a.x + Math.cos(angle) * 13, y: a.y + Math.sin(angle) * 8.5 };
    end = { x: b.x - Math.cos(angle) * 13, y: b.y - Math.sin(angle) * 8.5 };
    path = `M${start.x} ${start.y} L${end.x} ${end.y}`;
  }
  const wing = (turn: number) =>
    `${(end.x - Math.cos(angle + turn) * 6.5).toFixed(1)},${(end.y - Math.sin(angle + turn) * 6.5).toFixed(1)}`;
  const colour = LINE[tone] ?? 'stroke-white/60 fill-white/60';
  return (
    <g className={`${colour} ${faint ? 'opacity-50' : ''}`}>
      <path d={path} fill="none" strokeWidth={1.8} pathLength={1} className="arrow-draw" />
      <polygon points={`${end.x},${end.y} ${wing(0.5)} ${wing(-0.5)}`} stroke="none" className="arrow-head" />
    </g>
  );
}

interface GridProps {
  grid: Placed;
  state: BoardGrid;
  left: number;
  cell: number;
  now?: [number, number];
  hidden?: boolean;
  topOf: (g: Placed, r: number, c: number) => number;
}

function Grid({ grid, state, left, cell, now, hidden, topOf }: GridProps) {
  const { look, row, cols, heads } = grid;
  const gaps = new Set(grid.gaps?.map(([r, c]) => `${r},${c}`));
  const emptyRow = (r: number) => state.rows[r].every((_, c) => gaps.has(`${r},${c}`));
  const emptyColumn = (c: number) => state.rows.every((_, r) => gaps.has(`${r},${c}`));
  const longestHead = Math.max(1, ...(cols ?? []).map((c) => c.length));
  const highest = look === 'bars' ? Math.max(1, ...state.rows[0].map((v) => Math.abs(Number(v)) || 0)) : 1;

  return (
    <g>
      {grid.titleLines.map((line, i) => (
        <text key={i} x={2} y={grid.titleY + i * 13} fontSize={fit(line, WIDTH - 4, 10.5)} className="fill-white/70">
          {line}
        </text>
      ))}
      {cols?.map((name, c) => emptyColumn(c) ? null : (
        <text
          key={c}
          x={left + c * cell + cell / 2}
          y={grid.below ? grid.y + row + 11 : grid.y - 4 - (look === 'house' ? ROOF : 0) - (look === 'bars' ? BAR_ROOM - row : 0)}
          textAnchor="middle"
          fontSize={Math.min(10, (cell - 2) / (longestHead * 0.62))}
          className={now?.[1] === c ? 'fill-yellow-300' : 'fill-white/60'}
        >
          {name}
        </text>
      ))}
      {heads?.map((name, r) => emptyRow(r) ? null : (
        <text
          key={r}
          x={left - 5}
          y={topOf(grid, r, 0) + row / 2 + 3.5}
          textAnchor="end"
          fontSize={fit(name, 110, 10)}
          className={now?.[0] === r ? 'fill-yellow-300' : 'fill-white/60'}
        >
          {name}
        </text>
      ))}
      {state.rows.map((values, r) =>
        values.map((value, c) => {
          if (gaps.has(`${r},${c}`)) return null;
          const x = left + c * cell;
          const wide = cell * span(grid, r, c);
          const top = topOf(grid, r, c);
          const tone = state.tones[`${r},${c}`];
          const fill = tone ? FILL[tone] : PLAIN;
          const isNow = now?.[0] === r && now[1] === c;
          const shown = isNow && hidden ? '?' : value;
          const dim = tone === 'out' ? 'fill-white/40' : 'fill-white';
          const from = state.moves?.[`${r},${c}`];
          const glide = from && {
            className: 'box-glide',
            style: { '--dx': `${(from[1] - c) * cell}px`, '--dy': `${topOf(grid, from[0], from[1]) - top}px` } as CSSProperties,
          };
          if (look === 'marks') {
            const ink = state.ink?.[`${r},${c}`];
            return value === '' ? null : (
              <g key={`${r},${c},${from ?? ''}`} {...glide}>
                <text x={x + cell / 2} y={top + 11} textAnchor="middle" fontSize={fit(value, cell, 11)} className={(ink && TEXT[ink]) || 'fill-white/80'}>
                  {value}
                </text>
              </g>
            );
          }
          if (look === 'bars') {
            const ground = top + row;
            const height = Math.max(2, (Math.abs(Number(value)) / highest) * (BAR_ROOM - 16));
            return (
              <g key={`${r},${c},${from ?? ''}`} {...glide}>
                <rect x={x + cell * 0.18} width={cell * 0.64} y={ground - height} height={height} className={fill} />
                <text x={x + cell / 2} y={ground - height - 4} textAnchor="middle" fontSize={fit(value, cell, 11)} className={dim}>
                  {value}
                </text>
              </g>
            );
          }
          return (
            <g key={`${r},${c},${from ?? ''}`} {...glide}>
              {look === 'stairs' && c > 0 && (
                <rect x={x + 1} y={top + row - 1} width={cell - 2} height={c * grid.rise} className="fill-white/10" />
              )}
              {look === 'house' && (
                <polygon points={`${x + 1},${top + 1} ${x + cell / 2},${top - ROOF + 1} ${x + cell - 1},${top + 1}`} className={fill} />
              )}
              {look === 'round' ? (
                <ellipse cx={x + cell / 2} cy={top + row / 2} rx={Math.min(cell, 38) / 2 - 1.5} ry={row / 2 - 1.5} className={fill} />
              ) : (
                <rect x={x + 1} y={top + 1} width={wide - 2} height={row - 2} className={fill} />
              )}
              <text
                key={String(shown)}
                x={x + wide / 2}
                y={top + row / 2 + 4.2}
                textAnchor="middle"
                fontSize={fit(shown, wide - 5, 13)}
                className={`${dim} ${isNow ? 'box-pop font-bold' : ''}`}
              >
                {shown}
              </text>
            </g>
          );
        }),
      )}
      {look === 'sudoku' &&
        [0, 1, 2, 3].map((k) => (
          <g key={k} className="stroke-white/70" strokeWidth={1.6}>
            <line x1={left + k * 3 * cell} x2={left + k * 3 * cell} y1={grid.y} y2={grid.y + 9 * row} />
            <line x1={left} x2={left + 9 * cell} y1={grid.y + k * 3 * row} y2={grid.y + k * 3 * row} />
          </g>
        ))}
      {state.area && look === 'bars' && (
        <rect
          key={state.area.join()}
          x={left + state.area[0] * cell + 1}
          width={(state.area[1] - state.area[0] + 1) * cell - 2}
          y={grid.y + row - (state.area[2] / highest) * (BAR_ROOM - 16)}
          height={Math.max(2, (state.area[2] / highest) * (BAR_ROOM - 16))}
          strokeWidth={1.8}
          strokeDasharray="5 3"
          className="box-pop fill-green-400/20 stroke-green-300"
        />
      )}
    </g>
  );
}

/** Intervals as bars, or buildings, over a number line. */
function OnLine({ grid, state }: { grid: Placed; state: BoardGrid }) {
  const axis = grid.axis ?? [0, 1];
  const isCity = grid.look === 'city';
  const low = axis[0];
  const high = axis[axis.length - 1];
  const from = isCity ? 26 : 14;
  const at = (value: number) => from + ((value - low) / Math.max(1, high - low)) * (WIDTH - 14 - from);
  const ground = grid.y + grid.row * grid.size[0];
  // A number that would touch the one before it is left out.
  const written = axis.reduce<number[]>((kept, v) => {
    const last = kept[kept.length - 1];
    const room = kept.length === 0 || at(v) - at(last) > (String(v).length + String(last).length) * 3 + 3;
    return room ? [...kept, v] : kept;
  }, []);
  const heights = isCity ? [...new Set(state.rows.map((r) => Number(r[2]) || 0))].sort((a, b) => a - b) : [];
  const top = Math.max(1, ...heights);
  const up = (height: number) => ground - (height / top) * (CITY - 8);
  const outline = state.path && [
    `M ${at(low)} ${ground}`,
    ...state.path.map(([x, height]) => `H ${at(x)} V ${up(height)}`),
    ...(state.at !== undefined ? [`H ${at(state.at)}`] : []),
  ].join(' ');

  return (
    <g>
      {grid.titleLines.map((line, i) => (
        <text key={i} x={2} y={grid.titleY + i * 13} fontSize={fit(line, WIDTH - 4, 10.5)} className="fill-white/70">
          {line}
        </text>
      ))}
      <line x1={at(low)} x2={at(high)} y1={ground + 2} y2={ground + 2} className="stroke-white/50" />
      {axis.map((v) => <line key={v} x1={at(v)} x2={at(v)} y1={ground} y2={ground + 5} className="stroke-white/50" />)}
      {written.map((v) => (
        <text key={v} x={at(v)} y={ground + 15} textAnchor="middle" fontSize={9.5} className="fill-white/70">
          {v}
        </text>
      ))}
      {heights.filter((h) => h > 0).map((h) => (
        <text key={h} x={from - 5} y={up(h) + 3} textAnchor="end" fontSize={9} className="fill-white/60">
          {h}
        </text>
      ))}
      {state.rows.map((row, r) => {
        const [start, end, height] = row;
        if (start === '') return null;
        const x = at(Number(start));
        const width = at(Number(end)) - x;
        const tone = state.tones[`${r},0`];
        const fill = tone ? FILL[tone] : PLAIN;
        if (isCity) return <rect key={r} x={x} width={width} y={up(Number(height))} height={ground - up(Number(height))} className={fill} />;
        const y = grid.y + r * grid.row;
        const label = `${start}–${end}`;
        const inside = width > label.length * 6 + 4;
        const comes = state.moves?.[`${r},0`];
        const right = at(Number(end)) + label.length * 6 + 8 < WIDTH;
        return (
          <g
            key={`${r},${comes ?? ''}`}
            {...(comes && { className: 'box-glide', style: { '--dx': '0px', '--dy': `${(comes[0] - r) * grid.row}px` } as CSSProperties })}
          >
            <rect x={x} width={Math.max(3, width)} y={y + 2} height={grid.row - 4} rx={3} className={`${fill} span-bar`} />
            <text
              x={inside ? x + width / 2 : right ? x + width + 5 : x - 5}
              y={y + grid.row / 2 + 3.8}
              textAnchor={inside ? 'middle' : right ? 'start' : 'end'}
              fontSize={10.5}
              className={tone === 'out' ? 'fill-white/40' : 'fill-white'}
            >
              {label}
            </text>
          </g>
        );
      })}
      {outline && <path d={outline} fill="none" strokeWidth={2.4} className="stroke-green-300" />}
      {state.at !== undefined && (
        <line x1={at(state.at)} x2={at(state.at)} y1={grid.y - 2} y2={ground + 4} strokeWidth={1.6} strokeDasharray="4 3" className="stroke-yellow-300" />
      )}
    </g>
  );
}

type Spot = { x: number; y: number };

/** An arrow head that touches the border of the node it points at. */
function Head({ from, to, width, tall }: { from: Spot; to: Spot; width: number; tall: number }) {
  const angle = Math.atan2(to.y - from.y, to.x - from.x);
  const cos = Math.abs(Math.cos(angle));
  const sin = Math.abs(Math.sin(angle));
  // A node is a box with round ends: across its flat sides, or else through one of the ends.
  const flat = tall / 2 / Math.max(sin, 0.01);
  const back = 1 + (flat * cos <= (width - tall) / 2 ? flat : ((width - tall) / 2) * cos + tall / 2);
  const at = (far: number, turn: number) =>
    `${(to.x - Math.cos(angle) * back - Math.cos(angle + turn) * far).toFixed(1)},${(to.y - Math.sin(angle) * back - Math.sin(angle + turn) * far).toFixed(1)}`;
  return <polygon points={`${at(0, 0)} ${at(9, 0.42)} ${at(9, -0.42)}`} stroke="none" />;
}

const GLIDE_MS = 450;

type Glider = Spot & { hidden: boolean };

/** Nodes that got a new place move there, and their lines with them. */
function useGlide(target: Glider[]): Spot[] {
  const [shown, setShown] = useState(target);
  const last = useRef(target);
  const goal = JSON.stringify(target);
  useEffect(() => {
    const to: Glider[] = JSON.parse(goal);
    const from = last.current;
    if (JSON.stringify(from) === goal) return;
    const still = from.length !== to.length || window.matchMedia?.('(prefers-reduced-motion: reduce)').matches !== false;
    const start = performance.now();
    let frame = 0;
    const move = (now: number) => {
      const t = still ? 1 : Math.min(1, Math.max(0, (now - start) / GLIDE_MS));
      const eased = t * t * (3 - 2 * t);
      last.current = to.map((spot, i) =>
        t === 1 || from[i].hidden ? spot : { ...spot, x: from[i].x + (spot.x - from[i].x) * eased, y: from[i].y + (spot.y - from[i].y) * eased },
      );
      setShown(last.current);
      if (t < 1) frame = requestAnimationFrame(move);
    };
    frame = requestAnimationFrame(move);
    return () => cancelAnimationFrame(frame);
  }, [goal]);
  // What was hidden appears in its place at once. It has no way to go.
  return shown.length === target.length ? shown.map((spot, i) => (spot.hidden ? target[i] : spot)) : target;
}

function Graph({ layout, state }: { layout: GraphLayout; state: GraphState }) {
  const { edges, height, chain } = layout;
  const nodes = layout.nodes.map(([x, y, label], i): GraphLayout['nodes'][number] => [
    ...(state.at?.[i] ?? ([x, y] as [number, number])),
    state.labels?.[i] ?? label,
  ]);
  // The closest two nodes on one level decide how wide a node may be.
  const levels = new Map<number, number[]>();
  // Where nodes move, one may take the place of another that is gone.
  for (const [x, y] of nodes.filter((_, i) => !state.at || state.tones[i] !== 'hide')) levels.set(y, [...(levels.get(y) ?? []), x].sort((p, q) => p - q));
  const longest = Math.max(1, ...nodes.map(([, , label]) => label.length));
  const wanted = Math.max(26, longest * 6.6 + 10);
  // The names under the first and the last node of a list need room, too.
  const side = Math.max(Math.min(wanted, 60) / 2 + 3, chain ? 20 : 0);
  const usable = WIDTH - 2 * side;
  let gap = WIDTH;
  for (const xs of levels.values()) for (let i = 1; i < xs.length; i++) gap = Math.min(gap, (xs[i] - xs[i - 1]) * usable);
  // In a linked list all nodes have the same size in every step, and the arrows need room between them.
  const width = Math.min(wanted, Math.max(14, chain ? usable / Math.max(1, chain.slots - 1) - 15 : gap - 2));
  const tall = Math.min(26, Math.max(18, width));
  const subLines = chain ? chain.lines : Object.keys(state.subs).length > 0 ? 1 : 0;
  const goal = nodes.map(([x, y], i) => ({ x: side + x * usable, y: tall / 2 + 2 + y * (height - tall - 6 - subLines * 12), hidden: state.tones[i] === 'hide' }));
  const spots = useGlide(goal);
  const at = (i: number) => spots[i];
  // In a linked list, an arrow that would run through other nodes goes over them in a bow.
  const isBow = (from: number, to: number) =>
    chain !== undefined &&
    goal[from].y === goal[to].y &&
    goal.some(({ x, y }, i) => state.tones[i] !== 'hide' && y === goal[from].y && (x - goal[from].x) * (x - goal[to].x) < 0);

  // Two directed edges between the same nodes run side by side instead of on top of each other.
  const pairs = new Set(edges.filter((_, i) => !chain || state.edgeTones[i] !== 'hide').map(([from, to]) => `${from}>${to}`));
  const ends = (from: number, to: number): [Spot, Spot] => {
    const a = at(from);
    const b = at(to);
    if (layout.directed !== 'all' || !pairs.has(`${to}>${from}`)) return [a, b];
    const length = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    const aside = { x: (-(b.y - a.y) / length) * 6, y: ((b.x - a.x) / length) * 6 };
    return [
      { x: a.x + aside.x, y: a.y + aside.y },
      { x: b.x + aside.x, y: b.y + aside.y },
    ];
  };

  return (
    <g>
      {edges.map(([from, to], i) => {
        const tone = state.edgeTones[i];
        if (tone === 'hide') return null;
        const [a, b] = ends(from, to);
        const strong = tone && tone !== 'out';
        const colour = tone === 'out' ? 'stroke-white/15 fill-white/25' : (tone && LINE[tone]) || 'stroke-white/40 fill-white/60';
        if (isBow(from, to)) {
          const top = { x: (a.x + b.x) / 2, y: a.y - tall / 2 - Math.min(44, 12 + Math.abs(b.x - a.x) * 0.2) };
          const end = { x: b.x, y: b.y - tall / 2 - 1 };
          const angle = Math.atan2(end.y - top.y, end.x - top.x);
          const wing = (turn: number) => `${(end.x - Math.cos(angle + turn) * 9).toFixed(1)},${(end.y - Math.sin(angle + turn) * 9).toFixed(1)}`;
          return (
            <g key={i} className={colour}>
              <path d={`M${a.x} ${a.y - tall / 2} Q${top.x} ${top.y} ${end.x} ${end.y}`} fill="none" strokeWidth={strong ? 2.4 : 1} />
              <polygon points={`${end.x},${end.y} ${wing(0.42)} ${wing(-0.42)}`} stroke="none" />
            </g>
          );
        }
        return (
          <g key={i} className={colour}>
            <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} strokeWidth={strong ? 2.4 : 1} />
            {(layout.directed === 'all' || (layout.directed === 'used' && strong)) && <Head from={a} to={b} width={width} tall={tall} />}
          </g>
        );
      })}
      {/* After every line, so that no line crosses a label. */}
      {edges.map(([from, to, text], i) => {
        if (!text || state.edgeTones[i] === 'hide') return null;
        const [a, b] = ends(from, to);
        // A little off the middle, so that the labels of crossing edges do not cover each other.
        const label = { x: a.x + (b.x - a.x) * 0.42, y: a.y + (b.y - a.y) * 0.42 };
        return (
          <g key={i}>
            <rect x={label.x - text.length * 3.3 - 2} y={label.y - 7} width={text.length * 6.6 + 4} height={13} className="fill-black" />
            <text x={label.x} y={label.y + 3.5} textAnchor="middle" fontSize={10} className="fill-white/80">
              {text}
            </text>
          </g>
        );
      })}
      {nodes.map(([, , label], i) => {
        const { x, y } = at(i);
        const tone = state.tones[i];
        if (tone === 'hide') return null;
        return (
          <g key={i} className={tone === 'now' ? 'box-pop' : ''}>
            <rect x={x - width / 2} y={y - tall / 2} width={width} height={tall} rx={tall / 2} className="fill-black" />
            <rect
              x={x - width / 2}
              y={y - tall / 2}
              width={width}
              height={tall}
              rx={tall / 2}
              className={tone ? FILL[tone] : 'fill-white/10 stroke-white/50'}
            />
            <text
              x={x}
              y={y + 4}
              textAnchor="middle"
              fontSize={fit(label, width - 6, 12)}
              className={tone === 'out' ? 'fill-white/40' : 'fill-white'}
            >
              {label}
            </text>
            {state.subs[i] && (
              <text y={y + tall / 2 + 11} textAnchor="middle" fontSize={9.5} strokeWidth={4} paintOrder="stroke" className="fill-white/80 stroke-black">
                {state.subs[i].split('\n').map((line, k) => (
                  <tspan key={k} x={x} dy={k ? 11 : 0}>
                    {line}
                  </tspan>
                ))}
              </text>
            )}
          </g>
        );
      })}
    </g>
  );
}
