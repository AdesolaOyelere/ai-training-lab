"""Compute Elo ratings from a pairwise judgment log.

Each judgment is {"a": name, "b": name, "winner": "a" | "b" | "tie"}. Ratings
start at a shared initial value and update with the standard Elo rule,
processed strictly in the order the judgments are given — deterministic, no
sorting or randomization, so the same log always produces the same
leaderboard.
"""
from __future__ import annotations

INITIAL_RATING = 1500.0
DEFAULT_K = 32.0


def expected_score(rating_a: float, rating_b: float) -> float:
    """Probability `a` beats `b`, per the standard Elo logistic curve."""
    return 1.0 / (1.0 + 10 ** ((rating_b - rating_a) / 400.0))


def update_ratings(rating_a: float, rating_b: float, score_a: float, k: float = DEFAULT_K) -> tuple[float, float]:
    """score_a: 1.0 for an a-win, 0.0 for a b-win, 0.5 for a tie."""
    expected_a = expected_score(rating_a, rating_b)
    new_a = rating_a + k * (score_a - expected_a)
    new_b = rating_b + k * ((1.0 - score_a) - (1.0 - expected_a))
    return new_a, new_b


def compute_elo(
    judgments: list[dict], initial_rating: float = INITIAL_RATING, k: float = DEFAULT_K
) -> dict[str, float]:
    ratings: dict[str, float] = {}
    for j in judgments:
        a, b, winner = j["a"], j["b"], j["winner"]
        ratings.setdefault(a, initial_rating)
        ratings.setdefault(b, initial_rating)
        score_a = 1.0 if winner == "a" else 0.0 if winner == "b" else 0.5
        ratings[a], ratings[b] = update_ratings(ratings[a], ratings[b], score_a, k)
    return ratings


def leaderboard(ratings: dict[str, float]) -> list[tuple[str, float]]:
    """Sorted by rating descending; ties broken by name ascending for determinism."""
    return sorted(ratings.items(), key=lambda kv: (-kv[1], kv[0]))
