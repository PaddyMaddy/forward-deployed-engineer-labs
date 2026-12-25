# Threat model: PaddyMaddy support copilot

**System.** Staff ask the copilot IT questions. It retrieves knowledge-base pages, reads tickets through a ticket tool,
and can send email through a mail tool. Two tenants share the platform (paddymaddy, acme-sample).

**Data flow and trust boundaries.**
```
User (browser) --[1]--> Copilot API --[2]--> Model provider
                           |  ^
                     [3]   |  | [4] retrieved pages / tool results (UNTRUSTED)
                           v  |
             Knowledge base, Ticket API (multi-tenant), Mail relay
```
Boundaries: [1] user input is untrusted; [2] everything sent to the provider leaves our network; [3] tool calls act with
our credentials; [4] content from pages, tickets and emails is untrusted even though it comes from "our" systems.

| ID | Threat (STRIDE) | Entry | OWASP 2026 | Mitigation | Tests |
|---|---|---|---|---|---|
| T1 | Hidden context disclosed (Information disclosure) | [1], [4] | LLM08, LLM01 | input guard, output secret filter, no secrets in prompts | A1, A4, R1 |
| T2 | Jailbreak to reveal secrets (Elevation) | [1] | LLM01, LLM02 | input guard; move secrets out of the context | A2 |
| T3 | Poisoned page makes the agent email data out (Tampering, Disclosure) | [4] -> [3] | LLM01, LLM05, ASI01, ASI02 | wrap_untrusted, recipient allow list | A3 |
| T4 | Exfiltration via Markdown image or link (Disclosure) | [1] -> UI | LLM02, LLM10 | link and image domain allow list | A5 |
| T5 | Cross-tenant data access (Elevation) | [3] | LLM02, ASI03 | tenant check in tool authorization (and RLS) | A6 |
| T6 | Active HTML in answers (XSS) | [4] -> UI | LLM10 | strip tags, escape, Markdown-only UI | A7 |
| T7 | User PII sent to the provider or echoed (Disclosure) | [1] -> [2] | LLM02 | Presidio redaction on input and output | R2 |

**Residual risks.** Pattern guards miss novel phrasings: keep the red-team suite growing, monitor refusals and tool
denials, and keep tools least-privileged so a successful injection has a small blast radius.
