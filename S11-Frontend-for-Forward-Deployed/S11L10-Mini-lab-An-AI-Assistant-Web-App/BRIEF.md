# PaddyMaddy Assistant: mini-lab brief

Build an assistant web app that answers from the knowledge base with citations, hands unanswered questions to people as
tickets, and gives the operations team their own tools, all on ONE backend API.

```
 Browser ──> web/ (Next.js 16)
              ├─ /            chat UI (streams /api/chat, citations, Stop, "Raise a ticket")
              ├─ /tickets     server-rendered table
              ├─ /api/chat    Route Handler: streams the backend SSE through
              └─ actions.ts   Server Action: escalate() -> POST /api/tickets
                     │  server-side only (API_BASE_URL)
                     v
              backend/ (FastAPI)  /api/chat (SSE)  /api/tickets  /api/health
                     ^
 Operators ──> ops_tools/console.py (Gradio)  and  ops_tools/dashboard.py (Streamlit)
```

## Acceptance criteria
1. A KB question streams an answer with clickable citations [n] and a source list.
2. An unanswerable question offers "Raise a ticket for this"; clicking it creates a ticket (INC...) that appears on /tickets.
3. The browser never calls the backend directly (no backend URL or keys in client code).
4. The operator console suggests a queue for a ticket and assigns it; the dashboard shows "Raised by the assistant".
5. `pytest -q backend` and `pytest -q ops_tools` pass; `npm run build` passes (type check included).
