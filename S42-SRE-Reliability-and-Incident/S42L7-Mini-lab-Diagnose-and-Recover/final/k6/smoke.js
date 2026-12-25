// k6 smoke test after a recovery: 10 users for 20 s; must stay inside the SLO before we close the incident.
// Run:  python run_service.py --port 9951   then   k6 run k6/smoke.js
import http from 'k6/http';
import { check, sleep } from 'k6';
import { SharedArray } from 'k6/data';

const questions = new SharedArray('questions', () => JSON.parse(open('./questions.json')));
const BASE = __ENV.BASE_URL || 'http://127.0.0.1:9951';

export const options = {
  vus: 10,
  duration: '20s',
  thresholds: { http_req_failed: ['rate<0.01'], http_req_duration: ['p(95)<2000'] },
};

export default function () {
  const q = questions[Math.floor(Math.random() * questions.length)];
  const res = http.post(`${BASE}/answer`, JSON.stringify({ question: q }), { headers: { 'Content-Type': 'application/json' } });
  check(res, { 'status is 200': (r) => r.status === 200, 'has sources': (r) => r.status === 200 && r.json('sources').length > 0 });
  sleep(1);
}
