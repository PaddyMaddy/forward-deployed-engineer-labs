"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { type ClaimRow, listClaims } from "@/lib/api";

const ROUTE: Record<string, string> = { fast_track: "green", adjuster: "amber", siu: "red" };

export default function Queue() {
  const [rows, setRows] = useState<ClaimRow[]>([]);
  useEffect(() => { listClaims().then(setRows); }, []);
  return (
    <section className="card">
      <h1>Claims ({rows.length})</h1>
      <table>
        <thead><tr><th>Claim</th><th>Policy</th><th>Holder</th><th>Route</th><th>Status</th><th>Payable (USD)</th><th /></tr></thead>
        <tbody>{rows.map((r) => (
          <tr key={r.id}><td>{r.id}</td><td>{r.policy_no}</td><td>{r.holder}</td><td><span className={`pill ${ROUTE[r.route]}`}>{r.route.replace("_", " ")}</span></td>
            <td>{r.status}</td><td>{r.payable.toLocaleString("en-US")}</td><td><Link href={`/claim?id=${r.id}`}>Open</Link></td></tr>))}</tbody>
      </table>
    </section>
  );
}
