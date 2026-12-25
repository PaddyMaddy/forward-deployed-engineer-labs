import { RunView } from "@/components/RunView";

// /runs?id=run_x (a query parameter keeps every file name plain; a dynamic segment app/runs/[id] works the same way)
export default async function RunPage({ searchParams }: { searchParams: Promise<{ id?: string }> }) {
  const { id } = await searchParams;
  if (!id) return <p className="text-slate-500">No run selected.</p>;
  return <RunView key={id} id={id} reviewer="Paddy" />;
}
