# ADR 0005: No cross-variant retry on Bento failure

**Status:** Accepted (2026-06-02)
**Spec reference:** §5.1 error handling

## Context

When bento-a (or bento-b) times out or returns 5xx, the obvious resilience move is to retry against the other variant.

## Decision

**Do not retry.** Return 503 to the user with `Retry-After: 5`. Log the failure with the original variant. Let the user retry; their next request is re-hashed.

## Consequences

**Positive:**
- A/B experiment data stays clean — failures attributed to the variant that failed.
- One less code path; one less thing to test.

**Negative:**
- One user-visible 503 per real failure instead of a transparent fallback.
- Resilience story is weaker.

**Honest:** Deliberate tradeoff favoring experiment integrity over user-perceived uptime. For a real product where SLO matters more than data fidelity, retry would be correct. Documented in the spec as a non-defense.
