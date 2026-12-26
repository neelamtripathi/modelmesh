# ADR-002: Core technology stack

Status: Accepted (review at the end of Phase 1) · Date: December 2026 · Deciders: Neelam Tripathi

## Context

ModelMesh must be easy to build alone, cheap to run on a laptop and a free cloud tier, and credible as a production-style system. It is also a learning project, so the stack should exercise skills that AI engineering roles ask for. Each choice below was compared with at least two alternatives.

## Decision summary

| Area | Chosen | Main alternatives |
|---|---|---|
| API framework | FastAPI (Python 3.12, Pydantic v2) | Flask, Django REST, Node (Fastify), .NET minimal API |
| Primary database | PostgreSQL | MySQL, SQLite, MongoDB |
| Vector search for semantic cache | pgvector (inside Postgres) | Qdrant, Chroma, Redis vector search, FAISS |
| Cache and rate limiting | Redis | Memcached, in-process cache, Postgres-only |
| Admin dashboard | Blazor | React, plain server-rendered templates |

## 1. FastAPI (with Pydantic v2)

**Why:** async by default (important when waiting on slow model calls and streaming), request and response validation through Pydantic, automatic OpenAPI docs, and the strongest ecosystem for AI work (Presidio, DeepEval, MLflow, OpenTelemetry, vLLM clients). It is also the stack most AI engineer job posts mention.

**Alternatives**

- **Flask:** simpler and familiar, but async support and typed validation are add-ons, so more glue code for streaming and schemas.
- **Django REST Framework:** batteries included (ORM, admin), but heavier, and its sync-first design is a poorer fit for streaming proxy workloads.
- **Node with Fastify:** excellent for I/O-bound proxies, but the evaluation, PII and ML tooling we need is mostly Python, so we would bridge languages.
- **.NET minimal API:** the strongest language for you personally and very fast, but it would remove the main learning goal (Python AI backends) and the libraries listed above.

**Trade-offs we accept:** Python is slower per request than Go, Rust or .NET, and the GIL limits CPU-bound work. Gateway work is mostly waiting on the network, so this should be acceptable, but the load test in step 11.1 must prove it. If gateway overhead misses the target, a rewrite of the hot path is the fallback.

## 2. PostgreSQL

**Why:** relational data (tenants, keys, usage, budgets) needs transactions and constraints; mature migrations with Alembic; free and available as a managed service on every cloud.

**Alternatives**

- **SQLite:** zero setup, fine for early dev, but weak under concurrent writes and not representative of production.
- **MySQL:** a reasonable choice, but we want pgvector and Postgres is more common in AI stacks.
- **MongoDB:** flexible documents, but usage and budget accounting is naturally relational and benefits from transactions.

**Trade-offs:** more operational weight than SQLite; usage logging at high volume may need partitioning or a separate analytics store later.

## 3. pgvector for the semantic cache

**Why:** the semantic cache needs nearest-neighbour search over embeddings. Keeping vectors in the same Postgres instance means one fewer service to run, deploy and secure, and tenant isolation can use ordinary SQL filters. For a cache of thousands to low millions of entries it is sufficient.

**Alternatives**

- **Qdrant:** purpose-built vector database with strong filtering and performance at scale; costs an extra service to run and operate. A better choice if the cache grows very large or search latency becomes a bottleneck. We will use it in P2 (RAG), which gives a direct comparison.
- **Redis vector search:** very low latency and already in the stack, but it ties more logic to Redis, and the vector feature set and licensing depend on the Redis distribution used.
- **FAISS or Chroma:** fast to prototype, but in-process or single-node, with weaker multi-tenant filtering and persistence for a shared service.

**Trade-offs:** pgvector's approximate indexes need tuning, and at large scale it will be slower and more demanding on the database than a dedicated engine. The similarity threshold, not the index, is the larger risk (wrong cache hits), and is handled in step 3.6.

## 4. Redis

**Why:** fast shared state across several gateway instances: exact-match response cache, token-bucket rate limits and short-lived counters.

**Alternatives**

- **In-process cache:** simplest and fastest, but not shared between instances and lost on restart, so rate limits and caches would be inconsistent when scaled out.
- **Memcached:** good for plain caching, but lacks the data structures and atomic scripting that rate limiting is easiest with.
- **Postgres only:** one fewer service, but frequent counter updates and cache lookups add load to the primary database and are slower.

**Trade-offs:** another stateful service to run and secure. Redis licensing changed in recent years and a community fork (Valkey) exists; check the current licence terms before choosing a distribution or a managed service. The code should use only standard Redis commands so either works.

## 5. Blazor (admin dashboard)

**Why:** it is built in C#, which is your deepest skill, so effort goes into the admin features and not a new frontend framework. It also makes the portfolio distinctive (a Python AI gateway with a .NET admin client), and it uses the same typed-client thinking as P0.

**Alternatives**

- **React (with TypeScript):** by far the most common frontend skill in job posts, with a huge component ecosystem. Choosing Blazor is a deliberate trade of market breadth for speed and distinctiveness.
- **Server-rendered templates (for example Jinja with HTMX):** keeps everything in Python and has the smallest footprint, but does not exercise your existing strengths.

**Trade-offs:** two languages and two build pipelines in one repo; the admin UI talks to a Python admin API, so a typed contract (OpenAPI to generated C# client) must be kept in sync. The dashboard is not on the critical path, so if it slows the project down, it can be replaced by a minimal React or HTMX page without affecting the gateway.

## Consequences

- Most of the system is Python, with one .NET component, so CI needs both toolchains.
- Postgres plus Redis are required even for local development, so docker compose is mandatory from Phase 3.
- Using pgvector first and Qdrant in P2 gives a real, measured comparison to discuss in interviews.

## Revisit when

- The load test shows gateway overhead above the target.
- Semantic-cache search latency or recall becomes a bottleneck.
- The Blazor dashboard costs more than a few sessions beyond the plan.
