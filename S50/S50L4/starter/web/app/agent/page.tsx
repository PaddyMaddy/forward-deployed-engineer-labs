"use client";
import { useEffect, useState } from "react";
import { API, getMessages, type Msg, sources } from "@/lib/api";

type Item = { id: string; conversation_id: string; reason: string; priority: string };
const ME = "maddy@paddymaddy.com";

export default function AgentConsole() {
  const [queue, setQueue] = useState<Item[]>([]);
  const [open, setOpen] = useState<number | null>(null);
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [text, setText] = useState("");
  const post = (path: string, body: object) => fetch(`${API}${path}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

  useEffect(() => {
    const t = setInterval(() => {
      fetch(`${API}/agent/queue`).then((r) => r.json()).then(setQueue);
      if (open) getMessages(open).then((c) => setMsgs(c.messages));
    }, 2000);
    return () => clearInterval(t);
  }, [open]);

  return (
    <main className="console">
      <aside>
        <h2>Waiting ({queue.length})</h2>
        {queue.map((q) => (
          <button key={q.id} className={`item ${q.priority}`} onClick={async () => { await post(`/agent/conversations/${q.conversation_id}/claim`, { agent: ME }); setOpen(Number(q.conversation_id)); }}>
            #{q.conversation_id} &middot; {q.reason}
          </button>
        ))}
      </aside>
      <section>
        <h2>{open ? `Conversation #${open}` : "Pick a conversation"}</h2>
        <ol className="msgs">
          {msgs.map((m, i) => (
            <li key={i} className={m.role}>
              <b>{m.role}</b> {m.text}
              {sources(m).map((s) => <small key={s.n}>[{s.n}] {s.title}</small>)}
              {typeof m.meta?.handoff === "string" && <small>Hand-off: {m.meta.handoff}</small>}
            </li>
          ))}
        </ol>
        {open && (
          <form onSubmit={async (e) => { e.preventDefault(); await post(`/agent/conversations/${open}/reply`, { agent: ME, text }); setText(""); }}>
            <input value={text} onChange={(e) => setText(e.target.value)} placeholder="Reply as Maddy" /><button>Send</button>
            <button type="button" onClick={() => post(`/agent/conversations/${open}/close`, { agent: ME }).then(() => setOpen(null))}>Close</button>
          </form>
        )}
      </section>
    </main>
  );
}
