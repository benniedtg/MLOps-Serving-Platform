# ADR 0013: Split retrain-recommended and lora-recommended into two topics

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 20 (companion to ADR 0010)

## Context

Drift produces two kinds of decision: "retrieval index is stale" and "model outputs are degrading." Initially we routed both through one Pub/Sub topic with subscribers filtering by attribute. That conflates retrieval and generation lifecycles.

## Decision

Two independent Pub/Sub topics: `retrain-recommended` (retrieval → Reindex Job) and `lora-recommended` (generation → notify-human-for-lora). Each has its own DLQ.

## Consequences

**Positive:**
- Independent subscriber semantics. Independent DLQ triage.
- IAM is clearer.

**Negative:**
- Two topics where one would have worked. More Terraform.

**Honest:** Single-topic-with-attributes is a common shortcut. Two topics is the boring, correct answer.
