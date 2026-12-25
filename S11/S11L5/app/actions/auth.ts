"use server";

import type { Route } from "next";
import { redirect } from "next/navigation";
import { z } from "zod";
import { LoginSchema, type LoginState } from "@/lib/definitions";
import { createSession, deleteSession } from "@/lib/session";
import { checkCredentials } from "@/lib/users";

const attempts = new Map<string, { n: number; until: number }>();   // per-email throttle (use Redis with several servers)

export async function login(_state: LoginState, formData: FormData): Promise<LoginState> {
  const parsed = LoginSchema.safeParse({ email: formData.get("email"), password: formData.get("password") });
  if (!parsed.success) return { fieldErrors: z.flattenError(parsed.error).fieldErrors, email: String(formData.get("email") ?? "") };
  const { email, password } = parsed.data;
  const a = attempts.get(email);
  if (a && a.n >= 5 && a.until > Date.now()) return { error: "Too many attempts. Try again in 15 minutes.", email };
  const user = checkCredentials(email, password);
  if (!user) {
    attempts.set(email, { n: (a?.n ?? 0) + 1, until: Date.now() + 15 * 60_000 });
    return { error: "Invalid email or password.", email };          // never say which one was wrong
  }
  attempts.delete(email);
  await createSession(user);
  const next = String(formData.get("next") ?? "");
  const safe = next.startsWith("/") && !next.startsWith("//");       // only local paths: no open redirect
  redirect((safe ? next : "/dashboard") as Route);
}

export async function logout(): Promise<void> {
  await deleteSession();
  redirect("/login");
}
