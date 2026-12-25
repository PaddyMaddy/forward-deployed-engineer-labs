"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { listQueue, type Row } from "@/lib/api";

export default function QueuePage() {
  const [rows, setRows] = useState<Row[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    listQueue("review").then(setRows).catch((e) => setError(String(e)));
  }, []);
  return (
    <section className="card">
      <h1>Needs review ({rows.length})</h1>
      {error && <p className="error">{error}</p>}
      <table>
        <thead><tr><th>#</th><th>File</th><th>Status</th><th>Updated</th><th /></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td><td>{r.file}</td><td><span className="pill amber">{r.status}</span></td><td>{r.updated}</td>
              <td><Link href={`/review?id=${r.id}`}>Review &rarr;</Link></td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
