import Link from "next/link";

export default function NotFound() {
  return (
    <div className="rounded-xl border bg-white p-6">
      <h1 className="text-xl font-semibold">Not found</h1>
      <p className="mt-1 text-slate-500">That ticket does not exist.</p>
      <Link href="/tickets" className="mt-3 inline-block text-brand hover:underline">Back to tickets</Link>
    </div>
  );
}
