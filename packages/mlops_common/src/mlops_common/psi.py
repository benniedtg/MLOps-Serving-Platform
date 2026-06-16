"""Population Stability Index over cluster-assignment distributions.

PSI compares two distributions (baseline vs current) over a set of bins. For
dense embeddings we don't have natural bins, so we build bins by running
mini-batch k-means on the baseline once, then assign both baseline and
current embeddings to the nearest centroid. PSI is computed over the
resulting categorical distributions.

Why cluster-based rather than per-dimension histograms:
  - Per-dim histograms ignore correlations and are noisier in high dims.
  - Cluster bins are language-model-aware (k-means picks natural groupings).
  - The bin-edge sensitivity test (Test D) verifies this is not seed-fragile.

Reused by drift_job per spec §6 boundary rule (lifted to mlops_common).
"""

from __future__ import annotations

import numpy as np
from sklearn.cluster import MiniBatchKMeans

_EPS = 1e-6  # smoothing to keep ratios finite when a bin is empty


def psi_from_distributions(
    baseline: np.ndarray | list[float], current: np.ndarray | list[float]
) -> float:
    """PSI between two categorical distributions (must sum to 1, same length)."""
    b = np.asarray(baseline, dtype="float64") + _EPS
    c = np.asarray(current, dtype="float64") + _EPS
    if b.shape != c.shape:
        raise ValueError("baseline and current must have the same shape")
    return float(np.sum((c - b) * np.log(c / b)))


def compute_psi_cluster(
    baseline_embeds: np.ndarray,
    current_embeds: np.ndarray,
    *,
    k: int = 20,
    seed: int = 0,
    batch_size: int = 256,
) -> float:
    """PSI over cluster-assignment distributions.

    K-means is fit on the **baseline only**; current embeddings are assigned to
    the nearest baseline centroid. Drift in `current` therefore surfaces as
    *redistribution* across existing bins rather than as new bins. This is
    intentional (spec §5.2): it trades reactivity to genuinely new modes for
    stability of the PSI estimate over time.

    Args:
      baseline_embeds: (N_b, D) float array. Reference distribution.
      current_embeds:  (N_c, D) float array.
      k: number of cluster bins. 20 by default (spec §5.2).
      seed: RNG seed for the clusterer.
      batch_size: MiniBatchKMeans batch size. 256 is right for ~2k-row test
        fixtures; raise to 1024+ for 10k+ baselines to keep wall-time bounded.

    Returns:
      PSI scalar. Typical interpretation: <0.10 stable, 0.10-0.25 watch,
      >0.25 alert.
    """
    if baseline_embeds.ndim != 2 or current_embeds.ndim != 2:
        raise ValueError("embeddings must be 2-D arrays (N, D)")
    if baseline_embeds.shape[1] != current_embeds.shape[1]:
        raise ValueError("baseline and current must have the same feature dim")

    # n_init=3 (rather than sklearn's "auto") keeps cluster init deterministic
    # across sklearn upgrades — Test D (bin-edge sensitivity) relies on it.
    km = MiniBatchKMeans(n_clusters=k, random_state=seed, n_init=3, batch_size=batch_size)
    km.fit(baseline_embeds)

    base_labels = km.predict(baseline_embeds)
    cur_labels = km.predict(current_embeds)

    base_counts = np.bincount(base_labels, minlength=k).astype("float64")
    cur_counts = np.bincount(cur_labels, minlength=k).astype("float64")

    base_dist = base_counts / base_counts.sum()
    cur_dist = cur_counts / cur_counts.sum()

    return psi_from_distributions(base_dist, cur_dist)
