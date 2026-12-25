"use client";

import { useActionState } from "react";
import { createTicketAction, type FormState } from "../actions";

const field = "mt-1 block w-full rounded-md border px-2 py-1.5";

export function NewTicketForm() {
  const [state, action, pending] = useActionState<FormState, FormData>(createTicketAction, {});
  const err = (k: keyof NonNullable<FormState["errors"]>) =>
    state.errors?.[k]?.map((m) => <p key={m} className="mt-1 text-sm text-red-700">{m}</p>);
  return (
    <form action={action} className="max-w-xl space-y-4 rounded-xl border bg-white p-6" noValidate>
      {err("form")}
      <label className="block text-sm font-medium">Title
        <input name="title" defaultValue={state.values?.title} className={field} aria-invalid={!!state.errors?.title} />
      </label>{err("title")}
      <label className="block text-sm font-medium">Description
        <textarea name="description" defaultValue={state.values?.description} rows={4} className={field} />
      </label>
      <div className="grid grid-cols-2 gap-4">
        <label className="block text-sm font-medium">Priority
          <select name="priority" defaultValue={state.values?.priority ?? "3"} className={field}>
            <option value="1">P1 Critical</option><option value="2">P2 High</option><option value="3">P3 Moderate</option><option value="4">P4 Low</option>
          </select>
        </label>
        <label className="block text-sm font-medium">Queue
          <select name="queue" defaultValue={state.values?.queue ?? "Network"} className={field}>
            {["Network", "Hardware", "Software", "Access", "Inquiry"].map((q) => <option key={q}>{q}</option>)}
          </select>
        </label>
      </div>
      <label className="block text-sm font-medium">Caller email
        <input name="caller" type="email" defaultValue={state.values?.caller ?? "paddy@paddymaddy.com"} className={field} />
      </label>{err("caller")}
      <button disabled={pending} className="rounded-md bg-brand px-4 py-2 text-white disabled:opacity-50">
        {pending ? "Creating..." : "Create ticket"}
      </button>
    </form>
  );
}
