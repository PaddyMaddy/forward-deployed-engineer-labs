import Link from "next/link";

export default function Home() {
  return (
    <section className="rounded-xl border bg-white p-8">
      <h1 className="text-2xl font-semibold">PaddyMaddy Console</h1>
      <p className="mt-2 text-slate-600">Internal tools for the service desk team.</p>
      <Link href="/dashboard" className="mt-6 inline-block rounded-md bg-brand px-4 py-2 text-white">Open the dashboard</Link>
    </section>
  );
}
