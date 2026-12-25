export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export type Msg = { role: "customer" | "bot" | "agent" | "system"; text: string; meta?: Record<string, unknown> };

export async function startConversation(email: string): Promise<number> {
  const r = await fetch(`${API}/conversations`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ customer_email: email }) });
  return (await r.json()).id as number;
}

export async function sendMessage(id: number, text: string): Promise<void> {
  await fetch(`${API}/conversations/${id}/messages`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }) });
}

export async function getMessages(id: number): Promise<{ status: string; messages: Msg[] }> {
  return (await fetch(`${API}/conversations/${id}`, { cache: "no-store" })).json();
}

// The help articles an answer names with its [1], [2] markers.
export function sources(m: Msg): { n: number; title: string }[] {
  const all = (m.meta?.citations ?? []) as { n: number; title: string }[];
  return all.filter((c) => m.text.includes(`[${c.n}]`));
}
