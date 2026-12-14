// Item 1: cached read endpoints. ENDPOINT = problems | problem | leaderboard.
// Closed model: VUS virtual users loop with no think time for DURATION.
import http from 'k6/http';
import { check } from 'k6';
import { SharedArray } from 'k6/data';

const tokens = new SharedArray('tokens', () =>
  JSON.parse(open('/bench/.state/tokens.json')).users.map((u) => u.token));
const problemIds = new SharedArray('problems', () =>
  JSON.parse(open('/bench/.state/problems.json')).map((p) => p.id));

const BASE = __ENV.BASE || 'http://api:3000/api';
const ENDPOINT = __ENV.ENDPOINT;

export const options = {
  scenarios: {
    load: { executor: 'constant-vus', vus: Number(__ENV.VUS || 50), duration: __ENV.DURATION || '60s' },
  },
  summaryTrendStats: ['min', 'avg', 'med', 'p(90)', 'p(95)', 'p(99)', 'max', 'count'],
  discardResponseBodies: true,
  noConnectionReuse: false,
};

export default function () {
  // Each VU is one of the 200 seeded (non-admin) users.
  const auth = { headers: { Authorization: `Bearer ${tokens[(__VU - 1) % tokens.length]}` } };
  let res;
  if (ENDPOINT === 'problems') {
    res = http.get(`${BASE}/view-problems`, auth);
  } else if (ENDPOINT === 'problem') {
    const id = problemIds[Math.floor(Math.random() * problemIds.length)];
    res = http.get(`${BASE}/view-problem?problemId=${id}`, auth);
  } else if (ENDPOINT === 'leaderboard') {
    res = http.get(`${BASE}/leaderboard`); // public endpoint, no token
  } else {
    throw new Error(`unknown ENDPOINT ${ENDPOINT}`);
  }
  check(res, { 'status is 200': (r) => r.status === 200 });
}
