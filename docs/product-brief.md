ModelMesh: Product Brief

Status: v0.1 · Owner: Neelam Tripathi · Date: December 2026

1. Who is it for?

Platform and backend teams that run LLM features in production and call more than one model provider (or expect to).

2. What problem does it solve?
Provider lock-in. Every provider has its own SDK, error format and pricing, so switching is a rewrite.
No cost control. Spend is only visible on the invoice, per provider, with no per-team or per-app cap.
No failover. When one provider is slow, rate-limited or down, the feature goes down with it.
No quality regression checks. A prompt or model change can silently make answers worse, and nothing blocks the release.
PII leaks. Personal data (for example Aadhaar, PAN, phone numbers) can reach third-party providers and logs.
3. What does it do?

ModelMesh is a single OpenAI-compatible API in front of several model providers: local models, Gemini, and later Vertex AI, Bedrock, Azure and a self-hosted vLLM model. It routes each request by cost, latency or quality, falls back automatically when a provider fails, and caches repeated or similar requests. It enforces per-tenant API keys, rate limits and budgets, redacts PII, and screens for prompt injection. A CI check runs a golden evaluation set on every pull request and blocks changes that lower quality.

4. Non-goals
Billing or payments
A public, hosted SaaS
Fine-tuning models (that is project P4)
Retrieval-augmented generation (that is project P2)
Replacing mature gateways in real production use (this is a portfolio and learning project)
5. Success metrics (targets to measure, not promises)
Gateway overhead, excluding provider time: p95 under 50 ms on a local run
Semantic cache: report hit rate and wrong-hit rate at the chosen threshold
Fallback success: share of requests recovered when the primary provider fails, under injected faults
Eval gate: a deliberately introduced regression is blocked in CI
Cost: cost per request reported for each model and route
Security: red-team pass rate before and after the guard layer
6. Competitors studied

Notes below come from public docs and pricing pages read in December 2026. Re-check before quoting them in an interview, because features and prices change.

Product	Model	Does well	Gap ModelMesh will address
LiteLLM	Open source (MIT), self-hosted proxy plus Python SDK	Very broad provider coverage behind one OpenAI-style API, with virtual keys, budgets, spend tracking, fallbacks, caching and an admin UI in the free version	No built-in quality gate that fails a pull request on an eval regression. Indian-specific PII patterns and DPDP-aware design are not its focus
Portkey	Open-source gateway plus hosted platform with paid tiers	Strong observability (logs, traces), guardrails, prompt management and a polished console	The strongest governance and observability features sit in the hosted product. A fully self-hosted, free reference with cost-and-quality routing is the opening
OpenRouter	Hosted marketplace; prepaid credits	One key and one balance for hundreds of models, provider-level routing and fallbacks, no markup on token prices (a fee applies when buying credits)	Hosted only: requests pass through a third party, so data control, tenant budgets and PII redaction before egress are limited. No self-hosted option

Verify each "gap" yourself in the docs before you rely on it. Where a competitor turns out to have the feature, change the row rather than the claim.

7. Positioning line

A self-hostable, local-first LLM gateway with a CI quality gate, India-aware PII redaction, and reference infrastructure-as-code for three clouds.

8. Open questions
Which routing policy should be the default: cheapest, fastest or best quality?
What is the smallest golden dataset that still catches real regressions?
Which Indian PII patterns matter most for a first release?