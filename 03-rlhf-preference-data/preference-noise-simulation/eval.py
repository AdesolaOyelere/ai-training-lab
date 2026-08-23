"""Measure Spearman correlation between the true and noisy-derived rankings
across several noise levels, averaging several repeats per level so a single
unlucky draw of flips doesn't dominate the result.
"""
from __future__ import annotations

import random

from noise import generate_true_preferences, inject_noise, ranked_names, spearman_correlation, win_fraction_ranking

QUALITY = {f"candidate-{i}": 100 - i * 7 for i in range(10)}
NOISE_LEVELS = [0.0, 0.1, 0.2, 0.3, 0.4]
N_REPEATS = 25
MASTER_SEED = 42


def run_eval(
    quality: dict[str, float] = QUALITY,
    noise_levels: list[float] = NOISE_LEVELS,
    n_repeats: int = N_REPEATS,
    master_seed: int = MASTER_SEED,
) -> dict:
    true_prefs = generate_true_preferences(quality)
    true_order = ranked_names(quality)
    master = random.Random(master_seed)

    rows = []
    for p in noise_levels:
        correlations = []
        for _ in range(n_repeats):
            rng = random.Random(master.randint(0, 10**9))
            noisy_prefs = inject_noise(true_prefs, p, rng)
            noisy_order = ranked_names(win_fraction_ranking(noisy_prefs))
            correlations.append(spearman_correlation(true_order, noisy_order))
        avg = sum(correlations) / len(correlations)
        rows.append({
            "noise_level": p,
            "mean_spearman_correlation": round(avg, 4),
            "n_repeats": n_repeats,
        })

    correlations_only = [r["mean_spearman_correlation"] for r in rows]
    monotonic_non_increasing = all(
        correlations_only[i] >= correlations_only[i + 1] for i in range(len(correlations_only) - 1)
    )

    return {
        "n_candidates": len(quality),
        "noise_levels": noise_levels,
        "monotonic_non_increasing": monotonic_non_increasing,
        "rows": rows,
    }
