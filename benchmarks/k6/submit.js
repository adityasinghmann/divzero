// Item 2: POST /api/submit-code alone (the asynchronous accept: auth, rate-limit INCR, two existence
// checks, Submission + outbox insert in one transaction, 202). The judge is stopped during this
// test, so nothing downstream competes for the machine; the outbox relay inside the API still
// publishes every accepted submission to Kafka, as it would in production.
import http from 'k6/http';
import { check } from 'k6';
import { SharedArray } from 'k6/data';

const tokens = new SharedArray('tokens', () =>
  JSON.parse(open('/bench/.state/tokens.json')).users.map((u) => u.token));
const problemIds = new SharedArray('problems', () =>
  JSON.parse(open('/bench/.state/problems.json')).map((p) => p.id));
const code = open('/bench/programs/solutions/sort-numbers.cpp');

const BASE = __ENV.BASE || 'http://api:3000/api';

export const options = {
  scenarios: {
    load: { executor: 'constant-vus', vus: Number(__ENV.VUS || 20), duration: __ENV.DURATION || '60s' },
  },
  summaryTrendStats: ['min', 'avg', 'med', 'p(90)', 'p(95)', 'p(99)', 'max', 'count'],
  discardResponseBodies: true,
};

export default function () {
  const token = tokens[(__VU - 1) % tokens.length];
  const problemId = problemIds[Math.floor(Math.random() * problemIds.length)];
  const res = http.post(`${BASE}/submit-code`, JSON.stringify({ code, problemId }), {
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
  });
  check(res, { 'status is 202': (r) => r.status === 202 });
}
