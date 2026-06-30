"""BigQuery table schemas — single source of truth.

Terraform's modules/bigquery reads dump_schemas() via local-exec and creates
tables matching these definitions. The drift/reindex/smoke jobs produce rows
that must match. Adding a field here is the intentional act that ripples
through Terraform and the producers — there is no other way to evolve the
schema.

Type vocabulary: BQ types (STRING, INT64, FLOAT64, TIMESTAMP, BOOL).
Modes: REQUIRED, NULLABLE, REPEATED.
"""

from __future__ import annotations

from typing import TypedDict


class _Field(TypedDict):
    name: str
    type: str
    mode: str


def _ts() -> _Field:
    return {"name": "ts", "type": "TIMESTAMP", "mode": "REQUIRED"}


REQUESTS_V1: list[_Field] = [
    _ts(),
    {"name": "service", "type": "STRING", "mode": "REQUIRED"},
    {"name": "service_version", "type": "STRING", "mode": "REQUIRED"},
    {"name": "request_id", "type": "STRING", "mode": "REQUIRED"},
    {"name": "user_id_hash", "type": "STRING", "mode": "REQUIRED"},
    {"name": "kind", "type": "STRING", "mode": "REQUIRED"},
    {"name": "variant", "type": "STRING", "mode": "REQUIRED"},
    {"name": "bucket", "type": "INT64", "mode": "REQUIRED"},
    {"name": "query", "type": "STRING", "mode": "REQUIRED"},
    {"name": "answer", "type": "STRING", "mode": "REQUIRED"},
    {"name": "sources", "type": "STRING", "mode": "REPEATED"},
    {"name": "embed_ms", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "retrieve_ms", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "generate_ms", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "total_ms", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "prompt_tokens", "type": "INT64", "mode": "REQUIRED"},
    {"name": "completion_tokens", "type": "INT64", "mode": "REQUIRED"},
    {"name": "top_score", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "refused", "type": "BOOL", "mode": "REQUIRED"},
    {"name": "generation_perplexity", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "index_version", "type": "STRING", "mode": "REQUIRED"},
    {"name": "model_variant", "type": "STRING", "mode": "REQUIRED"},
    {"name": "status_code", "type": "INT64", "mode": "REQUIRED"},
    {"name": "trace_id", "type": "STRING", "mode": "NULLABLE"},
]

FEEDBACK_V1: list[_Field] = [
    _ts(),
    {"name": "request_id", "type": "STRING", "mode": "REQUIRED"},
    {"name": "rating", "type": "STRING", "mode": "REQUIRED"},
    {"name": "comment", "type": "STRING", "mode": "NULLABLE"},
    {"name": "user_id_hash", "type": "STRING", "mode": "REQUIRED"},
]

ERRORS_V1: list[_Field] = [
    _ts(),
    {"name": "service", "type": "STRING", "mode": "REQUIRED"},
    {"name": "service_version", "type": "STRING", "mode": "REQUIRED"},
    {"name": "request_id", "type": "STRING", "mode": "NULLABLE"},
    {"name": "level", "type": "STRING", "mode": "REQUIRED"},
    {"name": "message", "type": "STRING", "mode": "REQUIRED"},
    {"name": "reason", "type": "STRING", "mode": "NULLABLE"},
]

SYSTEM_V1: list[_Field] = [
    _ts(),
    {"name": "service", "type": "STRING", "mode": "REQUIRED"},
    {"name": "service_version", "type": "STRING", "mode": "REQUIRED"},
    {"name": "event", "type": "STRING", "mode": "REQUIRED"},
]

DRIFT_METRICS_V1: list[_Field] = [
    _ts(),
    {"name": "run_id", "type": "STRING", "mode": "REQUIRED"},
    {"name": "psi", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "recall_at_4", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "recall_delta", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "refusal_rate", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "refusal_delta", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "tokens_p95", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "perplexity_mean", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "negative_feedback_rate_a", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "negative_feedback_delta_a", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "feedback_n_a", "type": "INT64", "mode": "REQUIRED"},
    {"name": "negative_feedback_rate_b", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "negative_feedback_delta_b", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "feedback_n_b", "type": "INT64", "mode": "REQUIRED"},
    {"name": "reindex_recommended", "type": "BOOL", "mode": "REQUIRED"},
    {"name": "lora_recommended", "type": "BOOL", "mode": "REQUIRED"},
    {"name": "decision_reasons", "type": "STRING", "mode": "REPEATED"},
]

REINDEX_EVENTS_V1: list[_Field] = [
    _ts(),
    {"name": "run_id", "type": "STRING", "mode": "REQUIRED"},
    {"name": "version", "type": "STRING", "mode": "REQUIRED"},
    {"name": "status", "type": "STRING", "mode": "REQUIRED"},
]

SMOKE_RESULTS_V1: list[_Field] = [
    _ts(),
    {"name": "variant", "type": "STRING", "mode": "REQUIRED"},
    {"name": "recall_at_4", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "tokens_p95", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "error_rate", "type": "FLOAT64", "mode": "REQUIRED"},
]

LOAD_TEST_RESULTS_V1: list[_Field] = [
    _ts(),
    {"name": "scenario", "type": "STRING", "mode": "REQUIRED"},
    {"name": "rps", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "p50_ms", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "p95_ms", "type": "FLOAT64", "mode": "REQUIRED"},
    {"name": "error_rate", "type": "FLOAT64", "mode": "REQUIRED"},
]

TABLES: dict[str, list[_Field]] = {
    "requests_v1": REQUESTS_V1,
    "feedback_v1": FEEDBACK_V1,
    "errors_v1": ERRORS_V1,
    "system_v1": SYSTEM_V1,
    "drift_metrics_v1": DRIFT_METRICS_V1,
    "reindex_events_v1": REINDEX_EVENTS_V1,
    "smoke_results_v1": SMOKE_RESULTS_V1,
    "load_test_results_v1": LOAD_TEST_RESULTS_V1,
}


def dump_schemas() -> dict[str, list[_Field]]:
    """Return the full table → field-list mapping. Consumed by Terraform local-exec."""
    return {name: list(schema) for name, schema in TABLES.items()}
