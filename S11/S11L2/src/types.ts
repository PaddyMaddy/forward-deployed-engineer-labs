// Domain types for the ticket board. Types disappear at run time: they cost nothing in the browser.

export type Priority = 1 | 2 | 3 | 4;                       // literal union instead of a plain number
export type Status = "new" | "in_progress" | "on_hold" | "resolved";

export interface Ticket {
  readonly number: `INC${string}`;                          // template literal type: must start with INC
  title: string;
  priority: Priority;
  status: Status;
  queue: string;
  assignee?: string;                                         // optional: may be missing
  openedAt: string;                                          // ISO 8601
}

// A discriminated union: the "ok" field tells TypeScript which shape we have.
export type Result<T, E = string> = { ok: true; value: T } | { ok: false; error: E };

export const PRIORITY_LABEL = {
  1: "Critical",
  2: "High",
  3: "Moderate",
  4: "Low",
} as const satisfies Record<Priority, string>;               // checked against Priority, keeps literal values
