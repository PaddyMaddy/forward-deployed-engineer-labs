// Run with: node --test src/tickets.test.ts   (Node 22.18+ strips the types itself; nothing to install)
import assert from "node:assert/strict";
import { test } from "node:test";
import { groupBy, parseTicket, sortForTriage, statusLabel, summary } from "./tickets.ts";
import type { Ticket } from "./types.ts";

const t = (number: string, priority: number, openedAt: string, extra: object = {}): unknown =>
  ({ number, title: "sample", priority, status: "new", queue: "Network", openedAt, ...extra });

test("parseTicket accepts good data and rejects bad data with a reason", () => {
  assert.equal(parseTicket(t("INC0010001", 2, "2026-11-30T09:00:00Z")).ok, true);
  assert.deepEqual(parseTicket(t("INC0010002", 7, "2026-11-30T09:00:00Z")), { ok: false, error: "INC0010002: priority must be 1-4" });
  assert.deepEqual(parseTicket(null), { ok: false, error: "not an object" });
});

test("sortForTriage: priority first, then oldest first", () => {
  const list = [t("INC3", 3, "2026-11-01"), t("INC2", 1, "2026-11-05"), t("INC1", 1, "2026-11-02")]
    .map((x) => { const r = parseTicket(x); assert.ok(r.ok); return r.value; });
  assert.deepEqual(sortForTriage(list).map((x) => x.number), ["INC1", "INC2", "INC3"]);
});

test("groupBy and summary", () => {
  const list = [t("INC1", 1, "a"), t("INC2", 2, "b", { assignee: "Maddy" }), t("INC3", 1, "c", { status: "resolved" })]
    .map((x) => (parseTicket(x) as { ok: true; value: Ticket }).value);
  assert.deepEqual(Object.keys(groupBy(list, (x) => x.status)), ["new", "resolved"]);
  assert.deepEqual(summary(list), { open: 2, critical: 1, unassigned: 1 });
  assert.equal(statusLabel("in_progress"), "In progress");
});
