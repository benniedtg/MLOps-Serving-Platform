"""Pydantic models that form the contract between services.

These models are reused by:
  - Gateway / Bento HTTP request and response bodies
  - BQ row producers (logging serializes to JSON)
  - Drift Job decision outputs
  - Reindex Job and Smoke Job event records

`model_config = ConfigDict(extra="forbid")` is set on every model so contract
drift fails loud rather than silently dropping fields.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Variant = Literal["a", "b"]
ReindexStatus = Literal["success", "probe_failed", "smoke_failed"]
Rating = Literal["up", "down"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=False)


class QueryRequest(_Strict):
    query: str = Field(min_length=1)
    top_k: int = Field(default=4, ge=1, le=50)


class QueryResponse(_Strict):
    answer: str
    sources: list[str]
    request_id: str
    variant: Variant
    embed_ms: float
    retrieve_ms: float
    generate_ms: float
    total_ms: float
    prompt_tokens: int
    completion_tokens: int
    top_score: float
    refused: bool
    generation_perplexity: float
    index_version: str
    model_variant: str


class FeedbackEvent(_Strict):
    request_id: str
    rating: Rating
    comment: str | None = None


class DriftMetric(_Strict):
    run_id: str
    ts: datetime
    psi: float
    recall_at_4: float
    recall_delta: float
    refusal_rate: float
    refusal_delta: float
    tokens_p95: float
    perplexity_mean: float
    negative_feedback_rate_a: float
    negative_feedback_delta_a: float
    feedback_n_a: int
    negative_feedback_rate_b: float
    negative_feedback_delta_b: float
    feedback_n_b: int
    reindex_recommended: bool
    lora_recommended: bool
    decision_reasons: list[str]


class ReindexEvent(_Strict):
    run_id: str
    ts: datetime
    version: str
    status: ReindexStatus


class SmokeResult(_Strict):
    ts: datetime
    variant: Variant
    recall_at_4: float
    tokens_p95: float
    error_rate: float
