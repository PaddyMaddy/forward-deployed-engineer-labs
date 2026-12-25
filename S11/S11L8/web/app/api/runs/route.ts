// Forward the agent-run API to the backend so the browser never needs its URL.
//   GET  /api/runs?id=run_x                                  -> GET  {backend}/api/runs/run_x
//   POST /api/runs  {number, note_failures}                  -> POST {backend}/api/runs
//   POST /api/runs  {id, step, action: approve|reject|retry, by, reason} -> POST {backend}/api/runs/run_x/steps/s3/approve
const BASE = process.env.API_BASE_URL ?? "http://127.0.0.1:8000";
const ACTIONS = new Set(["approve", "reject", "retry"]);

function relay(res: Response): Response {
  return new Response(res.body, { status: res.status, headers: { "Content-Type": "application/json" } });
}

export async function GET(req: Request): Promise<Response> {
  const id = new URL(req.url).searchParams.get("id");
  if (!id) return Response.json({ detail: "id is required" }, { status: 400 });
  return relay(await fetch(`${BASE}/api/runs/${encodeURIComponent(id)}`, { cache: "no-store" }));
}

export async function POST(req: Request): Promise<Response> {
  const body = await req.json();
  const init = { method: "POST", headers: { "Content-Type": "application/json" }, cache: "no-store" as const };
  if (!body.id) return relay(await fetch(`${BASE}/api/runs`, { ...init, body: JSON.stringify(body) }));
  if (!ACTIONS.has(body.action)) return Response.json({ detail: "unknown action" }, { status: 400 });
  const url = `${BASE}/api/runs/${encodeURIComponent(body.id)}/steps/${encodeURIComponent(body.step)}/${body.action}`;
  return relay(await fetch(url, { ...init, body: JSON.stringify({ by: body.by, reason: body.reason ?? "" }) }));
}
