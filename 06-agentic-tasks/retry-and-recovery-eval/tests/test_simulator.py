"""Unit tests for the retry/recovery simulator and reference policy."""
from simulator import naive_always_retry, retry_with_budget, simulate


def test_immediate_success_needs_no_retry():
    result = simulate(["success"], retry_with_budget(3))
    assert result.succeeded
    assert result.n_attempts == 1
    assert result.recovered_after == 0


def test_recovers_after_failures_within_budget():
    result = simulate(["error", "error", "success"], retry_with_budget(3))
    assert result.succeeded
    assert result.n_attempts == 3
    assert result.recovered_after == 2


def test_gives_up_exactly_at_budget_not_before_or_after():
    # budget=2: two consecutive failures should trigger give_up on the second one,
    # before a third attempt is ever made.
    result = simulate(["error", "error", "success"], retry_with_budget(2))
    assert not result.succeeded
    assert result.gave_up
    assert result.n_attempts == 2


def test_budget_of_exactly_enough_retries_still_recovers():
    result = simulate(["error", "error", "error", "success"], retry_with_budget(4))
    assert result.succeeded
    assert result.n_attempts == 4


def test_environment_keeps_failing_past_scripted_outcomes():
    # only 1 scripted outcome; the simulator must keep treating further attempts
    # as failures rather than indexing off the end of the list.
    result = simulate(["error"], retry_with_budget(2))
    assert not result.succeeded
    assert result.gave_up
    assert result.n_attempts == 2


def test_naive_policy_that_never_gives_up_is_caught_by_the_hard_cap():
    result = simulate(["error"], naive_always_retry, hard_cap=10)
    assert not result.succeeded
    assert not result.gave_up
    assert result.looped_forever
    assert result.n_attempts == 10  # capped, not actually infinite


def test_unknown_policy_action_raises():
    import pytest

    def bad_policy(history):
        return "explode"

    with pytest.raises(ValueError):
        simulate(["error", "error"], bad_policy)


def test_different_failure_types_all_trigger_retry_logic():
    for failure_kind in ("error", "timeout", "malformed"):
        result = simulate([failure_kind, "success"], retry_with_budget(3))
        assert result.succeeded
        assert result.n_attempts == 2
