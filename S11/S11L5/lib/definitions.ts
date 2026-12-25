import { z } from "zod";

export const LoginSchema = z.object({
  email: z.email("Enter a valid email").trim().toLowerCase(),
  password: z.string().min(1, "Enter your password"),
});

export type Role = "admin" | "agent";
export type SessionPayload = { userId: string; name: string; role: Role; expiresAt: string };
export type LoginState = { error?: string; fieldErrors?: { email?: string[]; password?: string[] }; email?: string } | undefined;
