"""Structured JSON logging — the single log path used by every service.

Every line is one JSON object with mandatory fields `ts`, `service`,
`service_version`, `kind`, `level`. Cloud Logging picks these up as
jsonPayload and our BigQuery sinks split by `kind` into per-purpose tables
(spec §8.1).
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import IO, Any, Literal

LogKind = Literal["inference", "feedback", "error", "system"]
_VALID_KINDS: set[str] = {"inference", "feedback", "error", "system"}

LogLevel = Literal["info", "warn", "error"]
_VALID_LEVELS: set[str] = {"info", "warn", "error"}

# Framework-injected fields. Callers passing any of these via **fields
# would silently corrupt BQ partitioning (ts) or routing (service, kind)
# — see spec §8.1. `kind` and `level` are blocked by the function signature;
# the rest are blocked by an explicit check inside log_event.
_RESERVED_FIELDS: frozenset[str] = frozenset({"ts", "service", "service_version", "kind", "level"})


@dataclass
class LogConfig:
    service: str
    service_version: str
    stream: IO[str] = field(default_factory=lambda: sys.stdout)


_config: LogConfig | None = None


def configure(cfg: LogConfig) -> None:
    """Install the per-process log configuration. Call once at startup."""
    global _config
    _config = cfg


def _now_iso_z() -> str:
    now = datetime.now(UTC)
    return now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{now.microsecond // 1000:03d}Z"


def log_event(kind: str, *, level: LogLevel = "info", **fields: Any) -> None:
    """Emit one structured JSON log line.

    `kind` must be one of: inference, feedback, error, system.
    Extra kwargs are merged into the JSON payload.
    Raises TypeError on values that aren't JSON-serializable.
    """
    if kind not in _VALID_KINDS:
        raise ValueError(f"unknown log kind {kind!r}; expected one of {sorted(_VALID_KINDS)}")
    if level not in _VALID_LEVELS:
        raise ValueError(f"unknown log level {level!r}; expected one of {sorted(_VALID_LEVELS)}")
    collisions = _RESERVED_FIELDS.intersection(fields)
    if collisions:
        raise ValueError(f"cannot override mandatory log fields: {sorted(collisions)}")
    if _config is None:
        raise RuntimeError("logging not configured; call mlops_common.logging.configure() first")
    payload: dict[str, Any] = {
        "ts": _now_iso_z(),
        "service": _config.service,
        "service_version": _config.service_version,
        "kind": kind,
        "level": level,
        **fields,
    }
    line = json.dumps(payload, default=_strict_default)
    _config.stream.write(line + "\n")
    _config.stream.flush()


def _strict_default(obj: Any) -> Any:
    raise TypeError(f"object of type {type(obj).__name__} is not JSON serializable")
