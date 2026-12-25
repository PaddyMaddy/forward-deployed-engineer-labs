import Link from "next/link";
import { notFound } from "next/navigation";
import { PriorityBadge } from "@/components/PriorityBadge";
import { getTicket } from "@/lib/api";

export default async function TicketDetail({ params }: { params: Promise<{ number: string }> }) {
  const { number } = await params;                          // dynamic segment [number]
  const t = await getTicket(number);
  if (!t) notFound();
  return (
    <article className="rounded-xl border bg-white p-6">
      <p className="font-mono text-sm text-slate-500">{t.number}</p>
      <h1 className="mt-1 text-2xl font-semibold">{t.title}</h1>
      <dl className="mt-4 grid grid-cols-2 gap-2 text-sm sm:grid-cols-4">
        <div><dt className="text-slate-500">Priority</dt><dd><PriorityBadge priority={t.priority} /></dd></div>
        <div><dt className="text-slate-500">Queue</dt><dd>{t.queue}</dd></div>
        <div><dt className="text-slate-500">Status</dt><dd>{t.status.replace("_", " ")}</dd></div>
        <div><dt className="text-slate-500">Assignee</dt><dd>{t.assignee ?? "Unassigned"}</dd></div>
      </dl>
      {t.description && <p className="mt-4 whitespace-pre-wrap">{t.description}</p>}
      <Link href="/tickets" className="mt-6 inline-block text-brand hover:underline">Back to tickets</Link>
    </article>
  );
}
