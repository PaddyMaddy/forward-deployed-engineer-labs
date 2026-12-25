import type { Priority } from "@/lib/api";

const STYLE: Record<Priority, string> = {
  1: "bg-red-100 text-red-800", 2: "bg-amber-100 text-amber-800", 3: "bg-sky-100 text-sky-800", 4: "bg-emerald-100 text-emerald-800",
};
const LABEL: Record<Priority, string> = { 1: "P1 Critical", 2: "P2 High", 3: "P3 Moderate", 4: "P4 Low" };

export function PriorityBadge({ priority }: { priority: Priority }) {
  return <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${STYLE[priority]}`}>{LABEL[priority]}</span>;
}
