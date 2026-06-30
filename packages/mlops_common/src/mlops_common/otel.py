"""OpenTelemetry SDK wiring.

`init_telemetry(service_name, service_version)` configures a TracerProvider
with an OTLP HTTP exporter. The exporter endpoint is read from the standard
`OTEL_EXPORTER_OTLP_ENDPOINT` env var (set per-service in Terraform).
Idempotent.
"""

from __future__ import annotations

import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.util._once import Once

_initialized = False


def init_telemetry(*, service_name: str, service_version: str) -> None:
    """Install global TracerProvider with OTLP exporter. Idempotent.

    Requires `OTEL_EXPORTER_OTLP_ENDPOINT` in the environment — without it,
    `OTLPSpanExporter` would silently fall back to `http://localhost:4318`
    and every span would be dropped. We fail loud instead (spec §8.2).
    """
    if not os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
        raise RuntimeError(
            "OTEL_EXPORTER_OTLP_ENDPOINT must be set before calling init_telemetry()"
        )
    global _initialized
    if _initialized:
        return
    resource = Resource.create(
        {
            "service.name": service_name,
            "service.version": service_version,
            "service.namespace": "mlops",
            "deployment.environment": os.environ.get("DEPLOYMENT_ENVIRONMENT", "unknown"),
        }
    )
    provider = TracerProvider(resource=resource)
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)
    _initialized = True


def _reset_for_tests() -> None:
    """Test-only hook. Do NOT call from production code.

    `trace.set_tracer_provider` is gated by a one-shot `Once` primitive — once
    a provider is installed, later calls are silent no-ops. To make each test
    see a fresh provider we have to reset both our local flag AND the SDK's
    internal `Once` and cached `_TRACER_PROVIDER`. Private API by necessity;
    contained here so production code never has to know about it.
    """
    global _initialized
    _initialized = False
    trace._TRACER_PROVIDER_SET_ONCE = Once()
    trace._TRACER_PROVIDER = None
