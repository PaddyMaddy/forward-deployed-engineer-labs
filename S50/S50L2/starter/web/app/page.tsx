"use client";
import { type FormEvent, useEffect, useState } from "react";
import { getMessages, type Msg, sendMessage, sources, startConversation } from "@/lib/api";

export default function ChatPage() {
  const [id, setId] = useState<number | null>(null);
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [text, setText] = useState("");

  useEffect(() => { startConversation("paddy@paddymaddy.com").then(setId); }, []);
  useEffect(() => {                                   // the greeting, then every new message (a worker's result comes later)
    if (!id) return;
    const load = () => getMessages(id).then((c) => setMsgs(c.messages));
    load();
    const t = setInterval(load, 2000);
    return () => clearInterval(t);
  }, [id]);

  async function send(e: FormEvent) {
    e.preventDefault();
    if (!id || !text.trim()) return;
    const q = text.trim();
    setText("");
    setMsgs((m) => [...m, { role: "customer", text: q }]);
    await sendMessage(id, q);
    setMsgs((await getMessages(id)).messages);
  }

  return (
    <main className="widget">
      <header>PaddyMaddy Support</header>
      <ol className="msgs">
        {msgs.map((m, i) => (
          <li key={i} className={m.role}>{m.text}{sources(m).map((s) => <small key={s.n}>[{s.n}] {s.title}</small>)}</li>
        ))}
      </ol>
      <form onSubmit={send}><input value={text} onChange={(e) => setText(e.target.value)} placeholder="Type your question" /><button>Send</button></form>
    </main>
  );
}
