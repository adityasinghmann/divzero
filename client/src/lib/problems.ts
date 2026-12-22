export type Difficulty = 'EASY' | 'MEDIUM' | 'HARD';

export interface ProblemSummary {
  id: string;
  title: string;
  difficulty: Difficulty;
  topic?: string | null;
  pattern?: string | null;
}

export interface ProblemFilter {
  search: string;
  topic: string;
  difficulty: string;
}

export interface NumberedProblem extends ProblemSummary {
  number: number;
}

export interface TopicGroup {
  topic: string;
  count: number;
  patterns: { pattern: string | null; problems: NumberedProblem[] }[];
}

export const OTHER_TOPIC = 'Other';

export const topicOf = (problem: ProblemSummary): string => problem.topic || OTHER_TOPIC;

/** The topics in list order, with problems that have none last. */
export function topicsOf(problems: ProblemSummary[]): string[] {
  const topics = [...new Set(problems.map(topicOf))];
  return [...topics.filter((t) => t !== OTHER_TOPIC), ...topics.filter((t) => t === OTHER_TOPIC)];
}

/**
 * Groups the problems by topic and then by pattern, keeping the order the API returned. Numbers are
 * given before filtering, so a problem keeps its number whatever is being searched for.
 */
export function groupProblems(problems: ProblemSummary[], filter: ProblemFilter): TopicGroup[] {
  const words = filter.search.toLowerCase().split(/\s+/).filter(Boolean);
  const groups: TopicGroup[] = [];
  let number = 0;

  for (const topic of topicsOf(problems)) {
    // A Map keeps insertion order; an admin's late addition still joins its existing pattern.
    const patterns = new Map<string | null, NumberedProblem[]>();
    for (const problem of problems) {
      if (topicOf(problem) !== topic) continue;
      const pattern = problem.pattern || null;
      if (!patterns.has(pattern)) patterns.set(pattern, []);
      patterns.get(pattern)!.push({ ...problem, number: 0 });
    }

    const group: TopicGroup = { topic, count: 0, patterns: [] };
    for (const [pattern, members] of patterns) {
      const text = `${topic} ${pattern ?? ''}`.toLowerCase();
      const visible = members
        .map((p) => ({ ...p, number: ++number }))
        .filter(
          (p) =>
            (!filter.topic || filter.topic === topic) &&
            (!filter.difficulty || filter.difficulty === p.difficulty) &&
            words.every((w) => p.title.toLowerCase().includes(w) || text.includes(w)),
        );
      if (visible.length > 0) {
        group.patterns.push({ pattern, problems: visible });
        group.count += visible.length;
      }
    }
    if (group.count > 0) groups.push(group);
  }
  return groups;
}
