"use client";

import { useActionState } from "react";
import { login } from "@/app/actions/auth";

const field = "mt-1 block w-full rounded-md border px-3 py-2";

export function LoginForm({ next }: { next: string }) {
  const [state, action, pending] = useActionState(login, undefined);
  return (
    <form action={action} className="space-y-4">
      <input type="hidden" name="next" value={next} />
      {state?.error && <p role="alert" className="rounded-md bg-red-50 p-2 text-sm text-red-800">{state.error}</p>}
      <label className="block text-sm font-medium">Email
        <input name="email" type="email" autoComplete="username" defaultValue={state?.email} className={field} />
      </label>
      {state?.fieldErrors?.email && <p className="text-sm text-red-700">{state.fieldErrors.email[0]}</p>}
      <label className="block text-sm font-medium">Password
        <input name="password" type="password" autoComplete="current-password" className={field} />
      </label>
      {state?.fieldErrors?.password && <p className="text-sm text-red-700">{state.fieldErrors.password[0]}</p>}
      <button disabled={pending} className="w-full rounded-md bg-brand py-2 font-medium text-white disabled:opacity-50">
        {pending ? "Signing in..." : "Sign in"}
      </button>
    </form>
  );
}
