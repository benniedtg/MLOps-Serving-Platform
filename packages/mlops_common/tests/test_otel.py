"""Tests for mlops_common.otel — telemetry SDK wiring."""

from __future__ import annotations

import pytest
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider

from mlops_common.otel import _reset_for_tests, init_telemetry


@pytest.fixture(autouse=True)
def _reset() -> None:
    _reset_for_tests()


def test_init_telemetry_sets_global_tracer_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4318")
    init_telemetry(service_name="my-svc", service_version="v0")
    provider = trace.get_tracer_provider()
    assert isinstance(provider, TracerProvider)


def test_init_telemetry_sets_service_name_resource(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4318")
    monkeypatch.setenv("DEPLOYMENT_ENVIRONMENT", "staging")
    init_telemetry(service_name="my-svc-2", service_version="v1")
    provider = trace.get_tracer_provider()
    attrs = provider.resource.attributes  # type: ignore[attr-defined]
    assert attrs.get("service.name") == "my-svc-2"
    assert attrs.get("service.version") == "v1"
    assert attrs.get("service.namespace") == "mlops"
    assert attrs.get("deployment.environment") == "staging"


def test_init_telemetry_defaults_deployment_environment_to_unknown(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4318")
    monkeypatch.delenv("DEPLOYMENT_ENVIRONMENT", raising=False)
    init_telemetry(service_name="svc", service_version="v0")
    attrs = trace.get_tracer_provider().resource.attributes  # type: ignore[attr-defined]
    assert attrs.get("deployment.environment") == "unknown"


def test_init_telemetry_raises_when_endpoint_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)
    with pytest.raises(RuntimeError, match="OTEL_EXPORTER_OTLP_ENDPOINT"):
        init_telemetry(service_name="svc", service_version="v0")


def test_init_telemetry_is_idempotent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4318")
    init_telemetry(service_name="svc", service_version="v0")
    first = trace.get_tracer_provider()
    init_telemetry(service_name="svc", service_version="v0")
    second = trace.get_tracer_provider()
    assert first is second
