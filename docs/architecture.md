# ModelMesh: Architecture v0

Status: draft v0 · Date: December 2026 · Related: [ADR-001](adr/001-openai-compatible-api.md), [ADR-002](adr/002-tech-stack.md)

## 1. Request flow

```mermaid
flowchart LR
  C[Client / MAUI app] --> A[Auth + rate limit]
  A --> G[PII redaction + injection guard]
  G --> K{Cache hit?}
  K -- yes --> R[Response]
  K -- no --> RT[Router + budget check]
  RT --> P1[Gemini / Ollama / vLLM]
  RT --> P2[Vertex AI]
  RT --> P3[Bedrock]
  RT --> P4[Azure OpenAI / Foundry]
  P1 --> O[Output guard]
  P2 --> O
  P3 --> O
  P4 --> O
  O --> U[Usage + cost accounting]
  U --> R
  U --> OBS[(OTel, Langfuse, Prometheus, Grafana)]
  RT --> DB[(Postgres + Redis)]
```

## 2. Components

| Component | Responsibility | Built in phase |
|---|---|---|
| API layer | OpenAI-compatible endpoints, streaming (SSE), error normalization | 1 |
| Auth and rate limit | Hashed API keys, per-tenant limits | 3 |
| PII redaction and injection guard | Remove personal data and screen hostile prompts before any provider call | 4 |
| Cache | Exact-match cache, then semantic cache | 3 |
| Router | Pick a model by policy (cheapest, fastest, best quality, rule-based), check budget | 2, 3 |
| Provider adapters | One adapter per provider behind a common interface | 1, 9, 10 |
| Reliability layer | Timeouts, retries, fallbacks, circuit breaker | 2 |
| Output guard | Screen responses before returning them | 4 |
| Usage and cost accounting | Token counts, cost per request, budget updates | 3 |
| Observability | Traces, metrics, LLM traces, dashboards | 5 |
| Eval and CI gate | Golden dataset run on every pull request | 6 |
| Admin dashboard | Tenants, keys, budgets, usage (Blazor) | 8 |

## 3. Key design rules

1. **Adapter pattern.** The router never knows which provider it is talking to. Adding a provider means one new adapter and one registry entry.
2. **Tenant isolation everywhere.** Cache keys, usage rows and budgets are always scoped to a tenant.
3. **Redact before egress.** PII is removed before a request leaves the gateway and before anything is logged.
4. **Fail safe.** If a guard or cache component errors, the gateway degrades (skips the cache, returns an error) and never silently skips a security check.
5. **Everything measurable.** Each request records latency, tokens, cost, cache result, route taken and fallbacks used.

## 4. Deployment views (planned)

- **Local:** docker compose with the gateway, Postgres, Redis, Langfuse, Prometheus and Grafana, plus Ollama on the host.
- **Local Kubernetes:** Helm chart on kind (Phase 7).
- **Cloud:** serverless containers per cloud, one at a time, inside each free window (Phase 9).

## 5. Known open points

- Which routing policy is the default.
- How the semantic-cache similarity threshold is chosen (decided by measurement in step 3.6).
- Whether streaming responses are cached (initial answer: no).
