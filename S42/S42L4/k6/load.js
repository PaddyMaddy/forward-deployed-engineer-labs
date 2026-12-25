// k6 load test for the Ask PaddyMaddy answer API: ramp to 40 virtual users, each asking a question about once a second.
// Run:  k6 run --summary-export results/baseline.json k6/load.js
import http from 'k6/http';
import { check, sleep } from 'k6';
import { SharedArray } from 'k6/data';
import { Rate } from 'k6/metrics';

const questions = new SharedArray('questions', () => JSON.parse(open('./questions.json')));
const BASE = __ENV.BASE_URL || 'http://127.0.0.1:9941';
const cacheHit = new Rate('answer_cache_hit');

export const options = {
  scenarios: {
    support_desk: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '10s', target: 40 },   // ramp up
        { duration: '20s', target: 40 },   // steady load
        { duration: '5s', target: 0 },     // ramp down
      ],
      gracefulRampDown: '5s',
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],                       // availability SLO guard
    'http_req_duration{name:answer}': ['p(95)<2000'],     // latency SLO: 95% under 2 s
  },
};

export default function () {
  // 60% popular questions (cacheable), 40% one-off questions (a ticket number makes them unique)
  const popular = questions[Math.floor(Math.random() * questions.length)];
  const q = Math.random() < 0.6 ? popular : `${popular} (ticket PM-${__VU}-${__ITER})`;
  const res = http.post(`${BASE}/answer`, JSON.stringify({ question: q }), {
    headers: { 'Content-Type': 'application/json' },
    tags: { name: 'answer' },
  });
  check(res, { 'status is 200': (r) => r.status === 200 });
  if (res.status === 200) cacheHit.add(res.json('cached'));
  sleep(1);
}
