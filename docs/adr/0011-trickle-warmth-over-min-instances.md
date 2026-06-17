# ADR 0011: Trickle-warmth Cloud Scheduler over min-instances=1

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 21, §5.3

## Context

Cloud Run scale-to-zero produces 15–30s first-request latency. The conventional fix `min-instances=1` forces instance-based billing — ~$10–15/month per always-warm service. For bento-a alone that's half our budget.

## Decision

Use **trickle-warmth**: a Cloud Scheduler job that hits `/health` on gateway and bento-a every 4 minutes. Cost $0 (free tier). Layered with UI cold-start banner and `make warm-up`.

## Consequences

**Positive:**
- Saves $10–15/mo while addressing cold-start UX.

**Negative:**
- Best-effort, not guaranteed. Cloud Run can still scale to zero. Phrase: "usually works" — not "always warm."
- bento-b (10% traffic) intentionally not warmed.

**Honest:** Tradeoff that costs SLO percentile points to save budget. Documented explicitly with the alternative's cost.
