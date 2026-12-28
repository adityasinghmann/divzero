import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react';
import Picture from './Picture';
import {
  LANGUAGES,
  blocksInLines,
  indexRange,
  nextStepOf,
  stepDuration,
  stepShows,
  tokenize,
  type CodeBlock,
  type Explanation,
  type Language,
  type TokenKind,
} from '../../lib/explanations';

const LANGUAGE_KEY = 'divzero.explanation.language';
const SPEEDS = [1, 1.5, 2, 0.5];

const chip = (on: boolean) =>
  `font-mono text-xs px-2.5 py-1.5 border transition-colors cursor-pointer ${
    on ? 'bg-white text-black border-white' : 'text-white/70 border-white/20 hover:border-white/60'
  }`;
const control =
  'font-mono text-xs min-w-10 h-9 px-3 border border-white/30 hover:bg-white hover:text-black transition-colors cursor-pointer disabled:opacity-30 disabled:cursor-not-allowed disabled:hover:bg-transparent disabled:hover:text-white';

const TOKEN: Record<TokenKind, string> = {
  plain: '',
  keyword: 'text-sky-300',
  string: 'text-green-300',
  number: 'text-yellow-200',
  comment: 'text-white/50',
};

// Storage can be blocked by the browser; the choice is then simply not remembered.
function savedLanguage(): Language {
  try {
    const saved = localStorage.getItem(LANGUAGE_KEY);
    return LANGUAGES.find((l) => l.id === saved)?.id ?? 'cpp';
  } catch {
    return 'cpp';
  }
}

function saveLanguage(language: Language) {
  try {
    localStorage.setItem(LANGUAGE_KEY, language);
  } catch {
    // see savedLanguage
  }
}

export default function Player({ explanation }: { explanation: Explanation }) {
  const { blocks, cases, view } = explanation;
  const [language, setLanguage] = useState<Language>(savedLanguage);
  const [caseIndex, setCaseIndex] = useState(0);
  const [stepIndex, setStepIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  // Blocks the reader picked in the code; null follows the animation.
  const [picked, setPicked] = useState<number[] | null>(null);
  const codeRef = useRef<HTMLDivElement>(null);

  const current = cases[caseIndex];
  const step = current.steps[stepIndex];
  const last = current.steps.length - 1;
  const range = useMemo(() => indexRange(current.steps), [current]);
  const { source, blocks: lineBlocks, note } = explanation.code[language];
  const lines = useMemo(() => source.split('\n').map((l) => tokenize(l, language)), [source, language]);

  useEffect(() => {
    if (!playing) return;
    const timer = setTimeout(() => {
      setStepIndex(stepIndex + 1);
      if (stepIndex + 1 >= last) setPlaying(false);
    }, stepDuration(step, speed));
    return () => clearTimeout(timer);
  }, [playing, stepIndex, last, step, speed]);

  // Selecting lines, by mouse or by touch, explains every block they belong to.
  useEffect(() => {
    const lineOf = (node: Node | null) => {
      const element = node instanceof Element ? node : node?.parentElement;
      const row = element?.closest<HTMLElement>('[data-line]');
      return row && codeRef.current?.contains(row) ? Number(row.dataset.line) : null;
    };
    const onSelect = () => {
      const selection = document.getSelection();
      if (!selection || selection.isCollapsed) return;
      const from = lineOf(selection.anchorNode);
      const to = lineOf(selection.focusNode);
      if (from === null || to === null) return;
      const touched = blocksInLines(lineBlocks, from, to);
      if (touched.length === 0) return;
      setPlaying(false);
      setPicked(touched);
    };
    document.addEventListener('selectionchange', onSelect);
    return () => document.removeEventListener('selectionchange', onSelect);
  }, [lineBlocks]);

  const goTo = (index: number) => {
    setPlaying(false);
    setPicked(null);
    setStepIndex(Math.max(0, Math.min(last, index)));
  };

  const togglePlay = () => {
    setPicked(null);
    if (!playing && stepIndex === last) setStepIndex(0);
    setPlaying(!playing);
  };

  const pickCase = (index: number) => {
    setPlaying(false);
    setPicked(null);
    setCaseIndex(index);
    setStepIndex(0);
  };

  const pickLine = (line: number) => {
    const block = lineBlocks[line];
    if (block < 0 || !document.getSelection()?.isCollapsed) return;
    setPlaying(false);
    setPicked([block]);
    const target = nextStepOf(current.steps, block, stepIndex);
    if (target >= 0) setStepIndex(target);
  };

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.target instanceof HTMLInputElement || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    e.preventDefault();
    goTo(stepIndex + (e.key === 'ArrowRight' ? 1 : -1));
  };

  const explained = picked ?? [step.block];

  return (
    <div className="flex flex-col gap-6 px-5 py-4" onKeyDown={onKeyDown}>
      <section>
        <h3 className="font-mono text-xs text-white/50 tracking-widest mb-2">IDEA</h3>
        <p className="text-sm text-white/80 leading-relaxed">{explanation.idea}</p>
        <p className="font-mono text-xs text-white/60 mt-3">
          TIME {explanation.time} · SPACE {explanation.space}
        </p>
      </section>

      <section aria-label="Animation">
        <div className="flex flex-wrap gap-2 mb-2">
          {cases.map((c, i) => (
            <button key={c.label} onClick={() => pickCase(i)} aria-pressed={i === caseIndex} className={chip(i === caseIndex)}>
              {c.label}
            </button>
          ))}
        </div>
        <p className="text-xs text-white/60 leading-relaxed">{current.note}</p>
        <p className="font-mono text-xs text-white/60 mt-1 mb-3 break-words">{current.input}</p>

        <div className="border border-white/20 px-2 pt-3 pb-2">
          {/* Keyed by input: a new one starts in place instead of morphing out of the old. */}
          <Picture key={caseIndex} view={view} state={step.state} range={range} />
          <div className="flex flex-wrap gap-x-5 gap-y-1 min-h-5 px-2 font-mono text-xs">
            {Object.entries(step.state.values).map(([name, value]) => (
              <span key={name} className="text-white/60">
                {name} <b className="text-white">{value}</b>
              </span>
            ))}
            {step.state.out && (
              <span className="text-white/60">
                output <b className="text-white">{step.state.out.join(' | ') || 'none yet'}</b>
              </span>
            )}
          </div>
          <p
            className="text-sm leading-relaxed min-h-[4.5rem] px-2 pt-2"
            aria-live={playing ? 'off' : 'polite'}
          >
            {step.text}
          </p>
        </div>

        <div className="flex items-center gap-2 mt-3">
          <button onClick={() => goTo(stepIndex - 1)} disabled={stepIndex === 0} aria-label="Previous step" className={control}>
            ◀
          </button>
          <button onClick={togglePlay} className={`${control} w-20`}>
            {playing ? 'PAUSE' : stepIndex === last ? 'REPLAY' : 'PLAY'}
          </button>
          <button onClick={() => goTo(stepIndex + 1)} disabled={stepIndex === last} aria-label="Next step" className={control}>
            ▶
          </button>
          <input
            type="range"
            min={0}
            max={last}
            value={stepIndex}
            onChange={(e) => goTo(Number(e.target.value))}
            aria-label="Step"
            aria-valuetext={`Step ${stepIndex + 1} of ${last + 1}`}
            className="flex-1 min-w-0 accent-white cursor-pointer"
          />
          <span className="font-mono text-xs text-white/60 whitespace-nowrap">
            {stepIndex + 1}/{last + 1}
          </span>
          <button
            onClick={() => setSpeed(SPEEDS[(SPEEDS.indexOf(speed) + 1) % SPEEDS.length])}
            aria-label={`Speed ${speed} times`}
            className={`${control} w-14 px-0`}
          >
            {speed}×
          </button>
        </div>
      </section>

      <section aria-label="Code">
        <div className="flex items-center gap-2 mb-2">
          {LANGUAGES.map((l) => (
            <button
              key={l.id}
              onClick={() => {
                setLanguage(l.id);
                saveLanguage(l.id);
              }}
              aria-pressed={l.id === language}
              className={chip(l.id === language)}
            >
              {l.label}
            </button>
          ))}
          <CopyButton key={language} text={source} />
        </div>
        <p className="text-xs text-white/60 mb-2">
          Click a line to see it run, or select several to explain them together.
          {language !== 'cpp' && ' The judge accepts C++ only for now.'}
        </p>

        <div ref={codeRef} className="border border-white/20 py-2 overflow-x-auto">
          <div className="w-max min-w-full font-mono text-xs leading-5">
            {lines.map((tokens, i) => {
              const block = lineBlocks[i];
              const chosen = picked?.includes(block) ?? false;
              const lit = block === step.block ? 2 : stepShows(step, block) ? 1 : 0;
              const first = block >= 0 && lineBlocks[i - 1] !== block;
              return (
                <div
                  key={i}
                  data-line={i}
                  onClick={() => pickLine(i)}
                  className={`flex border-l-2 ${
                    lit === 2
                      ? 'bg-yellow-400/15 border-yellow-400'
                      : chosen
                        ? 'bg-white/10 border-white'
                        : lit === 1
                          ? 'bg-yellow-400/5 border-yellow-400/40'
                          : 'border-transparent'
                  } ${block >= 0 ? 'cursor-pointer hover:bg-white/10' : ''}`}
                >
                  {/* The same action for the keyboard: one stop per block. */}
                  {first ? (
                    <button
                      aria-label={`Line ${i + 1}: ${blocks[block].title}`}
                      className="w-9 shrink-0 pr-3 text-right text-white/50 select-none cursor-pointer"
                    >
                      {i + 1}
                    </button>
                  ) : (
                    <span className="w-9 shrink-0 pr-3 text-right text-white/50 select-none">{i + 1}</span>
                  )}
                  <span className="whitespace-pre pr-4">
                    {tokens.length === 0
                      ? ' '
                      : tokens.map((t, k) => (
                          <span key={k} className={TOKEN[t.kind]}>
                            {t.text}
                          </span>
                        ))}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
        {note && <p className="text-xs text-white/60 leading-relaxed mt-2">{note}</p>}
      </section>

      <section aria-label="Explanation" className="flex flex-col gap-3">
        {explained.map((i) => (
          <BlockCard key={i} block={blocks[i]} taken={blocks[i].fixed || nextStepOf(current.steps, i, 0) >= 0} />
        ))}
      </section>
    </div>
  );
}

function BlockCard({ block, taken }: { block: CodeBlock; taken: boolean }) {
  return (
    <div className="border border-white/20 px-4 py-3 text-sm leading-relaxed">
      <h4 className="font-mono text-xs font-bold mb-1.5">{block.title}</h4>
      <p className="text-white/80">{block.does}</p>
      {!taken && <p className="text-yellow-300 mt-1.5">This input never takes this branch.</p>}
      {block.why && (
        <p className="text-white/80 mt-1.5">
          <b className="text-green-400 font-mono text-xs">WHY </b>
          {block.why}
        </p>
      )}
      {block.without && (
        <p className="text-white/80 mt-1.5">
          <b className="text-red-400 font-mono text-xs">WATCH OUT </b>
          {block.without}
        </p>
      )}
    </div>
  );
}

function CopyButton({ text }: { text: string }) {
  const [state, setState] = useState<'COPY' | 'COPIED' | 'FAILED'>('COPY');
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setState('COPIED');
    } catch {
      setState('FAILED'); // clipboard access is refused outside HTTPS and by some browsers
    }
  };
  return (
    <button onClick={copy} aria-live="polite" className={`${chip(false)} ml-auto`}>
      {state}
    </button>
  );
}
