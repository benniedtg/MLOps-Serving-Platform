# ADR 0004: Cloud Run revision rollout for index reload

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 15, §5.2 step [4]

## Context

After the Reindex Job builds a fresh sqlite-vec index, warm bento instances still serve the old in-memory copy. Options: hot-swap via background polling, Pub/Sub push to reload, or Cloud Run revision rollout via env-var update.

## Decision

**Revision rollout via env-var update.** Reindex Job uploads `artifacts/index/v<ts>/legal.sqlite-vec`, then calls `gcloud run services update bento-a/-b --update-env-vars=INDEX_VERSION=v<ts>`. Cloud Run drains the old revision over ~5 min.

## Consequences

**Positive:**
- No reload code in bento — single-purpose stays clean.
- Cloud Run's startup probe naturally gates bad indexes.
- Rollouts appear in revision history — observable without custom dashboards.

**Negative:**
- Brief cold-start tax during the rollout window.
- Coupling between data refresh and the deployment control plane.

**Honest:** Background polling would be elegant from a pure-engineering standpoint and another moving part to test. We chose the cloud-native answer.
