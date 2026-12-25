// Stateless session: a signed JWT (HS256) in an httpOnly cookie. jose works in both the Node.js and Edge runtimes.
import "server-only";
import { jwtVerify, SignJWT } from "jose";
import { cookies } from "next/headers";
import type { Role, SessionPayload } from "./definitions";

const COOKIE = "session";
const HOURS = 8;

function key(): Uint8Array {
  const secret = process.env.SESSION_SECRET;
  if (!secret || secret.length < 32) throw new Error("SESSION_SECRET missing or shorter than 32 characters (see .env.example)");
  return new TextEncoder().encode(secret);
}

export async function encrypt(payload: SessionPayload): Promise<string> {
  return new SignJWT(payload).setProtectedHeader({ alg: "HS256" }).setIssuedAt().setExpirationTime(`${HOURS}h`).sign(key());
}

export async function decrypt(token: string | undefined): Promise<SessionPayload | null> {
  if (!token) return null;
  try {
    const { payload } = await jwtVerify<SessionPayload>(token, key(), { algorithms: ["HS256"] });
    return payload;
  } catch {
    return null;                                                    // bad signature, expired, malformed
  }
}

export async function createSession(user: { id: string; name: string; role: Role }): Promise<void> {
  const expiresAt = new Date(Date.now() + HOURS * 3600_000);
  const token = await encrypt({ userId: user.id, name: user.name, role: user.role, expiresAt: expiresAt.toISOString() });
  (await cookies()).set(COOKIE, token, {
    httpOnly: true,                                                 // JavaScript in the page cannot read it
    secure: process.env.NODE_ENV === "production",                  // HTTPS only in production
    sameSite: "lax",                                                // not sent on cross-site POSTs
    path: "/",
    expires: expiresAt,
  });
}

export async function deleteSession(): Promise<void> {
  (await cookies()).delete(COOKIE);
}

export const SESSION_COOKIE = COOKIE;
