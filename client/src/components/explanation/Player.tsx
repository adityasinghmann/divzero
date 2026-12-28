import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react';
import Board from './Board';
import Picture from './Picture';
import { LANGUAGES, savedLanguage, saveLanguage, type Language } from '../../lib/languages';
import {
  blocksInLines,
  describePicture,
  gridsWithArcs,
  indexRange,
  legendOf,
  linesOfBlock,
  nextStepOf,
  stepDuration,
  stepShows,
  tokenize,
  type BoardTone,
  type CodeBlock,
  type Explanation,
  type TokenKind,
} from '../../lib/explanations';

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

const INK: Partial<Record<BoardTone | '', string>> = {
  now: 'text-yellow-300 font-bold',
  a: 'text-sky-300 font-bold',
  b: 'text-fuchsia-300 font-bold',
  c: 'text-orange-300 font-bold',
  good: 'text-green-300 font-bold',
  bad: 'text-red-300',
};
const SWATCH: Partial<Record<BoardTone, string>> = {
  now: 'bg-yellow-400/40 border-yellow-300',
  a: 'bg-sky-500/40 border-sky-300',
  b: 'bg-fuchsia-500/40 border-fuchsia-300',
  c: 'bg-orange-500/40 border-orange-300',
  base: 'bg-white/20 border-white/60',
  good: 'bg-green-500/40 border-green-300',
  bad: 'bg-red-500/40 border-red-300',
  out: 'bg-white/5 border-white/20',
  wall: 'bg-white/35 border-white/40',
};

function Formula({ parts }: { parts: [string, BoardTone | ''][] }) {
  return parts.map(([text, tone], i) => (
    <span key={i} className={INK[tone] ?? ''}>
      {text}
    </span>
  ));
}

function Heading({ children }: { children: string }) {
  return <h3 className="font-mono text-xs text-white/60 tracking-widest mb-2">{children}</h3>;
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
  // In the quiz, a step with a question waits for an answer: an option, or 'shown' for giving up.
  const [quiz, setQuiz] = useState(false);
  const [answer, setAnswer] = useState<number | 'shown' | null>(null);
  const codeRef = useRef<HTMLDivElement>(null);

  const current = cases[caseIndex];
  const step = current.steps[stepIndex];
  const last = current.steps.length - 1;
  const range = useMemo(() => indexRange(current.steps), [current]);
  const pointerRows = Math.max(1, ...current.steps.map((s) => Object.keys(s.state.pointers).length));
  const arcs = useMemo(() => gridsWithArcs(current.steps, current.layout), [current]);
  const legend = useMemo(() => legendOf(current.steps, explanation.legend), [current, explanation.legend]);
  // Room for the longest formula of the case, so that the buttons below stay where they are.
  const formulaLength = Math.max(0, ...current.steps.map((s) => (s.state.formula ?? []).reduce((n, [t]) => n + t.length, 0)));
  const hasQuestions = cases.some((c) => c.steps.some((s) => s.ask));
  const waiting = quiz && step.ask !== undefined && answer === null;
  // While a question is open: the same table with the new value covered, or else the step before.
  const covered = waiting && step.state.board?.now !== undefined;
  const before = step.ask?.state ?? current.steps[Math.max(0, stepIndex - 1)].state;
  const state = waiting && !covered ? before : step.state;
  const { source, blocks: lineBlocks, note } = explanation.code[language];
  const lines = useMemo(() => source.split('\n').map((l) => tokenize(l, language)), [source, language]);

  useEffect(() => {
    if (!playing || waiting) return;
    const timer = setTimeout(() => {
      setStepIndex(stepIndex + 1);
      setAnswer(null);
      if (stepIndex + 1 >= last) setPlaying(false);
    }, stepDuration(step, speed));
    return () => clearTimeout(timer);
  }, [playing, waiting, stepIndex, last, step, speed]);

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
    setAnswer(null);
    setStepIndex(Math.max(0, Math.min(last, index)));
  };

  const togglePlay = () => {
    setPicked(null);
    setAnswer(null);
    if (!playing && stepIndex === last) setStepIndex(0);
    setPlaying(!playing);
  };

  const pickCase = (index: number) => {
    setPlaying(false);
    setPicked(null);
    setAnswer(null);
    setCaseIndex(index);
    setStepIndex(0);
  };

  const pickLine = (line: number) => {
    const block = lineBlocks[line];
    if (block < 0 || !document.getSelection()?.isCollapsed) return;
    setPlaying(false);
    setPicked([block]);
    const target = nextStepOf(current.steps, block, stepIndex);
    if (target < 0) return;
    setAnswer(null);
    setStepIndex(target);
  };

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.target instanceof HTMLInputElement || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    e.preventDefault();
    goTo(stepIndex + (e.key === 'ArrowRight' ? 1 : -1));
  };

  const explained = picked ?? (step.block >= 0 ? [step.block] : []);
  const running = step.block >= 0 && !waiting ? linesOfBlock(explanation.code[language], step.block) : [];
  const chosen = typeof answer === 'number' ? step.ask?.options[answer] : undefined;

  return (
    <div className="flex flex-col gap-6 px-5 py-4" onKeyDown={onKeyDown}>
      {explanation.plain && (
        <section>
          <Heading>IN PLAIN WORDS</Heading>
          <p className="text-sm text-white/80 leading-relaxed">{explanation.plain}</p>
        </section>
      )}

      {explanation.slow && (
        <section>
          <Heading>THE OBVIOUS WAY</Heading>
          <p className="text-sm text-white/80 leading-relaxed">{explanation.slow}</p>
        </section>
      )}

      <section>
        <Heading>IDEA</Heading>
        <p className="text-sm text-white/80 leading-relaxed">{explanation.idea}</p>
        <p className="font-mono text-xs text-white/60 mt-3">
          TIME {explanation.time} · SPACE {explanation.space}
        </p>
      </section>

      {explanation.recipe && (
        <section>
          <Heading>THE RECIPE</Heading>
          <ol className="flex flex-col gap-2 text-sm leading-relaxed">
            {explanation.recipe.map(([question, reply], i) => (
              <li key={question} className="flex gap-3">
                <span aria-hidden="true" className="font-mono text-xs text-yellow-300 pt-1">
                  {i + 1}
                </span>
                <span>
                  <b className="block text-white/60 text-xs font-normal">{question}</b>
                  <span className="text-white/90">{reply}</span>
                </span>
              </li>
            ))}
          </ol>
          {explanation.rule && (
            <p className="font-mono text-xs leading-6 border border-white/20 bg-white/5 px-3 py-2 mt-3 break-words">
              <Formula parts={explanation.rule} />
            </p>
          )}
        </section>
      )}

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

        {hasQuestions && (
          <button
            onClick={() => {
              setQuiz(!quiz);
              setAnswer(null);
            }}
            aria-pressed={quiz}
            className={`${chip(quiz)} mb-3`}
          >
            {quiz ? 'QUIZ IS ON: GUESS BEFORE YOU SEE' : '? QUIZ ME'}
          </button>
        )}

        <div className="border border-white/20 px-2 pt-3 pb-2">
          {/* Keyed by input: a new one starts in place instead of morphing out of the old. */}
          {view === 'board' && current.layout && state.board ? (
            <Board
              key={caseIndex}
              layout={current.layout}
              board={state.board}
              arcs={arcs}
              hidden={covered}
              label={describePicture(state, current.layout, covered)}
            />
          ) : (
            <Picture key={caseIndex} view={view === 'bars' ? 'bars' : 'cells'} state={state} range={range} pointerRows={pointerRows} />
          )}
          {formulaLength > 0 && (
            <p
              className="font-mono text-[13px] leading-6 px-2 pt-2 box-content break-words"
              style={{ minHeight: 24 * Math.ceil(formulaLength / 33) }}
            >
              {!waiting && step.state.formula && <Formula parts={step.state.formula} />}
            </p>
          )}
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

        {/* Texts differ in length, so they come after the buttons: those must not move under a finger. */}
        <div className="text-sm leading-relaxed min-h-[5.5rem] pt-3" aria-live={playing && !quiz ? 'off' : 'polite'}>
          {waiting && step.ask ? (
            <>
              <p className="text-yellow-300">{step.ask.q}</p>
              <div className="flex flex-wrap gap-2 mt-3">
                {step.ask.options.map(([option], i) => (
                  <button key={option} onClick={() => setAnswer(i)} className={`${control} text-sm`}>
                    {option}
                  </button>
                ))}
                <button onClick={() => setAnswer('shown')} className={chip(false)}>
                  SHOW ME
                </button>
              </div>
            </>
          ) : (
            <>
              {quiz && chosen && (
                <p className={`mb-1.5 ${answer === step.ask?.right ? 'text-green-300' : 'text-red-300'}`}>
                  <b>{answer === step.ask?.right ? '✓ Right. ' : `✗ Not ${chosen[0]}. `}</b>
                  {chosen[1]}
                </p>
              )}
              <p>{step.text}</p>
            </>
          )}
        </div>
        <div className="flex flex-wrap gap-x-5 gap-y-1 font-mono mt-1 text-xs">
          {Object.entries(waiting ? before.values : step.state.values).map(([name, value]) => (
            <span key={name} className="text-white/60">
              {name} <b className="text-white">{value}</b>
            </span>
          ))}
          {state.out && (
            <span className="text-white/60">
              {view === 'board' ? 'written out' : 'output'} <b className="text-white">{state.out.join(' | ') || 'none yet'}</b>
            </span>
          )}
        </div>
        {legend.length > 0 && (
          <ul aria-label="Colours" className="flex flex-wrap gap-x-4 gap-y-1 mt-3 text-xs text-white/60">
            {legend.map(({ tones, text }) => (
              <li key={text} className="flex items-center gap-1.5">
                {tones.map((t) => (
                  <span key={t} aria-hidden="true" className={`w-3 h-3 border ${SWATCH[t]}`} />
                ))}
                {text}
              </li>
            ))}
          </ul>
        )}

        {stepIndex === last && !waiting && caseIndex + 1 < cases.length && (
          <button
            onClick={() => pickCase(caseIndex + 1)}
            className="font-mono text-xs bg-white text-black px-4 py-2 mt-3 hover:bg-white/80 transition-colors cursor-pointer"
          >
            NEXT: {cases[caseIndex + 1].label.toUpperCase()} →
          </button>
        )}

        {running.length > 0 && (
          <div className="border-l-2 border-yellow-400 bg-yellow-400/10 mt-3 px-3 py-2 overflow-x-auto" role="region" aria-label="Code running now" tabIndex={0}>
            <p className="font-mono text-[10px] text-white/60 tracking-widest mb-1">RUNNING NOW · {blocks[step.block].title.toUpperCase()}</p>
            <pre className="font-mono text-xs leading-5">
              {running.map((line, i) => (
                <div key={i}>
                  {tokenize(line, language).map((t, k) => (
                    <span key={k} className={TOKEN[t.kind]}>
                      {t.text}
                    </span>
                  ))}
                </div>
              ))}
            </pre>
          </div>
        )}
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
        </p>

        <div ref={codeRef} role="region" aria-label="Solution" tabIndex={0} className="border border-white/20 py-2 overflow-x-auto">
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
        {explanation.smaller && (
          <p className="text-sm text-white/80 leading-relaxed mt-3">
            <b className="text-sky-300 font-mono text-xs">LESS MEMORY </b>
            {explanation.smaller}
          </p>
        )}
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
