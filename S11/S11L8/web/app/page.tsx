"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

export default function Home() {
  const router = useRouter();
  const [failures, setFailures] = useState("1");
  async function start() {
    const res = await fetch("/api/runs", { method: "POST", headers: { "Content-Type": "application/json" },
                                           body: JSON.stringify({ number: "INC0010002", note_failures: Number(failures) }) });
    const run = await res.json();
    router.push(`/runs?id=${run.id}`);
  }
  return (
    <section className="rounded-xl border bg-white p-6">
      <h1 className="text-2xl font-semibold">Agent runs</h1>
      <p className="mt-1 text-slate-600">Start the 'Fix VPN drops for INC0010002' run and watch each tool call.</p>
      <label className="mt-4 block text-sm">Simulated ServiceNow failures on the work-note step
        <select value={failures} onChange={(e) => setFailures(e.target.value)} className="ml-2 rounded-md border px-2 py-1">
          <option value="0">0 (all good)</option><option value="1">1 (automatic retry)</option><option value="3">3 (gives up: manual retry)</option>
        </select>
      </label>
      <button onClick={start} className="mt-4 rounded-md bg-brand px-4 py-2 text-white">Start run</button>
    </section>
  );
}
