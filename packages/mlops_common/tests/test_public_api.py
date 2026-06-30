"""Test that the public API re-exports the things services should use."""

from __future__ import annotations

import mlops_common


def test_public_api_exposes_logging() -> None:
    assert hasattr(mlops_common, "log_event")
    assert hasattr(mlops_common, "configure")
    assert hasattr(mlops_common, "LogConfig")


def test_public_api_exposes_otel() -> None:
    assert hasattr(mlops_common, "init_telemetry")


def test_public_api_exposes_schemas() -> None:
    for name in (
        "QueryRequest",
        "QueryResponse",
        "FeedbackEvent",
        "DriftMetric",
        "ReindexEvent",
        "SmokeResult",
    ):
        assert hasattr(mlops_common, name), f"missing {name}"


def test_public_api_exposes_psi() -> None:
    assert hasattr(mlops_common, "compute_psi_cluster")


def test_public_api_exposes_ids() -> None:
    for name in ("new_request_id", "hash_user_id", "variant_bucket"):
        assert hasattr(mlops_common, name), f"missing {name}"


def test_dunder_all_is_exactly_the_listed_set() -> None:
    """Bidirectional: __all__ must contain exactly these 14 names — no more, no less.

    Catches both directions: forgotten export AND accidental promotion of an
    internal helper to the public surface.
    """
    expected = {
        "log_event",
        "configure",
        "LogConfig",
        "init_telemetry",
        "QueryRequest",
        "QueryResponse",
        "FeedbackEvent",
        "DriftMetric",
        "ReindexEvent",
        "SmokeResult",
        "compute_psi_cluster",
        "new_request_id",
        "hash_user_id",
        "variant_bucket",
    }
    actual = set(mlops_common.__all__)
    assert actual == expected, (
        f"public API drift: extra={actual - expected} missing={expected - actual}"
    )


def test_private_helpers_not_exported() -> None:
    """Internals (test hooks, type aliases, smoothing constants) stay private."""
    for name in ("_reset_for_tests", "_Field", "_ts", "_EPS", "_Strict"):
        assert name not in mlops_common.__all__, f"{name} should not be in __all__"
