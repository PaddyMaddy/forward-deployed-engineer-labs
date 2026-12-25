"use client";

import { useEffect, useState } from "react";
import type { Step } from "@/lib/types";

const ICON: Record<Step["status"], { mark: string; cls: string; label: string }> = {
  queued: { mark: "○", cls: "text-slate-400", label: "Queued" },
  running: { mark: "◐", cls: "text-sky-600 animate-spin", label: "Running" },
  waiting_retry: { mark: "↻", cls: "text-amber-600", label: "Waiting to retry" },
  succeeded: { mark: "✓", cls: "text-emerald-600", label: "Succeeded" },
  failed: { mark: "✕", cls: "text-red-600", label: "Failed" },
  awaiting_approval: { mark: "!", cls: "text-amber-600", label: "Needs approval" },
  rejected: { mark: "⊘", cls: "text-slate-500", label: "Rejected" },
  skipped: { mark: "–", cls: "text-slate-300", label: "Skipped" },
};

function Countdown({ until }: { until: number }) {
  const [now, setNow] = useState(() => Date.now() / 1000);
  useEffect(() => { const id = setInterval(() => setNow(Date.now() / 1000), 250); return () => clearInterval(id); }, []);
  return <>{Math.max(0, Math.ceil(until - now))}s</>;
}

export function ToolCallCard({ step, onRetry }: { step: Step; onRetry: () => void }) {
  const icon = ICON[step.status];
  const finished = step.status === "succeeded" || step.status === "failed";
  const secs = finished && step.started_at && step.ended_at ? (step.ended_at - step.started_at).toFixed(1) : null;
  return (
    <li className="rounded-xl border bg-white p-4" data-testid={`step-${step.id}`} data-status={step.status}>
      <div className="flex items-center gap-3">
        <span aria-hidden className={`inline-block w-5 text-center text-lg ${icon.cls}`}>{icon.mark}</span>
        <div className="flex-1">
          <p className="font-medium">{step.title}</p>
          <p className="font-mono text-xs text-slate-500">{step.tool}({Object.entries(step.args).map(([k, v]) => `${k}=${JSON.stringify(v)}`).join(", ")})</p>
        </div>
        <span className={`rounded-full px-2 py-0.5 text-xs ${step.risk === "write" ? "bg-amber-100 text-amber-800" : "bg-slate-100 text-slate-600"}`}>{step.risk}</span>
        <span className="w-36 text-right text-sm" data-testid="status-label">{icon.label}{secs && ` in ${secs}s`}</span>
      </div>
      {step.attempts > 1 && <p className="mt-2 text-xs text-slate-500" data-testid="attempts">Attempt {step.attempts} of {step.max_attempts}</p>}
      {step.status === "waiting_retry" && step.next_retry_at && (
        <p className="mt-2 text-sm text-amber-700" role="status">{step.error}. Retrying automatically in <Countdown until={step.next_retry_at} />.</p>
      )}
      {step.status === "failed" && (
        <div role="alert" className="mt-2 flex items-center gap-3 rounded-md bg-red-50 p-2 text-sm text-red-800">
          <span className="flex-1">{step.error} (gave up after {step.attempts} attempts)</span>
          <button onClick={onRetry} className="rounded-md bg-red-700 px-3 py-1 text-white">Retry step</button>
        </div>
      )}
      {step.approval && (
        <p className="mt-2 text-xs text-slate-500" data-testid="decision">{step.approval.decision === "approved" ? "Approved" : "Rejected"} by {step.approval.by}{step.approval.reason && `: ${step.approval.reason}`}</p>
      )}
      {step.output != null && (
        <details className="mt-2 text-sm"><summary className="cursor-pointer text-slate-600">Output</summary>
          <pre className="mt-1 overflow-x-auto rounded-md bg-slate-900 p-3 text-xs text-slate-100">{JSON.stringify(step.output, null, 2)}</pre></details>
      )}
    </li>
  );
}
