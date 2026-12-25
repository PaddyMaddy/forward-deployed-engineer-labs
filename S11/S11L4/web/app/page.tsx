import Link from "next/link";
import { listTickets } from "@/lib/api";

export default async function Home() {
  const all = await listTickets({});                       // runs on the server: no API URL or keys in the browser
  const open = all.filter((t) => t.status !== "resolved");
  const cards = [
    { label: "Open", value: open.length },
    { label: "Critical", value: open.filter((t) => t.priority === 1).length },
    { label: "Unassigned", value: open.filter((t) => !t.assignee).length },
  ];
  return (
    <section>
      <h1 className="text-2xl font-semibold">Today</h1>
      <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-3">
        {cards.map((c) => (
          <div key={c.label} className="rounded-xl border bg-white p-4">
            <p className="text-sm text-slate-500">{c.label}</p>
            <p className="text-3xl font-semibold" data-testid={`kpi-${c.label.toLowerCase()}`}>{c.value}</p>
          </div>
        ))}
      </div>
      <Link href="/tickets?priority=1" className="mt-6 inline-block text-brand hover:underline">See critical tickets</Link>
    </section>
  );
}
