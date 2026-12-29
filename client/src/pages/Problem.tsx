import { useEffect, useState, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import type { OnMount } from '@monaco-editor/react';
import CodeEditor from '../components/editor/CodeEditor';
import Navbar from '../components/Navbar';
import SolutionPanel from '../components/explanation/SolutionPanel';
import { api, submissionWatchDeps } from '../lib/api';
import { watchSubmission, type ConnectionState, type SubmissionStatusView } from '../lib/submissions';
import { verdictFromStatus, type VerdictState } from '../lib/verdict';
import { hasExplanation } from '../lib/explanations';
import { loadDraft, saveDraft } from '../lib/drafts';
import {
  LANGUAGES,
  languageInfo,
  languageLabel,
  savedLanguage,
  saveLanguage,
  type Language,
} from '../lib/languages';
import { useAuth } from '../context/auth';

interface Problem {
  id: string;
  title: string;
  description: string;
  timeLimitMs: number;
  memoryLimitMb: number;
  difficulty: 'EASY' | 'MEDIUM' | 'HARD';
}

interface Test {
  id: string;
  input: string;
  correctOutput: string;
  sample: boolean;
}

// Non-admins receive sample tests only; admins receive every test.
interface ProblemDetails extends Problem {
  tests: Test[];
}

interface Submission {
  id: string;
  verdict: string;
  language: string;
  time: string;
}

const submissionsPath = (problemId: string) =>
  `/view-submissions?problemId=${encodeURIComponent(problemId)}`;

/**
 * Keyed by problem id so that moving between problems remounts the page: every piece of state
 * (problem, tests, verdict, editor contents) starts fresh, and the previous page's submission
 * stream is aborted by its unmount instead of writing into the new problem's view.
 */
export default function Problem() {
  const { id } = useParams<{ id: string }>();
  return <ProblemView key={id} />;
}

function ProblemView() {
  const { id } = useParams<{ id: string }>();
  const { token, user } = useAuth();
  const navigate = useNavigate();

  const [problem, setProblem] = useState<Problem | null>(null);
  const [tests, setTests] = useState<Test[]>([]);
  const [loadingProblem, setLoadingProblem] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [verdict, setVerdict] = useState<VerdictState>({ status: 'idle' });
  const [dialogOpen, setDialogOpen] = useState(false);
  const [showSolution, setShowSolution] = useState(false);
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  // The submission whose verdict is being awaited; its stream lives exactly as long as this is set.
  const [activeSubmissionId, setActiveSubmissionId] = useState<string | null>(null);
  const [connection, setConnection] = useState<ConnectionState>('live');

  const [language, setLanguage] = useState<Language>(savedLanguage);
  // Until the editor is up there is no code of the user's to submit, only the starter.
  const [editorReady, setEditorReady] = useState(false);
  const editorRef = useRef<Parameters<OnMount>[0] | null>(null);
  // Cleared on unmount so a submit response that arrives late does not update a dead page.
  const mountedRef = useRef(true);
  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const fetchSubmissions = useCallback(async () => {
    if (!id || !user || !mountedRef.current) return;
    const res = await api.get<Submission[]>(submissionsPath(id), token);
    if (res.ok && mountedRef.current) setSubmissions(res.data);
  }, [id, user, token]);

  // Read through a ref so a new fetchSubmissions identity does not restart an open stream.
  const fetchSubmissionsRef = useRef(fetchSubmissions);
  useEffect(() => {
    fetchSubmissionsRef.current = fetchSubmissions;
  }, [fetchSubmissions]);

  // Follow the active submission over SSE until its verdict. The abort in the cleanup closes the
  // stream on unmount, on a new submission, or on logout, and every callback checks it, so a
  // stale stream can never write into the current view.
  useEffect(() => {
    if (!activeSubmissionId) return;
    const controller = new AbortController();
    const { signal } = controller;

    watchSubmission(
      activeSubmissionId,
      {
        signal,
        onStatus: (view: SubmissionStatusView) => {
          if (signal.aborted || view.terminal) return;
          setVerdict({ status: 'queued', current: view.verdict });
        },
        onConnectionChange: (state) => {
          if (!signal.aborted) setConnection(state);
        },
      },
      submissionWatchDeps(token),
    )
      .then((outcome) => {
        if (signal.aborted || outcome.kind === 'aborted') return;
        setVerdict(
          outcome.kind === 'terminal'
            ? verdictFromStatus(outcome.status)
            : outcome.kind === 'still_judging'
              ? { status: 'pending', message: outcome.message }
              : { status: 'error', message: outcome.message },
        );
        setActiveSubmissionId(null);
        fetchSubmissionsRef.current();
      })
      // Never leave the page stuck on "RUNNING..." with the submit button disabled.
      .catch(() => {
        if (signal.aborted) return;
        setVerdict({ status: 'error', message: 'Lost track of the submission. Check your submissions list.' });
        setActiveSubmissionId(null);
        fetchSubmissionsRef.current();
      });

    return () => controller.abort();
  }, [activeSubmissionId, token]);

  const closeDialog = useCallback(() => {
    if (verdict.status === 'submitting') return;
    setDialogOpen(false);
  }, [verdict.status]);

  // Close on Escape
  useEffect(() => {
    const handler = (e: KeyboardEvent) => { if (e.key === 'Escape') closeDialog(); };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [closeDialog]);

  // Fetch the problem together with the tests this caller may see, and the caller's history
  useEffect(() => {
    if (!id) return;
    let cancelled = false;
    api
      .get<ProblemDetails>(`/view-problem?problemId=${encodeURIComponent(id)}`, token)
      .then((res) => {
        if (cancelled) return;
        if (res.ok) {
          const { tests: problemTests, ...rest } = res.data;
          setProblem(rest);
          setTests(problemTests);
        } else if (res.status === 404) {
          navigate('/problems', { replace: true });
        } else {
          setLoadError(res.message);
        }
        setLoadingProblem(false);
      });
    api.get<Submission[]>(submissionsPath(id), token).then((res) => {
      if (!cancelled && res.ok) setSubmissions(res.data);
    });
    return () => {
      cancelled = true;
    };
  }, [id, token, navigate]);

  // Set synchronously, so a double click cannot send two POSTs before the button re-renders disabled.
  const submittingRef = useRef(false);

  const handleSubmit = async () => {
    if (!id || !user || submittingRef.current) return;
    submittingRef.current = true;
    setActiveSubmissionId(null);
    setVerdict({ status: 'submitting' });

    let res;
    try {
      res = await api.post<SubmissionStatusView>(
        '/submit-code',
        { code: editorRef.current?.getValue() ?? languageInfo(language).starter, problemId: id, language },
        token,
      );
    } finally {
      submittingRef.current = false;
    }
    if (!mountedRef.current) return;

    if (!res.ok) {
      setVerdict({ status: 'error', message: res.message });
      return;
    }

    // 202 = accepted and queued. The verdict arrives over the submission's event stream.
    if (res.status !== 202 || !res.data?.submissionId) {
      setVerdict({ status: 'error', message: 'Unexpected response from the server' });
      return;
    }
    setVerdict({ status: 'queued', current: res.data.verdict || 'Queued' });
    setConnection('live');
    setActiveSubmissionId(res.data.submissionId);
    fetchSubmissions();
  };

  const handleSubmitClick = () => {
    setDialogOpen(true);
    handleSubmit();
  };

  const draftKey = id && user ? { userId: user.id, problemId: id, language } : null;

  // Only tests the admin marked as samples are shown as examples
  const sampleTests = tests.filter((t) => t.sample);

  return (
    <div className="min-h-screen bg-black text-white flex flex-col">
      <Navbar />

      {loadingProblem ? (
        <div className="flex-1 flex items-center justify-center">
          <p className="font-mono text-xs text-white/50 animate-pulse">LOADING...</p>
        </div>
      ) : loadError ? (
        <div className="flex-1 flex items-center justify-center px-4">
          <p className="font-mono text-xs text-red-400 border border-red-400/30 bg-red-400/5 px-3 py-2">
            ERROR: {loadError}
          </p>
        </div>
      ) : (
        <div className="flex-1 flex flex-col lg:flex-none lg:flex-row lg:overflow-hidden lg:h-[calc(100vh-3rem-1px)]">

          {/* ── LEFT: Problem panel ── */}
          <div className="lg:w-[42%] border-r border-white/20 overflow-y-auto flex flex-col">
            {/* Title */}
            <div className="border-b border-white/20 px-5 py-4">
              <p className="font-mono text-xs text-white/50 tracking-widest mb-1">PROBLEM</p>
              <h2 className="font-mono text-base font-bold">{problem?.title}</h2>
              {problem && (
                <div className="flex flex-wrap items-center gap-2 mt-3">
                  <span
                    className={`font-mono text-[10px] font-bold px-1.5 py-0.5 border ${difficultyStyle(
                      problem.difficulty,
                    )}`}
                  >
                    {problem.difficulty}
                  </span>
                  <span className="font-mono text-[10px] text-white/60 border border-white/15 px-1.5 py-0.5">
                    {problem.timeLimitMs} MS
                  </span>
                  <span className="font-mono text-[10px] text-white/60 border border-white/15 px-1.5 py-0.5">
                    {problem.memoryLimitMb} MB
                  </span>
                </div>
              )}
              {problem && hasExplanation(problem.id) && (
                <button
                  onClick={() => setShowSolution(!showSolution)}
                  aria-expanded={showSolution}
                  className="mt-4 font-mono text-xs border border-white/30 px-3 py-1.5 hover:bg-white hover:text-black transition-colors cursor-pointer"
                >
                  {showSolution ? '← BACK TO PROBLEM' : '▶ SHOW SOLUTION'}
                </button>
              )}
            </div>

            {problem && showSolution && <SolutionPanel problemId={problem.id} />}

            {/* Hidden rather than removed: opened test cases stay open. */}
            <div className={showSolution ? 'hidden' : 'flex-1 flex flex-col'}>
              {/* Description */}
              <div className="px-5 py-4 border-b border-white/20">
                <p className="font-mono text-xs text-white/60 tracking-widest mb-3">DESCRIPTION</p>
                <p className="text-sm text-white/70 leading-relaxed whitespace-pre-wrap">
                  {problem?.description}
                </p>
              </div>

              {/* Sample test cases */}
              {sampleTests.length > 0 && (
                <div className="px-5 py-4">
                  <p className="font-mono text-xs text-white/60 tracking-widest mb-4">SAMPLE TESTS</p>
                  <div className="flex flex-col gap-4">
                    {sampleTests.map((t, i) => (
                      <div key={t.id} className="border border-white/15">
                        <div className="font-mono text-xs text-white/50 px-3 py-1.5 border-b border-white/15 bg-white/5">
                          SAMPLE {i + 1}
                        </div>
                        <div className="grid grid-cols-2 divide-x divide-white/15">
                          <div className="p-3">
                            <p className="font-mono text-xs text-white/50 mb-1">INPUT</p>
                            <pre className="font-mono text-xs text-white/80 whitespace-pre-wrap break-all">
                              {t.input}
                            </pre>
                          </div>
                          <div className="p-3">
                            <p className="font-mono text-xs text-white/50 mb-1">OUTPUT</p>
                            <pre className="font-mono text-xs text-white/80 whitespace-pre-wrap break-all">
                              {t.correctOutput}
                            </pre>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Admin-only view of all test cases */}
              {user?.isAdmin && tests.length > 0 && (
                <div className="px-5 py-4 border-t border-white/20">
                  <p className="font-mono text-xs text-white/60 tracking-widest mb-4">
                    TEST SUITE (ADMIN ONLY — {tests.length} CASES)
                  </p>
                  <div className="flex flex-col gap-4">
                    {tests.map((t, i) => (
                      <details key={t.id} className="border border-white/15 group">
                        <summary className="font-mono text-xs text-white/50 px-3 py-2 bg-white/5 cursor-pointer hover:bg-white/10 transition-colors flex items-center justify-between">
                          <span>
                            TEST CASE #{i + 1} ({t.id}) · {t.sample ? 'SAMPLE' : 'HIDDEN'}
                          </span>
                          <span className="text-[10px] text-white/50 group-open:hidden">▶ SHOW</span>
                          <span className="text-[10px] text-white/50 hidden group-open:inline">▼ HIDE</span>
                        </summary>
                        <div className="grid grid-cols-2 divide-x divide-white/15 border-t border-white/15">
                          <div className="p-3">
                            <p className="font-mono text-xs text-white/50 mb-1">INPUT</p>
                            <pre className="font-mono text-xs text-white/80 whitespace-pre-wrap break-all">
                              {t.input || '(empty)'}
                            </pre>
                          </div>
                          <div className="p-3">
                            <p className="font-mono text-xs text-white/50 mb-1">OUTPUT</p>
                            <pre className="font-mono text-xs text-white/80 whitespace-pre-wrap break-all">
                              {t.correctOutput || '(empty)'}
                            </pre>
                          </div>
                        </div>
                      </details>
                    ))}
                  </div>
                </div>
              )}

              {/* Submissions history */}
              <div className="px-5 py-4 border-t border-white/20 mt-auto">
                <p className="font-mono text-xs text-white/60 tracking-widest mb-3">MY SUBMISSIONS</p>
                {submissions.length === 0 ? (
                  <p className="font-mono text-xs text-white/50">No submissions yet.</p>
                ) : (
                  <div className="flex flex-col gap-1">
                    {submissions.map((s) => (
                      <div key={s.id} className="flex items-center justify-between gap-3 border border-white/10 px-3 py-2">
                        <span className={`font-mono text-xs font-bold ${verdictColor(s.verdict)}`}>
                          {s.verdict.toUpperCase()}
                        </span>
                        <span className="font-mono text-xs text-white/50 text-right">
                          {languageLabel(s.language)} · {new Date(s.time).toLocaleString()}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* ── RIGHT: Editor + verdict ── */}
          <div className="flex-1 min-w-0 flex flex-col">
            {/* Editor toolbar */}
            <div className="border-b border-white/20 px-4 py-2 flex items-center justify-between gap-3 shrink-0">
              <div role="group" aria-label="Editor language" className="flex items-center gap-2 min-w-0">
                {LANGUAGES.map((l) => (
                  <button
                    key={l.id}
                    onClick={() => {
                      setLanguage(l.id);
                      saveLanguage(l.id);
                    }}
                    aria-pressed={l.id === language}
                    className={`font-mono text-xs px-2.5 py-1 border transition-colors cursor-pointer ${
                      l.id === language
                        ? 'border-white text-white'
                        : 'border-white/20 text-white/50 hover:text-white hover:border-white/60'
                    }`}
                  >
                    {l.label}
                  </button>
                ))}
                <span className="hidden sm:inline font-mono text-xs text-white/50 truncate ml-1">
                  {languageInfo(language).hint}
                </span>
              </div>
              <button
                onClick={handleSubmitClick}
                disabled={!editorReady || verdict.status === 'submitting' || verdict.status === 'queued'}
                className="font-mono text-xs bg-white text-black px-4 py-1.5 hover:bg-white/80 transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
              >
                {verdict.status === 'submitting' || verdict.status === 'queued'
                  ? 'RUNNING...'
                  : 'SUBMIT'}
              </button>
            </div>

            {/* Monaco editor. Below lg the page scrolls, so the editor needs a height of its own. */}
            <div className="h-[70vh] lg:h-auto lg:flex-1 lg:min-h-0">
              {/* One model per user, problem and language, kept until the page is reloaded: switching
                  languages or visiting another problem never loses code. The draft in the browser's
                  storage brings it back after a reload. */}
              <CodeEditor
                height="100%"
                path={`${user?.id}/${id}/${languageInfo(language).file}`}
                defaultLanguage={language}
                defaultValue={(draftKey && loadDraft(draftKey)) ?? languageInfo(language).starter}
                onChange={(code) => draftKey && saveDraft(draftKey, code ?? '', languageInfo(language).starter)}
                keepCurrentModel
                theme="vs-dark"
                onMount={(editor) => { editorRef.current = editor; setEditorReady(true); }}
                options={{
                  fontSize: 13,
                  fontFamily: '"Cascadia Code", "Fira Code", monospace',
                  minimap: { enabled: false },
                  scrollBeyondLastLine: false,
                  renderLineHighlight: 'line',
                  lineNumbers: 'on',
                  tabSize: 4,
                  wordWrap: 'off',
                  padding: { top: 12, bottom: 12 },
                  // Lets the page scroll on when the code has reached its end.
                  scrollbar: { alwaysConsumeMouseWheel: false },
                }}
              />
            </div>

          </div>
        </div>
      )}

      {/* Verdict dialog */}
      {dialogOpen && (
        <VerdictDialog verdict={verdict} connection={connection} onClose={closeDialog} />
      )}
    </div>
  );
}

// ─── Verdict dialog ───────────────────────────────────────────────────────────

function VerdictDialog({
  verdict,
  connection,
  onClose,
}: {
  verdict: VerdictState;
  connection: ConnectionState;
  onClose: () => void;
}) {
  const isRunning = verdict.status === 'submitting';

  return (
    // Backdrop
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70"
      onClick={isRunning ? undefined : onClose}
    >
      {/* Modal */}
      <div
        className="bg-black border border-white/30 w-full max-w-lg mx-4"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between border-b border-white/20 px-5 py-3">
          <span className="font-mono text-xs text-white/60 tracking-widest">SUBMISSION RESULT</span>
          {!isRunning && (
            <button
              onClick={onClose}
              className="font-mono text-xs text-white/50 hover:text-white transition-colors cursor-pointer"
            >
              [ESC] CLOSE
            </button>
          )}
        </div>

        {/* Body */}
        <div className="px-5 py-5">
          {verdict.status === 'submitting' && (
            <p className="font-mono text-sm text-white/50 animate-pulse">SUBMITTING...</p>
          )}

          {verdict.status === 'queued' && (
            <div className="flex flex-col gap-2">
              <p className="font-mono text-sm text-white/50 animate-pulse">
                {verdict.current.toUpperCase()}...
              </p>
              <p className="font-mono text-xs text-white/50">
                {connection === 'live'
                  ? 'The verdict will appear here as soon as the judge finishes.'
                  : connection === 'reconnecting'
                    ? 'Connection lost — reconnecting.'
                    : 'Live updates unavailable — checking for the result periodically.'}
              </p>
            </div>
          )}

          {verdict.status === 'accepted' && (
            <p className="font-mono text-sm font-bold text-green-400">✓ ACCEPTED — All tests passed.</p>
          )}

          {verdict.status === 'verdict_only' && (
            <p className={`font-mono text-sm font-bold ${verdictColor(verdict.verdict)}`}>
              ✗ {verdict.verdict.toUpperCase()}
            </p>
          )}

          {verdict.status === 'wrong_answer' && (
            <div className="flex flex-col gap-4">
              <p className="font-mono text-sm font-bold text-red-400">
                ✗ WRONG ANSWER — test {verdict.testId}
              </p>
              {verdict.io ? (
                <div className="grid grid-cols-3 gap-2 font-mono text-xs">
                  <IOBlock label="INPUT" value={verdict.io.input} />
                  <IOBlock label="EXPECTED" value={verdict.io.expected} />
                  <IOBlock label="YOUR OUTPUT" value={verdict.io.got} accent />
                </div>
              ) : (
                <p className="font-mono text-xs text-white/60">
                  This is a hidden test, so its input and expected output are not shown.
                </p>
              )}
            </div>
          )}

          {verdict.status === 'memory_limit' && (
            <p className="font-mono text-sm font-bold text-purple-400">
              ✗ MEMORY LIMIT EXCEEDED — test {verdict.testId}
            </p>
          )}

          {verdict.status === 'output_limit' && (
            <p className="font-mono text-sm font-bold text-pink-400">
              ✗ OUTPUT LIMIT EXCEEDED — test {verdict.testId}
            </p>
          )}

          {verdict.status === 'time_limit' && (
            <p className="font-mono text-sm font-bold text-blue-400">
              ✗ TIME LIMIT EXCEEDED — test {verdict.testId}
            </p>
          )}

          {verdict.status === 'compile_error' && (
            <div className="flex flex-col gap-3">
              <p className="font-mono text-sm font-bold text-yellow-400">✗ COMPILATION ERROR</p>
              <pre className="font-mono text-xs text-yellow-400 whitespace-pre-wrap max-h-48 overflow-y-auto border border-yellow-400/20 bg-yellow-400/5 px-3 py-2">
                {verdict.details}
              </pre>
            </div>
          )}

          {verdict.status === 'runtime_error' && (
            <div className="flex flex-col gap-3">
              <p className="font-mono text-sm font-bold text-orange-400">
                ✗ RUNTIME ERROR — test {verdict.testId}
              </p>
              {verdict.stderr && (
                <pre className="font-mono text-xs text-orange-400/70 whitespace-pre-wrap max-h-48 overflow-y-auto border border-orange-400/20 bg-orange-400/5 px-3 py-2">
                  {verdict.stderr}
                </pre>
              )}
            </div>
          )}

          {verdict.status === 'pending' && (
            <p className="font-mono text-sm text-white/50">{verdict.message}</p>
          )}

          {verdict.status === 'error' && (
            <p className="font-mono text-sm font-bold text-red-400">ERROR: {verdict.message}</p>
          )}
        </div>
      </div>
    </div>
  );
}

function IOBlock({ label, value, accent }: { label: string; value: string; accent?: boolean }) {
  return (
    <div className="border border-white/15">
      <div className="px-2 py-1 border-b border-white/15 bg-white/5 text-white/50">{label}</div>
      <pre
        className={`px-2 py-1.5 whitespace-pre-wrap break-all max-h-20 overflow-y-auto ${
          accent ? 'text-red-300' : 'text-white/60'
        }`}
      >
        {value || '(empty)'}
      </pre>
    </div>
  );
}

function difficultyStyle(difficulty: 'EASY' | 'MEDIUM' | 'HARD'): string {
  switch (difficulty) {
    case 'EASY':
      return 'text-green-400 border-green-400/30 bg-green-400/5';
    case 'HARD':
      return 'text-red-400 border-red-400/30 bg-red-400/5';
    default:
      return 'text-yellow-400 border-yellow-400/30 bg-yellow-400/5';
  }
}

function verdictColor(verdict: string): string {
  switch (verdict) {
    case 'Accepted': return 'text-green-400';
    case 'Wrong Answer': return 'text-red-400';
    case 'Compilation Error': return 'text-yellow-400';
    case 'Time Limit Exceeded': return 'text-blue-400';
    case 'Memory Limit Exceeded': return 'text-purple-400';
    case 'Output Limit Exceeded': return 'text-pink-400';
    case 'Runtime Error': return 'text-orange-400';
    default: return 'text-white/50';
  }
}

