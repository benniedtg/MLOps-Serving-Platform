"""mlops_common — shared utilities for the MLOps serving platform.

Public API:
  - Logging: log_event, configure, LogConfig
  - OTel: init_telemetry
  - Schemas: QueryRequest, QueryResponse, FeedbackEvent, DriftMetric,
            ReindexEvent, SmokeResult
  - PSI: compute_psi_cluster
  - IDs: new_request_id, hash_user_id, variant_bucket

Submodule-only (intentionally not re-exported):
  - bq_schemas.{TABLES, dump_schemas}  — consumed by Terraform local-exec
  - psi.psi_from_distributions         — lower-level helper used by compute_psi_cluster
  - logging._reset_for_tests / otel._reset_for_tests — test-only hooks
"""

from mlops_common.ids import hash_user_id, new_request_id, variant_bucket
from mlops_common.logging import LogConfig, configure, log_event
from mlops_common.otel import init_telemetry
from mlops_common.psi import compute_psi_cluster
from mlops_common.schemas import (
    DriftMetric,
    FeedbackEvent,
    QueryRequest,
    QueryResponse,
    ReindexEvent,
    SmokeResult,
)

__all__ = [
    "DriftMetric",
    "FeedbackEvent",
    "LogConfig",
    "QueryRequest",
    "QueryResponse",
    "ReindexEvent",
    "SmokeResult",
    "compute_psi_cluster",
    "configure",
    "hash_user_id",
    "init_telemetry",
    "log_event",
    "new_request_id",
    "variant_bucket",
]
