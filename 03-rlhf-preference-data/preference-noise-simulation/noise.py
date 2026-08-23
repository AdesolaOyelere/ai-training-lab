"""How much does annotator label noise degrade a preference-derived ranking?

Ground-truth pairwise preferences come from a synthetic "true quality" score
per candidate. Label noise is simulated by flipping each pairwise preference
independently with probability p. A ranking is reconstructed from the noisy
preferences with a Bradley-Terry-lite estimator (each item's score is just
its win fraction across all its pairwise comparisons — a simple, dependency-
free stand-in for fitting an actual reward model), and compared to the true
ranking with Spearman rank correlation, implemented from scratch.
"""
from __future__ import annotations

import random


def generate_true_preferences(quality: dict[str, float]) -> list[dict]:
    """All pairwise ground-truth preferences implied by `quality` (no noise)."""
    names = list(quality)
    prefs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            winner = "a" if quality[a] > quality[b] else "b"
            prefs.append({"a": a, "b": b, "winner": winner})
    return prefs


def inject_noise(preferences: list[dict], p: float, rng: random.Random) -> list[dict]:
    """Return a copy of `preferences` with each winner flipped independently w.p. `p`."""
    noisy = []
    for pref in preferences:
        winner = pref["winner"]
        if rng.random() < p:
            winner = "b" if winner == "a" else "a"
        noisy.append({"a": pref["a"], "b": pref["b"], "winner": winner})
    return noisy


def win_fraction_ranking(preferences: list[dict]) -> dict[str, float]:
    """Bradley-Terry-lite: each item's score is its win fraction across its comparisons."""
    wins: dict[str, int] = {}
    totals: dict[str, int] = {}
    for pref in preferences:
        a, b, winner = pref["a"], pref["b"], pref["winner"]
        for name in (a, b):
            wins.setdefault(name, 0)
            totals.setdefault(name, 0)
        totals[a] += 1
        totals[b] += 1
        wins[a if winner == "a" else b] += 1
    return {name: wins[name] / totals[name] for name in totals}


def ranked_names(scores: dict[str, float]) -> list[str]:
    """Names sorted by score descending; ties broken by name for determinism."""
    return [name for name, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]


def spearman_correlation(ranking_a: list[str], ranking_b: list[str]) -> float:
    """Spearman rank correlation between two full orderings of the same names.

    Ranks are each name's 0-indexed position in its ordering (ties in the
    underlying scores were already broken deterministically before this is
    called), so this is the standard no-ties formula:
    rho = 1 - 6 * sum(d_i^2) / (n * (n^2 - 1)).
    """
    if set(ranking_a) != set(ranking_b):
        raise ValueError("both rankings must contain the same set of names")
    n = len(ranking_a)
    if n < 2:
        raise ValueError("need at least 2 items to correlate")
    rank_a = {name: i for i, name in enumerate(ranking_a)}
    rank_b = {name: i for i, name in enumerate(ranking_b)}
    sum_d_sq = sum((rank_a[name] - rank_b[name]) ** 2 for name in ranking_a)
    return 1 - (6 * sum_d_sq) / (n * (n**2 - 1))
