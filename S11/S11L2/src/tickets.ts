import type { Priority, Result, Status, Ticket } from "./types.ts";

const STATUSES: readonly Status[] = ["new", "in_progress", "on_hold", "resolved"];

function isPriority(x: unknown): x is Priority {             // type guard: narrows unknown to Priority
  return x === 1 || x === 2 || x === 3 || x === 4;
}

function isStatus(x: unknown): x is Status {
  return typeof x === "string" && (STATUSES as readonly string[]).includes(x);
}

/** Validate data from the network: never trust `any`. */
export function parseTicket(raw: unknown): Result<Ticket> {
  if (typeof raw !== "object" || raw === null) return { ok: false, error: "not an object" };
  const r = raw as Record<string, unknown>;
  if (typeof r.number !== "string" || !r.number.startsWith("INC")) return { ok: false, error: `${String(r.number)}: number must start with INC` };
  if (typeof r.title !== "string" || r.title.trim() === "") return { ok: false, error: `${r.number}: missing title` };
  if (!isPriority(r.priority)) return { ok: false, error: `${r.number}: priority must be 1-4` };
  if (!isStatus(r.status)) return { ok: false, error: `${r.number}: unknown status` };
  if (typeof r.queue !== "string" || typeof r.openedAt !== "string") return { ok: false, error: `${r.number}: missing queue or openedAt` };
  const t: Ticket = { number: r.number as Ticket["number"], title: r.title, priority: r.priority, status: r.status, queue: r.queue, openedAt: r.openedAt };
  if (typeof r.assignee === "string") t.assignee = r.assignee;
  return { ok: true, value: t };
}

/** Generic: works for any item type T and any string key K. */
export function groupBy<T, K extends string>(items: readonly T[], key: (item: T) => K): Record<K, T[]> {
  const out = {} as Record<K, T[]>;
  for (const item of items) (out[key(item)] ??= []).push(item);
  return out;
}

export function sortForTriage(tickets: readonly Ticket[]): Ticket[] {
  return tickets.toSorted((a, b) => a.priority - b.priority || a.openedAt.localeCompare(b.openedAt));
}

export function statusLabel(s: Status): string {
  switch (s) {
    case "new": return "New";
    case "in_progress": return "In progress";
    case "on_hold": return "On hold";
    case "resolved": return "Resolved";
    default: {
      const unreachable: never = s;                            // compile error if a new Status is not handled
      return unreachable;
    }
  }
}

export function summary(tickets: readonly Ticket[]): { open: number; critical: number; unassigned: number } {
  const open = tickets.filter((t) => t.status !== "resolved");
  return { open: open.length, critical: open.filter((t) => t.priority === 1).length, unassigned: open.filter((t) => !t.assignee).length };
}
