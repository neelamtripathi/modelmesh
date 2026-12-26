# ADR-001: Expose an OpenAI-compatible API

Status: Accepted · Date: December 2026 · Deciders: Neelam Tripathi

## Context

ModelMesh sits between client applications and several model providers. Clients need one stable interface, and the gateway needs a request and response shape that it can translate to and from each provider's own format.

Most client libraries, agent frameworks and developer tools (OpenAI SDKs, LangChain, LlamaIndex and many coding assistants) can be pointed at an OpenAI-style endpoint by changing a base URL. Competing gateways such as LiteLLM and OpenRouter also expose this shape, so users expect it.

## Decision

The gateway exposes an **OpenAI-compatible HTTP API**:

- `POST /v1/chat/completions` (with Server-Sent Events streaming) is the first endpoint, built in step 1.5.
- `POST /v1/embeddings` and `GET /v1/models` follow when needed (embeddings are needed for the semantic cache).
- Gateway-specific controls (routing policy, tags, tenant, cache bypass) are passed through headers or an optional, clearly namespaced extension field, so standard clients keep working unchanged.
- Errors are normalized into the OpenAI error shape, whatever the upstream provider returned.

Newer OpenAI endpoints (for example the Responses API) are not part of v1 of the gateway. Revisit this once the core is stable and if clients need it.

## Alternatives considered

### A. Custom API designed for ModelMesh

- **For:** full freedom; can model routing, budgets and cache hints as first-class fields; no inherited quirks.
- **Against:** every client needs a new SDK or hand-written integration; no existing tool works out of the box; more documentation and maintenance; weak adoption story for a portfolio project.

### B. Anthropic-style Messages API

- **For:** clean message and content-block model; good fit for tool use and long-form content.
- **Against:** far fewer tools and SDKs speak it as a generic gateway interface; most gateway users and frameworks default to the OpenAI shape, so adoption friction is higher.

### C. Pass-through of each provider's native API

- **For:** no translation loss; every provider feature is available immediately.
- **Against:** clients stay coupled to providers, which defeats the purpose of a gateway; routing and fallback between providers become impossible because request shapes differ.

## Consequences

**Positive**

- Existing SDKs and frameworks work by changing the base URL, which makes demos and the P0 MAUI client simple.
- Providers are hidden behind one contract, so routing, fallback and caching are possible.
- Behaviour can be compared directly with other gateways.

**Negative and risks**

- The common shape is a lowest common denominator: provider-specific features (such as special caching controls or reasoning options) need extension fields or are unavailable.
- Translation code in each adapter can lose or distort details (tool-call formats, finish reasons, usage counts). Contract tests (step 1.3) are required to catch this.
- We depend on a shape controlled by another company. If it changes, we must follow or pin a version.
- Streaming behaviour differs between providers, so SSE normalization needs careful testing.

## Revisit when

- Clients need features that cannot be expressed through the chosen shape.
- A newer OpenAI endpoint becomes the default for the tools we want to support.
