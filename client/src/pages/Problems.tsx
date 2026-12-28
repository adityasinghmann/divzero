import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import Navbar from '../components/Navbar';
import { api } from '../lib/api';
import { useAuth } from '../context/auth';
import { hasExplanation } from '../lib/explanations';
import { groupProblems, topicsOf, type Difficulty, type ProblemSummary } from '../lib/problems';

const DIFFICULTIES: Difficulty[] = ['EASY', 'MEDIUM', 'HARD'];

const difficultyColor: Record<Difficulty, string> = {
  EASY: 'text-green-400',
  MEDIUM: 'text-yellow-400',
  HARD: 'text-red-400',
};

const fieldClass =
  'bg-black border border-white/20 focus:border-white/60 outline-none px-3 py-2 text-xs font-mono text-white transition-colors';

export default function Problems() {
  const { token } = useAuth();
  const [problems, setProblems] = useState<ProblemSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState('');
  const [topic, setTopic] = useState('');
  const [difficulty, setDifficulty] = useState('');

  const topics = useMemo(() => topicsOf(problems), [problems]);
  const groups = useMemo(
    () => groupProblems(problems, { search, topic, difficulty }),
    [problems, search, topic, difficulty],
  );
  const shown = groups.reduce((sum, g) => sum + g.count, 0);

  useEffect(() => {
    api.get<ProblemSummary[]>('/view-problems', token).then((res) => {
      if (res.ok) setProblems(res.data);
      else setError(res.message);
      setLoading(false);
    });
  }, [token]);

  return (
    <div className="min-h-screen bg-black text-white flex flex-col">
      <Navbar />

      <main className="flex-1 max-w-7xl mx-auto px-4 py-10 w-full">
        {/* Page header */}
        <div className="flex items-baseline justify-between mb-6">
          <h1 className="font-mono text-lg font-bold tracking-tight">PROBLEM SET</h1>
          <span className="font-mono text-xs text-white/30">
            {!loading &&
              (shown === problems.length
                ? `${shown} problem${shown !== 1 ? 's' : ''}`
                : `${shown} of ${problems.length} problems`)}
          </span>
        </div>

        {/* State: loading */}
        {loading && (
          <p className="font-mono text-xs text-white/30 animate-pulse">LOADING...</p>
        )}

        {/* State: error */}
        {error && (
          <p className="font-mono text-xs text-red-400 border border-red-400/30 bg-red-400/5 px-3 py-2">
            ERROR: {error}
          </p>
        )}

        {/* Filters */}
        {!loading && !error && problems.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-[1fr_auto_auto] gap-3 mb-6">
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search title, topic or pattern"
              aria-label="Search problems"
              className={`${fieldClass} placeholder-white/30`}
            />
            <select
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              aria-label="Topic"
              className={`${fieldClass} cursor-pointer`}
            >
              <option value="">ALL TOPICS</option>
              {topics.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              aria-label="Difficulty"
              className={`${fieldClass} cursor-pointer`}
            >
              <option value="">ALL DIFFICULTIES</option>
              {DIFFICULTIES.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>
        )}

        {/* Problems by topic, then by pattern */}
        {!loading && !error && groups.length === 0 && (
          <div className="border border-white/20 px-4 py-8 text-center font-mono text-xs text-white/30">
            {problems.length === 0 ? 'NO PROBLEMS AVAILABLE' : 'NO PROBLEMS MATCH THESE FILTERS'}
          </div>
        )}
        {!loading && !error && (
          <div className="flex flex-col gap-6">
            {groups.map((group) => (
              <section key={group.topic} className="border border-white/20">
                <div className="flex items-baseline justify-between gap-4 bg-white/10 px-4 py-2.5">
                  <h2 className="font-mono text-sm font-bold">{group.topic}</h2>
                  <span className="font-mono text-xs text-white/40">{group.count}</span>
                </div>
                {group.patterns.map(({ pattern, problems: members }) => (
                  <div key={pattern ?? ''}>
                    {pattern && (
                      <h3 className="font-mono text-xs text-white/50 bg-white/5 border-t border-white/20 px-4 py-2">
                        {pattern}
                      </h3>
                    )}
                    {members.map((p) => (
                      <div
                        key={p.id}
                        className="grid grid-cols-[3.5rem_1fr_auto] items-center border-t border-white/10 hover:bg-white/5 transition-colors"
                      >
                        <span className="font-mono text-xs text-white/30 px-4 py-3">{p.number}</span>
                        <Link
                          to={`/problem/${p.id}`}
                          className="font-mono text-sm text-white hover:text-white/60 transition-colors px-4 py-3"
                        >
                          {p.title}
                          {' '}
                          {hasExplanation(p.id) && (
                            <span className="inline-block ml-1 text-[10px] text-white/50 whitespace-nowrap">▶ ANIMATED</span>
                          )}
                        </Link>
                        <span className={`font-mono text-[10px] font-bold px-4 ${difficultyColor[p.difficulty]}`}>
                          {p.difficulty}
                        </span>
                      </div>
                    ))}
                  </div>
                ))}
              </section>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
