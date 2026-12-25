export type StepStatus = "queued" | "running" | "waiting_retry" | "succeeded" | "failed" | "awaiting_approval" | "rejected" | "skipped";
export type Step = {
  id: string; tool: string; title: string; args: Record<string, unknown>; risk: "read" | "write"; needs_approval: boolean;
  status: StepStatus; attempts: number; max_attempts: number; started_at: number | null; ended_at: number | null;
  next_retry_at: number | null; output: unknown; error: string | null;
  approval: { decision: "approved" | "rejected"; by: string; reason: string; at: number } | null;
};
export type Run = { id: string; goal: string; status: "running" | "awaiting_approval" | "failed" | "completed" | "stopped"; steps: Step[] };
export const PAUSED: Run["status"][] = ["completed", "failed", "stopped", "awaiting_approval"];   // nothing changes until someone acts
