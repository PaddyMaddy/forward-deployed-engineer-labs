export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export type Finding = { clause: string; title: string; effect: string; evidence: string };
export type ClaimRow = { id: string; policy_no: string; holder: string; route: string; status: string; payable: number; siu_ticket: string | null; payment_doc: string | null };
export type Claim = ClaimRow & { intake: { claim: Record<string, string | number>; findings: Finding[]; red_flags: string[]; reasons: string[]; damage: { parts: string[]; severity: string }[]; transcript: string };
  decisions: { by: string; action: string; reason: string; at: string }[] };

async function call<T>(path: string, body?: unknown): Promise<T> {
  const r = await fetch(`${API}${path}`, { method: body ? "POST" : "GET", headers: { "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined, cache: "no-store" });
  const j = await r.json();
  if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail));
  return j as T;
}
export const listClaims = () => call<ClaimRow[]>("/claims");
export const getClaim = (id: string) => call<Claim>(`/claims/${id}`);
export const decide = (id: string, action: string, reason: string, route?: string) => call<Claim>(`/claims/${id}/decision`, { action, reason, route });
