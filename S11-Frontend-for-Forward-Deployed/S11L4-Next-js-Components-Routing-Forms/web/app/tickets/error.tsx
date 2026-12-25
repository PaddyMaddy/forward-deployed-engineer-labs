"use client";

// Shown when a server component under /tickets throws (for example, the backend is down).
export default function TicketsError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-6">
      <h2 className="font-semibold text-red-800">Could not load tickets</h2>
      <p className="mt-1 text-sm text-red-700">The tickets service did not answer. Try again in a moment.</p>
      <button onClick={reset} className="mt-3 rounded-md bg-red-700 px-3 py-1.5 text-sm text-white">Try again</button>
    </div>
  );
}
