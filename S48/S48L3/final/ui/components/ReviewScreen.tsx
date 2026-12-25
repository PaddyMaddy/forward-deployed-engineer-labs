"use client";
import { useCallback, useEffect, useState } from "react";
import { API, approve, type Detail, getInvoice, reject, saveFields } from "@/lib/api";

const LABELS: Record<string, string> = {
  supplier_name: "Supplier", supplier_ein: "Supplier EIN", invoice_id: "Invoice number", invoice_date: "Invoice date",
  po_number: "PO number", bill_to: "Bill to", subtotal: "Subtotal", tax: "Sales tax", total: "Total",
};
const THRESHOLD = 0.9;

function Confidence({ c, source }: { c: number; source: string }) {
  const cls = source.startsWith("human") ? "green" : c === 0 ? "red" : c < THRESHOLD ? "amber" : "green";
  const text = source.startsWith("human") ? "corrected" : c === 0 ? "missing" : `${Math.round(c * 100)}%`;
  return <span className={`pill ${cls}`}>{text}</span>;
}

export function ReviewScreen({ id }: { id: number }) {
  const [d, setD] = useState<Detail | null>(null);
  const [edits, setEdits] = useState<Record<string, string>>({});
  const [msg, setMsg] = useState("");
  const load = useCallback(() => getInvoice(id).then((x) => { setD(x); setEdits({}); }).catch((e) => setMsg(String(e))), [id]);
  useEffect(() => { void load(); }, [load]);
  if (!d) return <p className="muted">{msg || "Loading..."}</p>;
  const f = d.result.extraction.fields;
  const errors = d.result.issues.filter((i) => i.severity === "error").length + d.match_issues.length;

  async function run(action: () => Promise<unknown>, ok: string) {
    try { await action(); setMsg(ok); await load(); } catch (e) { setMsg(String(e)); }
  }

  return (
    <div className="review">
      <section className="card pdf">
        <h2>{d.file} <span className="muted">({d.result.extraction.method})</span></h2>
        <iframe src={`${API}/invoices/${id}/pdf`} title="invoice" />
      </section>
      <section className="card">
        <h2>Extracted fields <span className="muted">status: {d.status}{d.sap_document ? ` · SAP ${d.sap_document}` : ""}</span></h2>
        <table>
          <tbody>
            {Object.keys(LABELS).map((k) => (
              <tr key={k} className={f[k] && f[k].confidence < THRESHOLD ? "low" : ""}>
                <th>{LABELS[k]}</th>
                <td><input value={edits[k] ?? f[k]?.value ?? ""} onChange={(e) => setEdits({ ...edits, [k]: e.target.value })} /></td>
                <td>{f[k] && <Confidence c={f[k].confidence} source={f[k].source} />}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <h3>Line items</h3>
        <table>
          <thead><tr><th>Description</th><th>Qty</th><th>Unit price</th><th>Amount</th></tr></thead>
          <tbody>{d.result.extraction.items.map((it, i) => (
            <tr key={i}><td>{it.description}</td><td>{it.quantity}</td><td>{it.unit_price}</td><td>{it.amount}</td></tr>))}</tbody>
        </table>
        <h3>Checks</h3>
        <ul className="issues">
          {[...d.result.issues, ...d.match_issues].map((i, n) => <li key={n} className={i.severity}>{i.code}: {i.message}</li>)}
          {errors === 0 && d.result.issues.length === 0 && <li className="ok">All checks passed</li>}
        </ul>
        <h3>SAP</h3>
        {d.sap.error && <p className="error">{d.sap.error}</p>}
        {d.sap.supplier ? <p>Supplier {d.sap.supplier.Supplier} &middot; {d.sap.supplier.SupplierName} {d.sap.supplier.PostingIsBlocked && <span className="pill red">blocked</span>}</p>
          : <p className="muted">No SAP supplier for this EIN</p>}
        {d.sap.purchase_order && (
          <table>
            <thead><tr><th>PO item</th><th>Text</th><th>Ordered</th><th>Received</th><th>Price</th></tr></thead>
            <tbody>{d.sap.purchase_order.to_PurchaseOrderItem.results.map((p) => (
              <tr key={p.PurchaseOrderItem}><td>{p.PurchaseOrderItem}</td><td>{p.PurchaseOrderItemText}</td><td>{p.OrderQuantity}</td>
                <td>{d.sap.goods_receipts?.find((g) => g.PurchaseOrderItem === p.PurchaseOrderItem)?.QuantityInEntryUnit ?? "0"}</td><td>{p.NetPriceAmount}</td></tr>))}</tbody>
          </table>
        )}
        <div className="actions">
          <button disabled={!Object.keys(edits).length} onClick={() => run(() => saveFields(id, edits), "Corrections saved and re-validated")}>Save corrections</button>
          <button className="primary" disabled={d.status === "posted"} onClick={() => run(() => approve(id), "Posted to SAP")}>Approve &amp; post</button>
          <button className="danger" onClick={() => { const r = prompt("Reason for rejecting?"); if (r) void run(() => reject(id, r), "Rejected"); }}>Reject</button>
        </div>
        {msg && <p className="muted">{msg}</p>}
      </section>
    </div>
  );
}
