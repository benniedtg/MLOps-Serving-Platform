"""Tests for mlops_common.bq_schemas — BQ table contract."""

from __future__ import annotations

from mlops_common.bq_schemas import TABLES, dump_schemas
from mlops_common.schemas import DriftMetric, ReindexEvent, SmokeResult


def test_tables_dict_lists_expected_tables() -> None:
    expected = {
        "requests_v1",
        "feedback_v1",
        "errors_v1",
        "system_v1",
        "drift_metrics_v1",
        "reindex_events_v1",
        "smoke_results_v1",
        "load_test_results_v1",
    }
    assert set(TABLES.keys()) == expected


def test_every_table_has_ts_field() -> None:
    for name, schema in TABLES.items():
        names = [f["name"] for f in schema]
        assert "ts" in names, f"{name} is missing ts"


def test_every_table_ts_is_timestamp_and_required() -> None:
    for name, schema in TABLES.items():
        ts = next(f for f in schema if f["name"] == "ts")
        assert ts["type"] == "TIMESTAMP", f"{name}.ts wrong type"
        assert ts["mode"] == "REQUIRED", f"{name}.ts not REQUIRED"


def test_drift_metrics_schema_matches_pydantic_model() -> None:
    schema_names = {f["name"] for f in TABLES["drift_metrics_v1"]}
    model_fields = set(DriftMetric.model_fields.keys())
    assert model_fields == schema_names, (
        f"drift_metrics_v1 BQ↔Pydantic drift: "
        f"bq_only={schema_names - model_fields} model_only={model_fields - schema_names}"
    )


def test_reindex_events_schema_matches_pydantic_model() -> None:
    schema_names = {f["name"] for f in TABLES["reindex_events_v1"]}
    model_fields = set(ReindexEvent.model_fields.keys())
    assert model_fields == schema_names, (
        f"reindex_events_v1 BQ↔Pydantic drift: "
        f"bq_only={schema_names - model_fields} model_only={model_fields - schema_names}"
    )


def test_smoke_results_schema_matches_pydantic_model() -> None:
    schema_names = {f["name"] for f in TABLES["smoke_results_v1"]}
    model_fields = set(SmokeResult.model_fields.keys())
    assert model_fields == schema_names, (
        f"smoke_results_v1 BQ↔Pydantic drift: "
        f"bq_only={schema_names - model_fields} model_only={model_fields - schema_names}"
    )


def test_dump_schemas_returns_dict() -> None:
    out = dump_schemas()
    assert isinstance(out, dict)
    assert "requests_v1" in out
    assert isinstance(out["requests_v1"], list)
