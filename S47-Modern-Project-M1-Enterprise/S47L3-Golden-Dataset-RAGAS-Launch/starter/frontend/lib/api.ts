import { type IPublicClientApplication, InteractionRequiredAuthError } from "@azure/msal-browser";
import { API_SCOPES, API_URL, AUTH_MODE } from "./authConfig";

export type Citation = { n: number; doc_id: string; title: string; heading: string; chunk_id: string; snippet: string };
export type Answer = { answer: string; citations: Citation[]; abstained: boolean; reason: string; retrieved: number };
export type DocInfo = { doc_id: string; title: string; classification: string; updated: string };
export type Me = { user: string; tenant: string; groups: string[]; roles: string[] };

async function authHeaders(msal: IPublicClientApplication | null): Promise<Record<string, string>> {
  if (AUTH_MODE === "dev") {
    return {
      "X-User": process.env.NEXT_PUBLIC_DEV_USER ?? "paddy@paddymaddy.com",
      "X-Tenant": process.env.NEXT_PUBLIC_DEV_TENANT ?? "paddymaddy",
      "X-Groups": process.env.NEXT_PUBLIC_DEV_GROUPS ?? "all-staff",
    };
  }
  if (!msal) throw new Error("MSAL not ready");
  const account = msal.getActiveAccount() ?? msal.getAllAccounts()[0];
  if (!account) throw new Error("Please sign in");
  try {
    const r = await msal.acquireTokenSilent({ scopes: API_SCOPES, account });
    return { Authorization: `Bearer ${r.accessToken}` };
  } catch (e) {
    if (e instanceof InteractionRequiredAuthError) {
      const r = await msal.acquireTokenPopup({ scopes: API_SCOPES, account });
      return { Authorization: `Bearer ${r.accessToken}` };
    }
    throw e;
  }
}

async function call<T>(msal: IPublicClientApplication | null, path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json", ...(await authHeaders(msal)) },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) throw new Error(`${res.status} ${(await res.json().catch(() => ({}))).detail ?? res.statusText}`);
  return (await res.json()) as T;
}

export const getMe = (m: IPublicClientApplication | null) => call<Me>(m, "/me");
export const getDocuments = (m: IPublicClientApplication | null) => call<DocInfo[]>(m, "/documents");
export const ask = (m: IPublicClientApplication | null, question: string, docFilter: string[]) =>
  call<Answer>(m, "/ask", { question, doc_filter: docFilter.length ? docFilter : null });
