# ADR 0012: Every alert and DLQ is a committed artifact

**Status:** Accepted (2026-06-02)
**Spec reference:** §3 decision 22, §10.1

## Context

It's easy to write "alert fires" in a spec and never wire it. The user found exactly this in our first draft — a "smoke_failed" alert that existed only as words.

## Decision

Every Grafana alert is a **committed JSON file** in `infra/modules/grafana_cloud/alerts/`. Every Pub/Sub topic has a declared DLQ subscription with a `dlq-notifier` Cloud Function. §10.1 of the spec is the canonical list (10 rules).

## Consequences

**Positive:**
- Reviewers can verify alerts exist by looking at the file, not trusting prose.
- New failure modes cannot be silently un-alerted.

**Negative:**
- More IaC surface.

**Honest:** "We have alerting" without committed artifacts is theater. This ADR makes the artifact the contract.
