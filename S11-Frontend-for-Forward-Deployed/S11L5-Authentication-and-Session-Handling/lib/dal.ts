// Data Access Layer: the real authorization check, close to the data. proxy.ts is only an early, optimistic check.
import "server-only";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";
import { decrypt, SESSION_COOKIE } from "./session";
import { findUser } from "./users";

export const verifySession = cache(async () => {
  const session = await decrypt((await cookies()).get(SESSION_COOKIE)?.value);
  if (!session) redirect("/login");
  return session;
});

export const getUser = cache(async () => {
  const session = await verifySession();
  const user = findUser(session.userId);
  if (!user) redirect("/login");
  return user;
});
