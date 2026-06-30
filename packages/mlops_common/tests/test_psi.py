"""Tests for mlops_common.psi — PSI via cluster-assignment.

Five tests covering the failure modes of naive PSI implementations,
matching spec §11.5 (Tests A-E).
"""

from __future__ import annotations

from pathlib import Path
from typing import cast

import numpy as np
import pytest

from mlops_common.psi import compute_psi_cluster, psi_from_distributions

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module")
def baseline() -> np.ndarray:
    return cast(np.ndarray, np.load(FIXTURES / "baseline_embeds.npy"))


class TestA_Textbook:
    """Known categorical distributions → hand-computed PSI."""

    def test_textbook_psi_value(self) -> None:
        baseline = np.array([0.5, 0.3, 0.2])
        current = np.array([0.4, 0.4, 0.2])
        # PSI = Σ (current - baseline) * ln(current / baseline)
        expected = (-0.1) * np.log(0.4 / 0.5) + 0.1 * np.log(0.4 / 0.3)
        assert psi_from_distributions(baseline, current) == pytest.approx(expected, rel=1e-4)


class TestB_Identity:
    """Distribution against itself → PSI ≈ 0."""

    def test_identity_baseline_yields_near_zero(self, baseline: np.ndarray) -> None:
        psi = compute_psi_cluster(baseline, baseline.copy(), k=20, seed=0)
        assert psi < 1e-4, f"identity PSI {psi:.6f} should be ~0"


class TestC_JitterRobustness:
    """Small Gaussian noise on embeddings should NOT trip the alert threshold."""

    @pytest.mark.parametrize("noise_scale", [0.01, 0.05])
    def test_psi_stable_under_embedding_jitter(
        self, baseline: np.ndarray, noise_scale: float
    ) -> None:
        rng = np.random.default_rng(seed=42)
        trials = 50
        psis = []
        for _ in range(trials):
            noisy = baseline + rng.normal(0, noise_scale, baseline.shape).astype("float32")
            psis.append(compute_psi_cluster(baseline, noisy, k=20, seed=0))
        p95 = float(np.percentile(psis, 95))
        assert p95 < 0.10, f"PSI too sensitive to jitter at scale={noise_scale}: p95={p95:.3f}"


class TestD_BinEdgeSensitivity:
    """Same distribution, different cluster seeds → PSI delta < 0.05."""

    def test_bin_edge_sensitivity(self, baseline: np.ndarray) -> None:
        psi_seed0 = compute_psi_cluster(baseline, baseline.copy(), k=20, seed=0)
        psi_seed1 = compute_psi_cluster(baseline, baseline.copy(), k=20, seed=1)
        assert abs(psi_seed0 - psi_seed1) < 0.05, (
            f"PSI varies with cluster seed: seed0={psi_seed0:.4f} seed1={psi_seed1:.4f}"
        )


class TestE_Directional:
    """Real drift (mean shift on 30% of dims) → PSI > 0.25 alert threshold."""

    def test_real_drift_trips_threshold(self, baseline: np.ndarray) -> None:
        rng = np.random.default_rng(seed=2026)
        n_dims = baseline.shape[1]
        shifted_dims = rng.choice(n_dims, size=int(0.3 * n_dims), replace=False)
        current = baseline.copy()
        current[:, shifted_dims] += 0.5
        psi = compute_psi_cluster(baseline, current, k=20, seed=0)
        assert psi > 0.25, f"failed to detect real drift; PSI={psi:.3f}"


class TestGuards:
    """Shape-mismatch guards must fail loud — no silent broadcasting."""

    def test_distribution_shape_mismatch_raises(self) -> None:
        with pytest.raises(ValueError, match="same shape"):
            psi_from_distributions(np.array([0.5, 0.5]), np.array([0.3, 0.3, 0.4]))

    def test_non_2d_embeddings_raise(self) -> None:
        flat = np.zeros(100, dtype="float32")
        ok = np.zeros((100, 8), dtype="float32")
        with pytest.raises(ValueError, match="2-D arrays"):
            compute_psi_cluster(flat, ok)
        with pytest.raises(ValueError, match="2-D arrays"):
            compute_psi_cluster(ok, flat)

    def test_feature_dim_mismatch_raises(self) -> None:
        b = np.zeros((100, 8), dtype="float32")
        c = np.zeros((100, 16), dtype="float32")
        with pytest.raises(ValueError, match="same feature dim"):
            compute_psi_cluster(b, c)
