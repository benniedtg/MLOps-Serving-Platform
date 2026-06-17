# ADR 0003: sqlite-vec on GCS over pgvector on Cloud SQL

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 11

## Context

The RAG corpus needs a vector store. Budget options: pgvector on Cloud SQL db-f1-micro (~$8/mo), Firestore vector search, sqlite-vec stored as a GCS blob and loaded into bento at cold start.

## Decision

Use **sqlite-vec** on GCS. The whole index for a ~5k-document legal corpus is well under 10 MB; bento downloads it on startup and queries it in-process.

## Consequences

**Positive:**
- $0 storage and query cost.
- No external dependency on a vector DB during inference.
- Re-indexing composes cleanly with revision rollout (ADR 0004).

**Negative:**
- Index size is capped by what fits in memory on the smallest Cloud Run tier.
- Cold-start tax includes the GCS download.

**Honest:** Production-realistic reviewers will note pgvector is conventional. Cost report shows the explicit $8/mo we save. If traffic 10×'d, pgvector becomes correct — documented in `docs/cost-report.md` forward-looking section.
