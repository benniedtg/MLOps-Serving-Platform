# ADR 0006: Smoke verification as a separate Cloud Run Job

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 19

## Context

After Reindex rolls a new revision, someone must verify the new index works against the golden set. Options: Reindex Job runs verification then rolls back if it fails, or a separate Smoke Job runs on a schedule and alerts on degradation.

## Decision

**Separate Smoke Job.** Reindex's responsibility ends at `gcloud run services update`. Cloud Run's startup probe handles "is the revision serving traffic" natively. Smoke Job runs every 15 min (and on Pub/Sub `reindex-complete`) and emits `smoke-degraded` on threshold breach. **It does not auto-rollback.** A human decides.

## Consequences

**Positive:**
- Each job is single-purpose, individually testable, individually scoped in IAM.
- Reindex no longer needs `roles/run.admin`.
- Smoke catches slow degradation, not just bad-deploy failures.

**Negative:**
- Bad deploys take up to 15 min to surface (Pub/Sub trigger shortens to seconds).
- "No auto-rollback" makes the failure mode louder.

**Honest:** Auto-rollback feels powerful but adds failure modes — flaky verification triggers unnecessary rollbacks, and the rollback itself can fail. For this scale, alert-and-let-human-decide is more credible than reinventing Cloud Deploy.
