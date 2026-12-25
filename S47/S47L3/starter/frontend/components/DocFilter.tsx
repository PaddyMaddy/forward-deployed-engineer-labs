"use client";
import type { DocInfo } from "@/lib/api";

export function DocFilter({ docs, selected, onChange }: { docs: DocInfo[]; selected: string[]; onChange: (v: string[]) => void }) {
  const toggle = (id: string) => onChange(selected.includes(id) ? selected.filter((x) => x !== id) : [...selected, id]);
  return (
    <div>
      <h3>Search in</h3>
      <p className="muted">{selected.length ? `${selected.length} selected` : "All documents you can access"}</p>
      <ul className="chips">
        {docs.map((d) => (
          <li key={d.doc_id}>
            <button className={selected.includes(d.doc_id) ? "chip on" : "chip"} onClick={() => toggle(d.doc_id)} title={`updated ${d.updated}`}>
              {d.title} {d.classification === "confidential" && <span className="lock">confidential</span>}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
