"""Tests for mlops_common.logging — the single structured-JSON log path."""

from __future__ import annotations

import io
import json
from datetime import datetime
from typing import Any, cast

import pytest

import mlops_common.logging as _logging_module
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
        lines = buf.getvalue().splitlines()
        assert len(lines) == 1, f"expected 1 line, got {len(lines)}: {lines!r}"
        payload = json.loads(lines[0])
        assert payload["kind"] == "inference"
        assert payload["request_id"] == "r1"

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
        ts = line["ts"]
        assert ts.endswith("Z"), f"ts must end with Z (UTC): {ts!r}"
        parsed = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        assert parsed.tzinfo is not None
        assert parsed.utcoffset().total_seconds() == 0  # type: ignore[union-attr]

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

    def test_unknown_level_rejected(self, buf: io.StringIO) -> None:
        with pytest.raises(ValueError, match="unknown log level"):
            log_event("system", level="DEBUG")  # type: ignore[arg-type]

    @pytest.mark.parametrize("reserved", ["ts", "service", "service_version"])
    def test_reserved_fields_cannot_be_overridden(self, buf: io.StringIO, reserved: str) -> None:
        with pytest.raises(ValueError, match="cannot override mandatory log fields"):
            log_event("inference", **{reserved: "SPOOFED"})  # type: ignore[arg-type]

    def test_raises_runtime_error_when_not_configured(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(_logging_module, "_config", None)
        with pytest.raises(RuntimeError, match="logging not configured"):
            log_event("system")
