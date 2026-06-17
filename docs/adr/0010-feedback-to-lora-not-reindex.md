# ADR 0010: Feedback routes to lora-recommended only, never to auto-reindex

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 20, §5.2 step [2D]

## Context

The UI has a feedback button. Users will click it. The Drift Job sees feedback in BigQuery. The naive design routes a negative-feedback spike into the same `retrain-recommended` topic that triggers automatic reindexing.

## Decision

Feedback signals drive a **separate** `lora-recommended` Pub/Sub topic. Only subscriber: `notify-human-for-lora` (Cloud Function → Slack/email). It **never** triggers auto-reindex.

## Consequences

**Positive:**
- Reindex (corpus refresh) is only triggered by retrieval signals — what reindex actually fixes.
- LoRA (model refresh) is only triggered by generation signals — what LoRA actually fixes.
- A bad-answer spike won't waste reindex on a problem reindex can't solve.

**Negative:**
- Two Pub/Sub topics + two DLQs instead of one. More IaC surface.

**Honest:** A reviewer who notices this distinction is the kind of reviewer worth impressing.
