"use client";

import { useRef, useState } from "react";
import Link from "next/link";
import { escalate } from "@/app/actions";
import { readSse } from "@/lib/sse";

type Source = { n: number; id: string; title: string; url: string };
type Turn = { question: string; answer: string; sources: Source[]; status: "streaming" | "done" | "stopped" | "error"; error?: string; ticket?: string };

// Turn "text [1] more [2]" into text with superscript links to the matching source.
function WithCitations({ text, sources }: { text: string; sources: Source[] }) {
  return (
    <>
      {text.split(/(\[\d+\])/).map((part, i) => {
        const m = part.match(/^\[(\d+)\]$/);
        const src = m ? sources.find((s) => s.n === Number(m[1])) : undefined;
        if (!src) return <span key={i}>{part}</span>;
        return (
          <sup key={i}>
            <a href={src.url} target="_blank" rel="noopener noreferrer" title={src.title} className="font-semibold text-brand hover:underline">[{src.n}]</a>
          </sup>
        );
      })}
    </>
  );
}

export function Chat() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [input, setInput] = useState("");
  const abort = useRef<AbortController | null>(null);
  const busy = turns.at(-1)?.status === "streaming";

  const update = (fn: (t: Turn) => Turn) => setTurns((all) => [...all.slice(0, -1), fn(all.at(-1)!)]);

  async function ask(question: string) {
    setInput("");
    setTurns((all) => [...all, { question, answer: "", sources: [], status: "streaming" }]);
    abort.current = new AbortController();
    try {
      const res = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
                                            body: JSON.stringify({ question }), signal: abort.current.signal });
      if (!res.ok || !res.body) throw new Error(`The chat service answered ${res.status}`);
      for await (const ev of readSse(res.body)) {
        const data = JSON.parse(ev.data);
        if (ev.event === "sources") update((t) => ({ ...t, sources: data }));
        else if (ev.event === "token") update((t) => ({ ...t, answer: t.answer + data.text }));
        else if (ev.event === "done") update((t) => ({ ...t, status: "done" }));
        else if (ev.event === "error") update((t) => ({ ...t, status: "error", error: data.message }));
      }
    } catch (e) {
      if (e instanceof DOMException && e.name === "AbortError") update((t) => ({ ...t, status: "stopped" }));
      else update((t) => ({ ...t, status: "error", error: e instanceof Error ? e.message : String(e) }));
    }
  }

  return (
    <div className="flex h-[80vh] flex-col rounded-xl border bg-white">
      <div className="flex-1 space-y-6 overflow-y-auto p-6" aria-live="polite">
        {turns.length === 0 && <p className="text-slate-500">Ask about VPN, passwords, payroll exports or laptop batteries.</p>}
        {turns.map((t, i) => (
          <div key={i} className="space-y-2" data-testid="turn">
            <p className="ml-auto w-fit max-w-[80%] rounded-2xl bg-brand px-4 py-2 text-white">{t.question}</p>
            <div className="max-w-[85%] rounded-2xl bg-slate-100 px-4 py-3" data-testid="answer">
              <WithCitations text={t.answer} sources={t.sources} />
              {t.status === "streaming" && <span className="ml-0.5 inline-block h-4 w-2 animate-pulse bg-slate-400 align-middle" aria-hidden />}
              {t.status === "stopped" && <p className="mt-2 text-xs text-slate-500">Stopped.</p>}
              {t.status === "error" && (
                <p role="alert" className="mt-2 text-sm text-red-700">{t.error}{" "}
                  <button className="underline" onClick={() => ask(t.question)}>Retry</button></p>
              )}
            </div>
            {t.status === "done" && t.sources.length === 0 && (
              t.ticket
                ? <p className="text-sm" data-testid="ticket">Ticket <Link href="/tickets" className="font-mono text-brand underline">{t.ticket}</Link> raised. The service desk will reply.</p>
                : <div className="space-y-1"><button className="rounded-md border px-3 py-1 text-sm" onClick={async () => {
                    const r = await escalate(t.question);
                    setTurns((all) => all.map((x, j) => (j === i ? { ...x, ticket: "number" in r ? r.number : undefined, error: "error" in r ? r.error : undefined } : x)));
                  }}>Raise a ticket for this</button>
                  {t.error && <p role="alert" className="text-sm text-red-700">{t.error}</p>}</div>
            )}
            {t.sources.length > 0 && (
              <ol className="ml-1 space-y-1 text-sm" data-testid="sources">
                {t.sources.map((s) => (
                  <li key={s.n}><span className="font-semibold">[{s.n}]</span>{" "}
                    <a href={s.url} target="_blank" rel="noopener noreferrer" className="text-brand hover:underline">{s.title}</a>
                    <span className="ml-1 text-slate-400">{s.id}</span></li>
                ))}
              </ol>
            )}
          </div>
        ))}
      </div>
      <form className="flex gap-2 border-t p-4" onSubmit={(e) => { e.preventDefault(); if (input.trim() && !busy) void ask(input.trim()); }}>
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask the knowledge base..." aria-label="Question"
               className="flex-1 rounded-md border px-3 py-2" />
        {busy
          ? <button type="button" onClick={() => abort.current?.abort()} className="rounded-md bg-slate-700 px-4 py-2 text-white">Stop</button>
          : <button className="rounded-md bg-brand px-4 py-2 text-white">Send</button>}
      </form>
    </div>
  );
}
