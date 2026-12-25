import Link from "next/link";
import type { Ticket } from "@/lib/api";
import { PriorityBadge } from "./PriorityBadge";

export function TicketTable({ tickets }: { tickets: Ticket[] }) {
  if (tickets.length === 0) return <p className="rounded-xl border bg-white p-6 text-slate-500">No tickets match these filters.</p>;
  return (
    <div className="overflow-x-auto rounded-xl border bg-white">
      <table className="min-w-full text-left text-sm">
        <caption className="sr-only">Tickets</caption>
        <thead className="bg-slate-100 text-xs uppercase text-slate-600">
          <tr><th scope="col" className="px-3 py-2">Number</th><th scope="col" className="px-3 py-2">Title</th>
              <th scope="col" className="px-3 py-2">Priority</th><th scope="col" className="px-3 py-2">Queue</th>
              <th scope="col" className="px-3 py-2">Status</th><th scope="col" className="px-3 py-2">Assignee</th></tr>
        </thead>
        <tbody>
          {tickets.map((t) => (
            <tr key={t.number} className="border-t hover:bg-slate-50">
              <td className="px-3 py-2 font-mono"><Link href={`/tickets/${t.number}`} className="text-brand hover:underline">{t.number}</Link></td>
              <td className="px-3 py-2">{t.title}</td>
              <td className="px-3 py-2"><PriorityBadge priority={t.priority} /></td>
              <td className="px-3 py-2">{t.queue}</td>
              <td className="px-3 py-2">{t.status.replace("_", " ")}</td>
              <td className="px-3 py-2">{t.assignee ?? <span className="text-slate-400">Unassigned</span>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
