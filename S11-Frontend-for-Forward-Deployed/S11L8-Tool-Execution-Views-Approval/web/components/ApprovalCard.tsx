"use client";

import { useState } from "react";
import type { Step } from "@/lib/types";

// Human in the loop: the run waits here. Say exactly what will change, for whom, and make Reject need a reason.
export function ApprovalCard({ step, onDecide }: { step: Step; onDecide: (d: "approve" | "reject", reason: string) => Promise<void> }) {
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const decide = async (d: "approve" | "reject") => { setBusy(true); try { await onDecide(d, reason); } finally { setBusy(false); } };
  return (
    <section aria-labelledby="approval-title" className="rounded-xl border-2 border-amber-300 bg-amber-50 p-5" data-testid="approval">
      <h2 id="approval-title" className="font-semibold text-amber-900">Approval needed: {step.title}</h2>
      <p className="mt-1 text-sm text-amber-900">
        The agent wants to run <code className="font-mono">{step.tool}</code> for <strong>{String(step.args.user)}</strong>.
        This signs the user out of the VPN and issues a new profile. It cannot be undone, but the user can sign in again.
      </p>
      <label className="mt-3 block text-sm">Reason (required to reject)
        <textarea value={reason} onChange={(e) => setReason(e.target.value)} rows={2} className="mt-1 block w-full rounded-md border bg-white px-2 py-1" />
      </label>
      <div className="mt-3 flex gap-2">
        <button disabled={busy} onClick={() => decide("approve")} className="rounded-md bg-emerald-700 px-4 py-2 text-white disabled:opacity-50">Approve</button>
        <button disabled={busy || !reason.trim()} onClick={() => decide("reject")} className="rounded-md border border-slate-400 px-4 py-2 disabled:opacity-50">Reject</button>
      </div>
    </section>
  );
}
