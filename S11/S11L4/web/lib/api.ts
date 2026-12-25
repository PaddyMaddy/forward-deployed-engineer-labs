// Server-side calls to the FastAPI backend. API_BASE_URL is read on the server only (no NEXT_PUBLIC_ prefix).
import "server-only";

export type Priority = 1 | 2 | 3 | 4;
export type Status = "new" | "in_progress" | "on_hold" | "resolved";
export type Ticket = {
  number: string; title: string; description: string; priority: Priority; queue: string;
  caller: string; status: Status; assignee: string | null; opened_at: string;
};
export type NewTicket = Pick<Ticket, "title" | "description" | "priority" | "queue" | "caller">;

const BASE = process.env.API_BASE_URL ?? "http://127.0.0.1:8000";

export class ApiError extends Error {
  constructor(public status: number, public detail: unknown) { super(`API ${status}`); }
}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { cache: "no-store", ...init, headers: { "Content-Type": "application/json", ...init?.headers } });
  if (!res.ok) throw new ApiError(res.status, await res.json().catch(() => null));
  return (await res.json()) as T;
}

export function listTickets(filters: { q?: string; priority?: string; status?: string }): Promise<Ticket[]> {
  const qs = new URLSearchParams(Object.entries(filters).filter((e): e is [string, string] => Boolean(e[1])));
  return call<Ticket[]>(`/api/tickets?${qs}`);
}

export async function getTicket(number: string): Promise<Ticket | null> {
  try { return await call<Ticket>(`/api/tickets/${encodeURIComponent(number)}`); }
  catch (e) { if (e instanceof ApiError && e.status === 404) return null; throw e; }
}

export function createTicket(t: NewTicket): Promise<Ticket> {
  return call<Ticket>("/api/tickets", { method: "POST", body: JSON.stringify(t) });
}
