"use server";

import { revalidatePath } from "next/cache";
import { createTicket } from "@/lib/api";

// Called from the chat when the knowledge base has no answer: hand the question to a person.
export async function escalate(question: string): Promise<{ number: string } | { error: string }> {
  const title = `Assistant could not answer: ${question}`.slice(0, 120);
  try {
    const t = await createTicket({ title, description: `Asked in the assistant: ${question}`, priority: 4, queue: "Inquiry", caller: "paddy@paddymaddy.com" });
    revalidatePath("/tickets");
    return { number: t.number };
  } catch {
    return { error: "Could not raise the ticket. Try again." };
  }
}
