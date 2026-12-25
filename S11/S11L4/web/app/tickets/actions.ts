"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { z } from "zod";
import { ApiError, createTicket, type Priority } from "@/lib/api";

const Schema = z.object({
  title: z.string().trim().min(5, "At least 5 characters").max(120),
  description: z.string().trim().max(2000).default(""),
  priority: z.coerce.number().int().min(1).max(4).transform((n) => n as Priority),
  queue: z.enum(["Network", "Hardware", "Software", "Access", "Inquiry"]),
  caller: z.email("Enter a valid email"),
});

export type FormState = { errors?: Partial<Record<keyof z.infer<typeof Schema> | "form", string[]>>; values?: Record<string, string> };

// A Server Action: runs on the server when the form is submitted (works even before JavaScript loads).
export async function createTicketAction(_prev: FormState, formData: FormData): Promise<FormState> {
  const values = Object.fromEntries(formData) as Record<string, string>;
  const parsed = Schema.safeParse(values);
  if (!parsed.success) return { errors: z.flattenError(parsed.error).fieldErrors, values };
  let number: string;
  try {
    number = (await createTicket(parsed.data)).number;
  } catch (e) {
    return { errors: { form: [e instanceof ApiError ? `The tickets service refused the ticket (${e.status}).` : "The tickets service is not reachable."] }, values };
  }
  revalidatePath("/tickets");
  redirect(`/tickets/${number}`);                           // outside try/catch: redirect works by throwing
}
