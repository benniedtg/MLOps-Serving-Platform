"""Tests for mlops_common.logging — the single structured-JSON log path."""

from __future__ import annotations

import io
import json
from typing import Any, cast

import pytest

from mlops_common.logging import LogConfig, configure, log_event


@pytest.fixture
def buf() -> io.StringIO:
    return io.StringIO()


@pytest.fixture(autouse=True)
def _reset_config(buf: io.StringIO) -> None:
    configure(LogConfig(service="test-svc", service_version="t-0.0.1", stream=buf))


def _last_line(buf: io.StringIO) -> dict[str, Any]:
    lines = [line for line in buf.getvalue().splitlines() if line.strip()]
    assert lines, "no log lines emitted"
    return cast(dict[str, Any], json.loads(lines[-1]))


class TestLogEvent:
    def test_emits_single_json_line(self, buf: io.StringIO) -> None:
        log_event("inference", request_id="r1")
        line = _last_line(buf)
        assert line["kind"] == "inference"
        assert line["request_id"] == "r1"

    def test_mandatory_fields_present(self, buf: io.StringIO) -> None:
        log_event("inference", request_id="r1")
        line = _last_line(buf)
        for required in ("ts", "service", "service_version", "kind", "level"):
            assert required in line

    def test_service_and_version_from_config(self, buf: io.StringIO) -> None:
        log_event("system")
        line = _last_line(buf)
        assert line["service"] == "test-svc"
        assert line["service_version"] == "t-0.0.1"

    def test_ts_is_iso8601_utc(self, buf: io.StringIO) -> None:
        log_event("system")
        line = _last_line(buf)
        assert line["ts"].endswith("Z")

    def test_default_level_is_info(self, buf: io.StringIO) -> None:
        log_event("system")
        assert _last_line(buf)["level"] == "info"

    def test_level_override(self, buf: io.StringIO) -> None:
        log_event("error", level="error", reason="x")
        assert _last_line(buf)["level"] == "error"

    def test_unknown_kind_rejected(self, buf: io.StringIO) -> None:
        with pytest.raises(ValueError):
            log_event("not-a-real-kind")

    def test_extra_fields_pass_through(self, buf: io.StringIO) -> None:
        log_event("inference", variant="a", bucket=42)
        line = _last_line(buf)
        assert line["variant"] == "a"
        assert line["bucket"] == 42

    def test_non_json_serializable_value_raises(self, buf: io.StringIO) -> None:
        with pytest.raises(TypeError):
            log_event("system", weird=object())
