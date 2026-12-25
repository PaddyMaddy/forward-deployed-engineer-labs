# Cross-system agent: SAP + ServiceNow + a legacy SOAP service, through MCP and LangGraph

Support agents for "Acme Retail (sample)" ask one assistant about orders (SAP S/4HANA), incidents (ServiceNow) and
device warranties (a legacy SOAP service). The assistant reads through MCP servers that run as least-privilege service
accounts, acts only after a person approves, keeps an audit trail, and is measured with evals and traced with Langfuse.

| Folder | What |
|---|---|
| `mocks/` | Local stand-ins: ServiceNow Table API, SAP OData sandbox (read-only), SOAP warranty service |
| `servers/` | One MCP server per system, guard rails (policy, rate limits, call log) |
| `config/` | Service accounts (least privilege) and rate limits |
| `agent/` | LangGraph agent (added lecture by lecture) |
| `docs/` | Design notes, numbered in the order they are written |

Real systems are optional: a ServiceNow PDI and the SAP Business Accelerator Hub sandbox (your own API key) via `.env`.
