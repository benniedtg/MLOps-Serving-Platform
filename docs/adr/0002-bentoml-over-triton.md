# ADR 0002: BentoML as primary serving framework

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 2

## Context

The serving framework must run cleanly on Cloud Run (OCI image, HTTP entry, fast cold start), support arbitrary frameworks (llama.cpp), and produce reviewer-credible artifacts. Candidates: BentoML, NVIDIA Triton, Ray Serve.

## Decision

Use **BentoML** as the primary serving framework on Cloud Run. Ship Triton config and a Ray Serve deployment spec as `alt-serving/` portfolio artifacts; both validated in CI.

## Consequences

**Positive:**
- BentoML's @service decorator + bentofile.yaml produce a single OCI image suited to Cloud Run.
- Framework-agnostic — we wrap llama.cpp without bending the framework.
- Built-in OpenAPI spec feeds the golden-spec contract tests (ADR 0007).

**Negative:**
- BentoML is less well-known than Triton in the broader inference ecosystem.
- Adaptive batching is less mature than Triton's; for 500 req/day this does not bite.

**Honest:** Triton would be more impressive *if* we ran it. We don't — see `alt-serving/triton/` and the CI smoke proving the config parses.
