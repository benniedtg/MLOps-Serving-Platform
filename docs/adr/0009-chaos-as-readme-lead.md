# ADR 0009: Chaos drill recording as README lead artifact

**Status:** Accepted (2026-06-02)
**Spec reference:** §11.6

## Context

The chaos-recovery test is the highest-signal artifact in the testing pyramid. Hiding it in a nightly CI run buries it.

## Decision

Generate a split-screen GIF (k6 console + Grafana `serving_overview`) from the same chaos script nightly CI runs. Commit at `docs/media/chaos_recovery.gif`. Lead asset in `README.md`. Generated via `make chaos-demo-record` against staging using Playwright Grafana capture.

## Consequences

**Positive:**
- The single most impressive technical artifact is the *first thing a reviewer sees*.
- Generation is automated and committed — the GIF is verifiable.

**Negative:**
- README weight is larger.
- If Cloud Run has a slow day, the recording shows it. We *do not* re-record for polish (acceptance: <60s recovery, not <30s).

**Honest:** Theater for a good cause. Reviewers spend ~30 seconds on the README; that time should hit them with the strongest signal.
