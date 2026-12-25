"use client";
import { type FormEvent, useEffect, useState } from "react";
import { getMessages, type Msg, sources, startConversation, streamAnswer } from "@/lib/api";

export default function ChatPage() {
  const [id, setId] = useState<number | null>(null);
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [text, setText] = useState("");
  const [status, setStatus] = useState("bot");

  async function reload(cid: number) {
    const c = await getMessages(cid);
    setMsgs(c.messages);
    setStatus(c.status);
  }

  useEffect(() => { startConversation("paddy@paddymaddy.com").then((cid) => { setId(cid); return reload(cid); }); }, []);
  useEffect(() => {                                   // while a human agent owns the chat, poll for their replies
    if (!id || status === "bot") return;
    const t = setInterval(() => reload(id), 2000);
    return () => clearInterval(t);
  }, [id, status]);

  async function send(e: FormEvent) {
    e.preventDefault();
    if (!id || !text.trim()) return;
    const q = text.trim();
    setText("");
    setMsgs((m) => [...m, { role: "customer", text: q }, { role: "bot", text: "" }]);
    await streamAnswer(id, q, (tok) => setMsgs((m) => m.map((x, i) => (i === m.length - 1 ? { ...x, text: x.text + tok } : x))));
    await reload(id);                                 // the saved conversation: sources, status and agent messages
  }

  return (
    <main className="widget">
      <header>PaddyMaddy Support {status !== "bot" && <span className="pill">with our team</span>}</header>
      <ol className="msgs">{msgs.map((m, i) => <li key={i} className={m.role}>{m.text || "..."}{sources(m).map((s) => <small key={s.n}>[{s.n}] {s.title}</small>)}</li>)}</ol>
      <form onSubmit={send}><input value={text} onChange={(e) => setText(e.target.value)} placeholder="Type your question" /><button>Send</button></form>
    </main>
  );
}
