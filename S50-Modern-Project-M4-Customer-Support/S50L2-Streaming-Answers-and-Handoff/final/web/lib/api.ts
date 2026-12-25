export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export type Msg = { role: "customer" | "bot" | "agent" | "system"; text: string; meta?: Record<string, unknown> };

export async function startConversation(email: string): Promise<number> {
  const r = await fetch(`${API}/conversations`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ customer_email: email }) });
  return (await r.json()).id as number;
}

// POST + Server-Sent Events: EventSource only does GET, so read the response body stream ourselves.
export async function streamAnswer(id: number, text: string, onToken: (t: string) => void): Promise<Record<string, unknown>> {
  const res = await fetch(`${API}/conversations/${id}/stream`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }) });
  if (!res.body) throw new Error("no stream");
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let done: Record<string, unknown> = {};
  for (;;) {
    const { value, done: end } = await reader.read();
    if (end) break;
    buffer += decoder.decode(value, { stream: true });
    const blocks = buffer.split("\n\n");
    buffer = blocks.pop() ?? "";
    for (const block of blocks) {
      const ev = Object.fromEntries(block.split("\n").map((l) => [l.slice(0, l.indexOf(": ")), l.slice(l.indexOf(": ") + 2)]));
      if (ev.event === "token") onToken(JSON.parse(ev.data) as string);
      else done = { event: ev.event, ...(JSON.parse(ev.data) as Record<string, unknown>) };
    }
  }
  return done;
}

export async function getMessages(id: number): Promise<{ status: string; messages: Msg[] }> {
  return (await fetch(`${API}/conversations/${id}`, { cache: "no-store" })).json();
}

// The help articles an answer names with its [1], [2] markers.
export function sources(m: Msg): { n: number; title: string }[] {
  const all = (m.meta?.citations ?? []) as { n: number; title: string }[];
  return all.filter((c) => m.text.includes(`[${c.n}]`));
}
