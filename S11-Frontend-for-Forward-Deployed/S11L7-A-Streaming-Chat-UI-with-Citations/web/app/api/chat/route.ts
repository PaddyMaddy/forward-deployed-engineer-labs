// Same-origin proxy: the browser talks to /api/chat; the backend URL stays on the server. The body is passed through
// as a stream, so tokens reach the browser as soon as the backend sends them.
export async function POST(req: Request): Promise<Response> {
  const upstream = await fetch(`${process.env.API_BASE_URL ?? "http://127.0.0.1:8000"}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: await req.text(),
    signal: req.signal,                                        // browser pressed Stop -> cancel the backend call too
  });
  if (!upstream.ok || !upstream.body) {
    return Response.json({ message: `Chat service answered ${upstream.status}` }, { status: 502 });
  }
  return new Response(upstream.body, {
    headers: { "Content-Type": "text/event-stream", "Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no" },
  });
}
