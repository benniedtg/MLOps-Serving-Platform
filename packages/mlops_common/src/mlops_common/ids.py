"""Pure identity and bucketing functions.

These are reused across gateway, bento, and jobs. They must be deterministic
and have no side effects so request reconstruction is reliable.
"""

from __future__ import annotations

import hashlib
import uuid


def new_request_id() -> str:
    """Return a fresh uuid4 string in canonical form (8-4-4-4-12 hex)."""
    return str(uuid.uuid4())


def hash_user_id(user_id: str) -> str:
    """Return sha256:<hex> for a user id. Raw user_id is never persisted."""
    digest = hashlib.sha256(user_id.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def variant_bucket(user_id: str, experiment_id: str) -> int:
    """Return a stable bucket in [0, 100) for (user_id, experiment_id)."""
    payload = f"{user_id}:{experiment_id}".encode("utf-8")
    digest = hashlib.sha256(payload).digest()
    return int.from_bytes(digest[:8], "big") % 100
