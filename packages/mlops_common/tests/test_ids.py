"""Tests for mlops_common.ids — pure identity and bucketing functions."""

from __future__ import annotations

import re
from collections import Counter

import pytest

from mlops_common.ids import hash_user_id, new_request_id, variant_bucket


class TestNewRequestId:
    def test_returns_uuid4_string(self) -> None:
        rid = new_request_id()
        assert re.fullmatch(
            r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", rid
        )

    def test_returns_unique_values(self) -> None:
        ids = {new_request_id() for _ in range(1000)}
        assert len(ids) == 1000


class TestHashUserId:
    def test_returns_sha256_prefixed_hex(self) -> None:
        h = hash_user_id("u_8341")
        assert h.startswith("sha256:")
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", h)

    def test_is_deterministic(self) -> None:
        assert hash_user_id("u_8341") == hash_user_id("u_8341")

    def test_different_inputs_yield_different_hashes(self) -> None:
        assert hash_user_id("u_a") != hash_user_id("u_b")

    def test_empty_string_is_handled(self) -> None:
        h = hash_user_id("")
        assert h.startswith("sha256:")


class TestVariantBucket:
    EXPERIMENT_ID = "legal-rag-ab"

    def test_bucket_is_in_range_0_to_99(self) -> None:
        for i in range(100):
            b = variant_bucket(f"u_{i}", self.EXPERIMENT_ID)
            assert 0 <= b < 100

    def test_same_input_returns_same_bucket(self) -> None:
        b1 = variant_bucket("u_8341", self.EXPERIMENT_ID)
        b2 = variant_bucket("u_8341", self.EXPERIMENT_ID)
        assert b1 == b2

    def test_different_experiments_produce_different_buckets(self) -> None:
        users = [f"u_{i}" for i in range(50)]
        buckets_exp1 = [variant_bucket(u, "exp-A") for u in users]
        buckets_exp2 = [variant_bucket(u, "exp-B") for u in users]
        assert buckets_exp1 != buckets_exp2

    def test_distribution_is_approximately_uniform(self) -> None:
        # Over 10k synthetic users, no decile should have < 5% or > 15%.
        users = [f"u_{i}" for i in range(10_000)]
        deciles = Counter(variant_bucket(u, self.EXPERIMENT_ID) // 10 for u in users)
        for d in range(10):
            share = deciles[d] / 10_000
            assert 0.05 < share < 0.15, f"decile {d} has share {share:.3f}"

    def test_empty_user_id_is_handled(self) -> None:
        b = variant_bucket("", self.EXPERIMENT_ID)
        assert 0 <= b < 100


@pytest.mark.parametrize("user_id", ["u_a", "user-with-dash", "user.with.dot", "🦀"])
def test_hash_user_id_handles_unicode_and_punctuation(user_id: str) -> None:
    h = hash_user_id(user_id)
    assert h.startswith("sha256:")
