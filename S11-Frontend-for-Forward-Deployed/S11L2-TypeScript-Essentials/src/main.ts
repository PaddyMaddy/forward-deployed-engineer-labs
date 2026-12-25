import { PRIORITY_LABEL, type Priority, type Ticket } from "./types.ts";
import { parseTicket, sortForTriage, statusLabel, summary } from "./tickets.ts";

const grid = document.querySelector<HTMLElement>("#tickets")!;
const stats = document.querySelector<HTMLElement>("#stats")!;
const filter = document.querySelector<HTMLSelectElement>("#priority")!;
const errors = document.querySelector<HTMLElement>("#errors")!;

let tickets: Ticket[] = [];

function card(t: Ticket): HTMLElement {
  const el = document.createElement("article");
  el.className = `card p${t.priority}`;
  const h = document.createElement("h2");
  h.textContent = `${t.number} ${t.title}`;                   // textContent, never innerHTML with data: no XSS
  const meta = document.createElement("p");
  meta.className = "meta";
  meta.textContent = `${PRIORITY_LABEL[t.priority]} | ${statusLabel(t.status)} | ${t.queue} | ${t.assignee ?? "Unassigned"}`;
  el.append(h, meta);
  return el;
}

function render(): void {
  const p = filter.value === "all" ? null : (Number(filter.value) as Priority);
  const shown = sortForTriage(tickets).filter((t) => p === null || t.priority === p);
  grid.replaceChildren(...shown.map(card));
  const s = summary(tickets);
  stats.textContent = `${s.open} open | ${s.critical} critical | ${s.unassigned} unassigned`;
}

async function load(): Promise<void> {
  const res = await fetch("data/tickets.json");
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const raw: unknown = await res.json();
  const parsed = (Array.isArray(raw) ? raw : []).map(parseTicket);
  tickets = parsed.flatMap((r) => (r.ok ? [r.value] : []));
  errors.textContent = parsed.flatMap((r) => (r.ok ? [] : [r.error])).join("; ");
  render();
}

filter.addEventListener("change", render);
load().catch((e: unknown) => { errors.textContent = `Could not load tickets: ${e instanceof Error ? e.message : String(e)}`; });
