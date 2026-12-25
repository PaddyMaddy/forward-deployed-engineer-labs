export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const REVIEWER = process.env.NEXT_PUBLIC_REVIEWER ?? "maddy@paddymaddy.com";

export type Field = { value: string | null; confidence: number; source: string };
export type Issue = { code: string; field: string | null; message: string; severity: "error" | "warning" };
export type LineItem = { description: string; quantity: string; unit_price: string; amount: string; confidence: number };
export type Row = { id: number; file: string; status: string; sap_document: string | null; reviewer: string | null; updated: string };
export type PoItem = { PurchaseOrderItem: string; PurchaseOrderItemText: string; OrderQuantity: string; NetPriceAmount: string };
export type Detail = Row & {
  note: string | null;
  result: { extraction: { method: string; fields: Record<string, Field>; items: LineItem[] }; issues: Issue[]; decision: string; min_confidence: number };
  sap: { supplier?: { Supplier: string; SupplierName: string; PostingIsBlocked: boolean } | null;
         purchase_order?: { PurchaseOrder: string; to_PurchaseOrderItem: { results: PoItem[] } } | null;
         goods_receipts?: { PurchaseOrderItem: string; QuantityInEntryUnit: string }[]; error?: string };
  match_issues: Issue[];
};

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", "X-Reviewer": REVIEWER, ...(init?.headers ?? {}) },
    cache: "no-store",
  });
  const body = await res.json();
  if (!res.ok) throw new Error(typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail));
  return body as T;
}

export const listQueue = (status = "review") => call<Row[]>(`/invoices?status=${status}`);
export const getInvoice = (id: number) => call<Detail>(`/invoices/${id}`);
export const saveFields = (id: number, fields: Record<string, string>) =>
  call<Detail>(`/invoices/${id}/fields`, { method: "PUT", body: JSON.stringify({ fields }) });
export const approve = (id: number) => call<Row>(`/invoices/${id}/approve`, { method: "POST" });
export const reject = (id: number, reason: string) =>
  call<Row>(`/invoices/${id}/reject`, { method: "POST", body: JSON.stringify({ reason }) });
