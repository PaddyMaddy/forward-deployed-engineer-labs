"use client";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { type Claim, decide, getClaim } from "@/lib/api";

const ROUTE: Record<string, string> = { fast_track: "green", adjuster: "amber", siu: "red" };

function ClaimView() {
  const id = useSearchParams().get("id") ?? "";
  const [c, setC] = useState<Claim | null>(null);
  const [reason, setReason] = useState("");
  const [msg, setMsg] = useState("");
  useEffect(() => { if (id) getClaim(id).then(setC).catch((e) => setMsg(String(e))); }, [id]);
  if (!c) return <p>{msg || "Loading..."}</p>;
  const act = (action: string, route?: string) => decide(c.id, action, reason, route).then((x) => { setC(x); setMsg(`${action} recorded`); }).catch((e) => setMsg(String(e)));
  return (
    <div className="review">
      <section className="card">
        <h2>{c.id} &middot; {c.holder} &middot; {c.policy_no}</h2>
        <p>{String(c.intake.claim.description)}</p>
        <p className="muted">Voice note: {c.intake.transcript}</p>
        <h3>Damage</h3><ul>{c.intake.damage.map((d, i) => <li key={i}>{d.parts.join(", ")} ({d.severity})</li>)}</ul>
        <h3>Policy findings</h3><ul>{c.intake.findings.map((f) => <li key={f.clause}><b>{f.clause}</b> {f.title}: {f.effect} ({f.evidence})</li>)}</ul>
        <h3>Red flags</h3><ul>{c.intake.red_flags.length ? c.intake.red_flags.map((x) => <li key={x} className="error">{x}</li>) : <li>none</li>}</ul>
      </section>
      <section className="card">
        <h2>Proposed route: <span className={`pill ${ROUTE[c.route]}`}>{c.route.replace("_", " ")}</span></h2>
        <p>{c.intake.reasons.join("; ")}</p>
        <p>Payable estimate: ${c.payable.toLocaleString("en-US")} {c.siu_ticket && <>&middot; SIU ticket {c.siu_ticket}</>} {c.payment_doc && <>&middot; paid, SAP doc {c.payment_doc}</>}</p>
        <textarea value={reason} onChange={(e) => setReason(e.target.value)} placeholder="Reason (required for every decision)" rows={3} style={{ width: "100%" }} />
        <div className="actions">
          <button className="primary" disabled={!reason || c.status !== "open"} onClick={() => act("approve")}>Approve and pay</button>
          <button disabled={!reason} onClick={() => act("route", "adjuster")}>Send to adjuster</button>
          <button disabled={!reason} onClick={() => act("route", "siu")}>Refer to SIU</button>
          <button className="danger" disabled={!reason} onClick={() => act("reject")}>Reject</button>
        </div>
        <h3>Decision history</h3><ul>{c.decisions.map((d, i) => <li key={i}>{d.at} {d.by}: {d.action} ({d.reason})</li>)}</ul>
        {msg && <p className="muted">{msg}</p>}
      </section>
    </div>
  );
}

export default function ClaimPage() {
  return <Suspense fallback={<p>Loading...</p>}><ClaimView /></Suspense>;
}
