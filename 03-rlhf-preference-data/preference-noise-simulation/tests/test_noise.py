"""Unit tests for noise injection, the win-fraction ranking estimator, and
the from-scratch Spearman correlation."""
import random

import pytest
from noise import generate_true_preferences, inject_noise, ranked_names, spearman_correlation, win_fraction_ranking


def test_generate_true_preferences_covers_every_pair_once():
    quality = {"a": 3, "b": 2, "c": 1}
    prefs = generate_true_preferences(quality)
    assert len(prefs) == 3  # C(3,2)
    pairs = {frozenset((p["a"], p["b"])) for p in prefs}
    assert pairs == {frozenset({"a", "b"}), frozenset({"a", "c"}), frozenset({"b", "c"})}


def test_generate_true_preferences_picks_the_higher_quality_winner():
    quality = {"a": 3, "b": 1}
    prefs = generate_true_preferences(quality)
    assert prefs[0]["winner"] == "a"


def test_inject_noise_with_p_zero_never_flips():
    quality = {"a": 3, "b": 2, "c": 1}
    prefs = generate_true_preferences(quality)
    noisy = inject_noise(prefs, p=0.0, rng=random.Random(0))
    assert noisy == prefs


def test_inject_noise_with_p_one_always_flips():
    quality = {"a": 3, "b": 2}
    prefs = generate_true_preferences(quality)
    noisy = inject_noise(prefs, p=1.0, rng=random.Random(0))
    assert noisy[0]["winner"] != prefs[0]["winner"]


def test_win_fraction_ranking_perfect_dominance():
    # candidate names deliberately avoid "a"/"b" — those letters are the slot labels
    # in each row's "winner" field (which side won), not candidate identities, and
    # reusing them as names here caused a real mix-up on the first pass of this test.
    prefs = [
        {"a": "top", "b": "mid", "winner": "a"},      # top beats mid
        {"a": "top", "b": "bottom", "winner": "a"},   # top beats bottom
        {"a": "mid", "b": "bottom", "winner": "a"},   # mid beats bottom
    ]
    scores = win_fraction_ranking(prefs)
    assert scores["top"] == 1.0
    assert scores["bottom"] == 0.0
    assert ranked_names(scores) == ["top", "mid", "bottom"]


def test_spearman_identical_rankings_is_one():
    order = ["a", "b", "c", "d"]
    assert spearman_correlation(order, order) == 1.0


def test_spearman_fully_reversed_ranking_is_negative_one():
    order = ["a", "b", "c", "d"]
    assert spearman_correlation(order, list(reversed(order))) == -1.0


def test_spearman_one_adjacent_swap_is_below_one_but_above_zero():
    order_a = ["a", "b", "c", "d"]
    order_b = ["b", "a", "c", "d"]
    corr = spearman_correlation(order_a, order_b)
    assert 0.0 < corr < 1.0
    assert corr == pytest.approx(0.8)  # rho = 1 - 6*sum(d^2)/(n*(n^2-1)) = 1 - 12/60


def test_spearman_mismatched_name_sets_raises():
    with pytest.raises(ValueError):
        spearman_correlation(["a", "b"], ["a", "c"])


def test_spearman_needs_at_least_two_items():
    with pytest.raises(ValueError):
        spearman_correlation(["a"], ["a"])
