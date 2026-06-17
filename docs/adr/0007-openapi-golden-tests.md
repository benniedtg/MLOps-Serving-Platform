# ADR 0007: OpenAPI golden-spec contract tests

**Status:** Accepted (2026-06-02)
**Spec reference:** §11.4

## Context

Pydantic schemas are the contract between services; cassettes test round-tripping. But if a Pydantic field changes in a way backward-compatible with cassettes (new optional field, alias), cassettes pass while the API contract drifts.

## Decision

For every HTTP-exposing service, commit `tests/contract/openapi_golden.json` and a test asserting `client.get("/openapi.json").json() == golden`. `make update-openapi-golden` regenerates; committing it is the intentional act.

## Consequences

**Positive:**
- Contract drift fails fast with a diff, one CI layer before cassettes notice.
- The golden file is human-reviewable in PRs.

**Negative:**
- Every legitimate API change requires running `make update-openapi-golden` and committing — small friction.

**Honest:** Pattern used by Stripe and Shopify. Demonstrates contract-testing literacy without being theatrical.
