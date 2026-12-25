import { Suspense } from "react";
import { Filters } from "@/components/Filters";
import { TicketTable } from "@/components/TicketTable";
import { listTickets } from "@/lib/api";

type Search = { q?: string; priority?: string; status?: string };

async function Results({ filters }: { filters: Search }) {
  const tickets = await listTickets(filters);
  return (
    <>
      <p className="mb-2 text-sm text-slate-500" data-testid="count">{tickets.length} ticket{tickets.length === 1 ? "" : "s"}</p>
      <TicketTable tickets={tickets} />
    </>
  );
}

// Next.js 16: searchParams is a Promise; await it. The table streams in behind its own Suspense boundary,
// keyed by the filters, so the skeleton shows again whenever the filters change.
export default async function TicketsPage({ searchParams }: { searchParams: Promise<Search> }) {
  const filters = await searchParams;
  return (
    <section>
      <h1 className="mb-4 text-2xl font-semibold">Tickets</h1>
      <Suspense><Filters /></Suspense>
      <Suspense key={JSON.stringify(filters)} fallback={<TableSkeleton />}>
        <Results filters={filters} />
      </Suspense>
    </section>
  );
}

function TableSkeleton() {
  return <div className="animate-pulse rounded-xl border bg-white p-6 text-slate-400" role="status">Loading tickets...</div>;
}
