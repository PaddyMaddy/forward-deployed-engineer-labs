"use client";
import { type IPublicClientApplication } from "@azure/msal-browser";
import { useMsal } from "@azure/msal-react";
import { type FormEvent, useEffect, useState } from "react";
import { type Answer, ask, type DocInfo, getDocuments, getMe, type Me } from "@/lib/api";
import { API_SCOPES, AUTH_MODE } from "@/lib/authConfig";
import { DocFilter } from "./DocFilter";
import { SourceList } from "./SourceList";

type Turn = { q: string; a?: Answer; error?: string };

function useClient(): { msal: IPublicClientApplication | null; signedIn: boolean; signIn: () => void } {
  const { instance, accounts } = useMsal(); // outside MsalProvider (dev mode) this returns a harmless default
  if (AUTH_MODE === "dev") return { msal: null, signedIn: true, signIn: () => {} };
  return { msal: instance, signedIn: accounts.length > 0, signIn: () => void instance.loginRedirect({ scopes: API_SCOPES }) };
}

export function Chat() {
  const { msal, signedIn, signIn } = useClient();
  const [me, setMe] = useState<Me | null>(null);
  const [docs, setDocs] = useState<DocInfo[]>([]);
  const [filter, setFilter] = useState<string[]>([]);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!signedIn) return;
    getMe(msal).then(setMe).catch(() => setMe(null));
    getDocuments(msal).then(setDocs).catch(() => setDocs([]));
  }, [signedIn, msal]);

  async function onAsk(e: FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    const q = question.trim();
    setQuestion("");
    setBusy(true);
    setTurns((t) => [...t, { q }]);
    try {
      const a = await ask(msal, q, filter);
      setTurns((t) => t.map((x, i) => (i === t.length - 1 ? { ...x, a } : x)));
    } catch (err) {
      setTurns((t) => t.map((x, i) => (i === t.length - 1 ? { ...x, error: String(err) } : x)));
    } finally {
      setBusy(false);
    }
  }

  if (!signedIn) {
    return (
      <section className="card center">
        <h1>PaddyMaddy Knowledge Copilot</h1>
        <p className="muted">Sign in with your work account to ask the company&apos;s policies.</p>
        <button onClick={signIn}>Sign in with Microsoft</button>
      </section>
    );
  }

  return (
    <div className="layout">
      <aside className="card">
        <h2>Workspace</h2>
        {me && (
          <p className="tenant">
            <span className="badge">{me.tenant}</span> {me.user}
            <br />
            <span className="muted">groups: {me.groups.join(", ") || "none"}</span>
          </p>
        )}
        <DocFilter docs={docs} selected={filter} onChange={setFilter} />
      </aside>
      <section className="card chat">
        <h1>Ask the policies</h1>
        <div className="turns">
          {turns.map((t, i) => (
            <article key={i} className="turn">
              <p className="q">{t.q}</p>
              {t.error && <p className="error">{t.error}</p>}
              {t.a && (
                <>
                  <p className={t.a.abstained ? "a abstained" : "a"}>{t.a.answer}</p>
                  {!t.a.abstained && <SourceList citations={t.a.citations} />}
                </>
              )}
              {!t.a && !t.error && <p className="muted">Searching your documents...</p>}
            </article>
          ))}
        </div>
        <form onSubmit={onAsk} className="ask">
          <input value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="e.g. What is the hotel limit per night?" />
          <button disabled={busy}>{busy ? "Asking..." : "Ask"}</button>
        </form>
      </section>
    </div>
  );
}
