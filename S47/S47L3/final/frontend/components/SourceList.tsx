import type { Citation } from "@/lib/api";

export function SourceList({ citations }: { citations: Citation[] }) {
  return (
    <ol className="sources">
      {citations.map((c) => (
        <li key={c.n} id={`src-${c.n}`}>
          <strong>[{c.n}] {c.title}</strong> <span className="muted">&rsaquo; {c.heading} &middot; {c.doc_id}</span>
          <blockquote>{c.snippet}</blockquote>
        </li>
      ))}
    </ol>
  );
}
