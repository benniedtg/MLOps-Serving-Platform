"""Tests for mlops_common.schemas — Pydantic contract models."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from mlops_common.schemas import (
    DriftMetric,
    FeedbackEvent,
    QueryRequest,
    QueryResponse,
    ReindexEvent,
    SmokeResult,
)


class TestQueryRequest:
    def test_minimal_valid(self) -> None:
        q = QueryRequest(query="What is force majeure?")
        assert q.query == "What is force majeure?"
        assert q.top_k == 4

    def test_top_k_override(self) -> None:
        q = QueryRequest(query="x", top_k=8)
        assert q.top_k == 8

    def test_rejects_empty_query(self) -> None:
        with pytest.raises(ValidationError):
            QueryRequest(query="")

    def test_rejects_top_k_out_of_range(self) -> None:
        with pytest.raises(ValidationError):
            QueryRequest(query="x", top_k=0)
        with pytest.raises(ValidationError):
            QueryRequest(query="x", top_k=51)

    def test_extra_fields_rejected(self) -> None:
        with pytest.raises(ValidationError):
            QueryRequest.model_validate({"query": "x", "rogue": "value"})


class TestQueryResponse:
    def test_minimal_valid(self) -> None:
        r = QueryResponse(
            answer="It is...",
            sources=["doc_1", "doc_2"],
            request_id="abc",
            variant="a",
            embed_ms=12.0,
            retrieve_ms=8.0,
            generate_ms=3200.0,
            total_ms=3300.0,
            prompt_tokens=420,
            completion_tokens=180,
            top_score=0.87,
            refused=False,
            generation_perplexity=12.7,
            index_version="v20260601020000",
            model_variant="a",
        )
        assert r.variant == "a"

    def test_variant_must_be_a_or_b(self) -> None:
        with pytest.raises(ValidationError):
            QueryResponse(
                answer="x",
                sources=[],
                request_id="r",
                variant="c",  # type: ignore[arg-type]
                embed_ms=1.0,
                retrieve_ms=1.0,
                generate_ms=1.0,
                total_ms=1.0,
                prompt_tokens=1,
                completion_tokens=1,
                top_score=0.0,
                refused=False,
                generation_perplexity=1.0,
                index_version="v1",
                model_variant="c",
            )


class TestFeedbackEvent:
    def test_minimal_valid(self) -> None:
        f = FeedbackEvent(request_id="r1", rating="up")
        assert f.rating == "up"
        assert f.comment is None

    def test_rating_constrained(self) -> None:
        with pytest.raises(ValidationError):
            FeedbackEvent(request_id="r1", rating="meh")  # type: ignore[arg-type]


class TestDriftMetric:
    def test_minimal_valid(self) -> None:
        d = DriftMetric(
            run_id="run-1",
            ts=datetime.now(UTC),
            psi=0.12,
            recall_at_4=0.83,
            recall_delta=-0.01,
            refusal_rate=0.05,
            refusal_delta=0.01,
            tokens_p95=380.0,
            perplexity_mean=11.2,
            negative_feedback_rate_a=0.08,
            negative_feedback_delta_a=0.01,
            feedback_n_a=42,
            negative_feedback_rate_b=0.12,
            negative_feedback_delta_b=0.02,
            feedback_n_b=8,
            reindex_recommended=False,
            lora_recommended=False,
            decision_reasons=[],
        )
        assert d.reindex_recommended is False


class TestReindexEvent:
    def test_success_status(self) -> None:
        e = ReindexEvent(run_id="r1", ts=datetime.now(UTC), version="v20260602", status="success")
        assert e.status == "success"

    def test_status_constrained(self) -> None:
        with pytest.raises(ValidationError):
            ReindexEvent(
                run_id="r1",
                ts=datetime.now(UTC),
                version="v1",
                status="weird",  # type: ignore[arg-type]
            )


class TestSmokeResult:
    def test_minimal_valid(self) -> None:
        s = SmokeResult(
            ts=datetime.now(UTC),
            variant="a",
            recall_at_4=0.81,
            tokens_p95=400.0,
            error_rate=0.0,
        )
        assert s.variant == "a"
