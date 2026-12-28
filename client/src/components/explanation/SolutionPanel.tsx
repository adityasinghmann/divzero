import { useEffect, useState, type ComponentType } from 'react';
import { loadExplanation, type Explanation } from '../../lib/explanations';

type Loaded = { Player: ComponentType<{ explanation: Explanation }>; explanation: Explanation };

/**
 * Fetches the player and this problem's data the first time a solution is opened. Both are awaited
 * here rather than through React.lazy, so that a failed download ends in a message with a retry
 * and cannot take the page, and the code in the editor, down with it.
 */
export default function SolutionPanel({ problemId }: { problemId: string }) {
  const [loaded, setLoaded] = useState<Loaded | null>(null);
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;
    Promise.all([import('./Player'), loadExplanation(problemId)])
      .then(([player, explanation]) => {
        if (!cancelled) setLoaded({ Player: player.default, explanation });
      })
      .catch(() => {
        if (!cancelled) setFailed(true);
      });
    return () => {
      cancelled = true;
    };
  }, [problemId, attempt]);

  if (loaded) return <loaded.Player explanation={loaded.explanation} />;

  if (failed) {
    return (
      <div className="px-5 py-4 flex flex-col items-start gap-3" role="alert">
        <p className="text-sm text-white/80 leading-relaxed">
          The solution could not be loaded. If trying again does not help, the site may have been updated: copy
          your code, then reload the page.
        </p>
        <button
          onClick={() => {
            setFailed(false);
            setAttempt(attempt + 1);
          }}
          className="font-mono text-xs border border-white/30 px-4 py-2 hover:bg-white hover:text-black transition-colors cursor-pointer"
        >
          TRY AGAIN
        </button>
      </div>
    );
  }

  return <p className="px-5 py-4 font-mono text-xs text-white/50 motion-safe:animate-pulse">LOADING...</p>;
}
