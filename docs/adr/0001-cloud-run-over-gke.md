# ADR 0001: Cloud Run as primary runtime (GKE as portfolio artifact only)

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 1, §1 budget envelope

## Context

The platform must demonstrate containerised serving and autoscaling on a portfolio-level GCP budget of $10–20/month. GKE Autopilot has a fixed ~$72/month control-plane cost before a single pod runs. Self-managed GKE on a single preemptible node is fragile and contradicts "handles decent volume".

## Decision

Run all production services on **Cloud Run** with scale-to-zero. Include GKE/Triton/Ray Serve as **portfolio artifacts** under `alt-serving/`, validated in CI via a single-node `kind` cluster smoke test.

## Consequences

**Positive:**
- Real production cost stays inside $2–8/month (spec §12).
- Cloud Run native features (revision rollout, startup probes, traffic management) reduce hand-rolled deployment logic.

**Negative:**
- Cold-start tax on idle services (mitigated via trickle-warmth — see ADR 0011).
- "Production K8s" claim becomes structural, not continuous.

**Honest:** A hiring manager who asks "but you've never run it on real GKE?" gets the truthful "no — here's the artifact, here's the cost analysis in `docs/cost-report.md`." We do not pretend otherwise.
