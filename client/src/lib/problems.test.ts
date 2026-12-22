import { describe, expect, it } from 'vitest';
import { groupProblems, topicsOf, type ProblemSummary } from './problems';

const ALL = { search: '', topic: '', difficulty: '' };

const problems: ProblemSummary[] = [
  { id: '1', title: 'Two Sum', difficulty: 'EASY', topic: 'Arrays', pattern: 'Hash Map' },
  { id: '2', title: 'Rotate Image', difficulty: 'MEDIUM', topic: 'Arrays', pattern: 'Matrix' },
  { id: '3', title: 'My own', difficulty: 'HARD', topic: null, pattern: null },
  { id: '4', title: 'Islands', difficulty: 'MEDIUM', topic: 'Graphs', pattern: 'Flood Fill' },
  { id: '5', title: 'Added later', difficulty: 'HARD', topic: 'Arrays', pattern: 'Hash Map' },
];

describe('groupProblems', () => {
  it('groups by topic and pattern, with untagged problems last', () => {
    const groups = groupProblems(problems, ALL);
    expect(groups.map((g) => [g.topic, g.count])).toEqual([['Arrays', 3], ['Graphs', 1], ['Other', 1]]);
    expect(groups[0].patterns.map((p) => [p.pattern, p.problems.map((x) => x.id)])).toEqual([
      ['Hash Map', ['1', '5']],
      ['Matrix', ['2']],
    ]);
    expect(groups.flatMap((g) => g.patterns.flatMap((p) => p.problems.map((x) => x.number)))).toEqual([1, 2, 3, 4, 5]);
  });

  it('filters without renumbering, and drops empty groups', () => {
    const groups = groupProblems(problems, { ...ALL, difficulty: 'MEDIUM' });
    expect(groups.flatMap((g) => g.patterns.flatMap((p) => p.problems.map((x) => [x.id, x.number])))).toEqual([
      ['2', 3],
      ['4', 4],
    ]);
    expect(groupProblems(problems, { ...ALL, topic: 'Graphs' }).map((g) => g.topic)).toEqual(['Graphs']);
  });

  it('searches titles, topics and patterns together', () => {
    const found = groupProblems(problems, { ...ALL, search: ' HASH two ' });
    expect(found.flatMap((g) => g.patterns.flatMap((p) => p.problems.map((x) => x.id)))).toEqual(['1']);
    expect(groupProblems(problems, { ...ALL, search: 'nothing' })).toEqual([]);
  });

  it('lists the topics', () => {
    expect(topicsOf(problems)).toEqual(['Arrays', 'Graphs', 'Other']);
  });
});
