// k6 capacity test: fixed arrival rates of 10, 20, 30 and 40 requests per second, 8 s each, all cache misses
// (worst case). The step where p(95) breaks 2 s is the capacity of ONE replica.
// Run:  k6 run --summary-export results/stress.json k6/stress.js
import http from 'k6/http';
import { check } from 'k6';
import { SharedArray } from 'k6/data';

const questions = new SharedArray('questions', () => JSON.parse(open('./questions.json')));
const BASE = __ENV.BASE_URL || 'http://127.0.0.1:9941';
const RATES = [10, 20, 30, 40];
const STEP_SECONDS = 8;

export const options = {
  scenarios: Object.fromEntries(RATES.map((rate, i) => [`rps${rate}`, {
    executor: 'constant-arrival-rate',
    rate, timeUnit: '1s', duration: `${STEP_SECONDS}s`, startTime: `${i * STEP_SECONDS}s`,
    preAllocatedVUs: 20, maxVUs: 200,
  }])),
  // one threshold per step makes k6 report p(95) for every step in the summary
  thresholds: Object.fromEntries(RATES.map((rate) => [`http_req_duration{scenario:rps${rate}}`, ['p(95)<2000']])),
};

export default function () {
  const q = `${questions[__ITER % questions.length]} (ticket PM-${__VU}-${__ITER})`;
  const res = http.post(`${BASE}/answer`, JSON.stringify({ question: q }), { headers: { 'Content-Type': 'application/json' } });
  check(res, { 'status is 200': (r) => r.status === 200 });
}
