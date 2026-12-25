"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { type Run, PAUSED } from "@/lib/types";
import { ApprovalCard } from "./ApprovalCard";
import { ToolCallCard } from "./ToolCallCard";

const RUN_LABEL: Record<Run["status"], string> = {
  running: "Running", awaiting_approval: "Waiting for your approval", failed: "Failed", completed: "Completed", stopped: "Stopped by a reviewer",
};

export function RunView({ id, reviewer }: { id: string; reviewer: string }) {
  const [run, setRun] = useState<Run | null>(null);
  const [offline, setOffline] = useState(0);                       // consecutive failed polls
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const poll = useCallback(async () => {
    let delay = 700;
    try {
      const res = await fetch(`/api/runs?id=${encodeURIComponent(id)}`, { cache: "no-store" });
      if (!res.ok) throw new Error(String(res.status));
      const next: Run = await res.json();
      setRun(next);
      setOffline(0);
      if (PAUSED.includes(next.status)) return;                    // over, or waiting for approval: act() polls again
    } catch {
      setOffline((n) => { delay = Math.min(10_000, 1000 * 2 ** n); return n + 1; });   // back off while the API is down
    }
    timer.current = setTimeout(poll, delay);
  }, [id]);

  useEffect(() => { void poll(); return () => { if (timer.current) clearTimeout(timer.current); }; }, [poll]);

  async function act(stepId: string, action: "approve" | "reject" | "retry", reason = "") {
    const res = await fetch("/api/runs", { method: "POST", headers: { "Content-Type": "application/json" },
                                           body: JSON.stringify({ id, step: stepId, action, by: reviewer, reason }) });
    if (res.ok) setRun(await res.json());
    if (timer.current) clearTimeout(timer.current);
    void poll();
  }

  if (!run) return <p className="text-slate-500">Loading run...</p>;
  const waiting = run.steps.find((s) => s.status === "awaiting_approval");
  return (
    <div className="space-y-4">
      <header className="flex items-center justify-between">
        <div><h1 className="text-xl font-semibold">{run.goal}</h1><p className="font-mono text-xs text-slate-500">{run.id}</p></div>
        <span className="rounded-full bg-slate-800 px-3 py-1 text-sm text-white" data-testid="run-status">{RUN_LABEL[run.status]}</span>
      </header>
      {offline > 0 && <p role="status" className="rounded-md bg-slate-200 p-2 text-sm">Connection lost. Reconnecting (try {offline})...</p>}
      {waiting && <ApprovalCard step={waiting} onDecide={(d, reason) => act(waiting.id, d, reason)} />}
      <ol className="space-y-3">{run.steps.map((s) => <ToolCallCard key={s.id} step={s} onRetry={() => act(s.id, "retry")} />)}</ol>
    </div>
  );
}
