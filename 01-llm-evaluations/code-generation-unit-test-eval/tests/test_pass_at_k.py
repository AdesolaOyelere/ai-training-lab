"""Unit tests for the unbiased pass@k estimator.

The formula is the load-bearing part of the eval (it is what turns raw
pass/fail counts into the standard code-eval metric), so it gets direct
coverage against known closed-form values and edge cases.
"""
import pytest
from pass_at_k import mean_pass_at_k, pass_at_k


def test_k_equals_n_is_certain_if_any_sample_passed():
    # Selecting all n samples always includes every correct one.
    assert pass_at_k(5, 1, 5) == 1.0
    assert pass_at_k(5, 5, 5) == 1.0


def test_zero_correct_is_always_zero():
    assert pass_at_k(5, 0, 1) == 0.0
    assert pass_at_k(5, 0, 5) == 0.0


def test_all_correct_is_always_one():
    assert pass_at_k(5, 5, 1) == 1.0
    assert pass_at_k(5, 5, 3) == 1.0


def test_k_equals_1_matches_simple_fraction():
    # With k=1, pass@1 reduces to the naive c/n fraction.
    assert pass_at_k(5, 1, 1) == pytest.approx(0.2)
    assert pass_at_k(10, 3, 1) == pytest.approx(0.3)


def test_more_correct_never_lowers_the_score():
    scores = [pass_at_k(10, c, 3) for c in range(0, 11)]
    assert scores == sorted(scores)


def test_invalid_c_or_k_raises():
    with pytest.raises(ValueError):
        pass_at_k(5, 6, 1)  # c > n
    with pytest.raises(ValueError):
        pass_at_k(5, -1, 1)  # c < 0
    with pytest.raises(ValueError):
        pass_at_k(5, 2, 0)  # k < 1
    with pytest.raises(ValueError):
        pass_at_k(5, 2, 6)  # k > n


def test_mean_pass_at_k_averages_across_problems():
    # Problem A: 5/5 correct -> 1.0. Problem B: 0/5 correct -> 0.0.
    assert mean_pass_at_k([(5, 5), (5, 0)], k=1) == pytest.approx(0.5)


def test_mean_pass_at_k_empty_is_zero():
    assert mean_pass_at_k([], k=1) == 0.0
