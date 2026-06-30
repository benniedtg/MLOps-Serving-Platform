# ADR 0008: Workload Identity Federation for GitHub Actions

**Status:** Accepted (2026-06-02)
**Spec reference:** §9.1

## Context

GitHub Actions needs to authenticate to GCP. The legacy approach is a service account JSON key stored as a GitHub secret — a long-lived credential.

## Decision

Use **Workload Identity Federation** binding the GitHub OIDC issuer to a GCP service account. No JSON keys. Federation trusts GitHub's signed OIDC token per-repo and per-branch.

## Consequences

**Positive:**
- Zero long-lived credentials. Compromise window measured in minutes.
- No "rotate the key" runbook.

**Negative:**
- One-time Terraform setup is more complex than a JSON key.
- Federation is harder to debug when it misbehaves.

**Honest:** Current GCP-recommended pattern. Legacy keys on a portfolio project signal "stopped learning in 2021."
