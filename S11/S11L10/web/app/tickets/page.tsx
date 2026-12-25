import { TicketTable } from "@/components/TicketTable";
import { listTickets } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function TicketsPage() {
  const tickets = await listTickets({});
  return (
    <section>
      <h1 className="mb-4 text-2xl font-semibold">Tickets</h1>
      <p className="mb-2 text-sm text-slate-500" data-testid="count">{tickets.length} tickets</p>
      <TicketTable tickets={tickets} />
    </section>
  );
}
