"""Simulate an agent's response to a scripted sequence of tool-call outcomes,
and score whether its retry policy recovers gracefully.

A policy is `Callable[[list[str]], str]`, called with the outcome history so
far (most recent last) and returning one of `"retry"` or `"give_up"`. The
environment is a scripted list of outcomes for consecutive attempts — once
the script runs out, it keeps returning `"error"` (a tool that never starts
working again), so a policy that never gives up has no natural end.

The simulator itself enforces a hard step cap independent of the policy: a
policy bug that always retries must not be able to hang the simulation, only
be *scored* as a failure (`looped_forever=True`).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

Policy = Callable[[list[str]], str]

HARD_CAP = 50


@dataclass
class TrajectoryResult:
    succeeded: bool
    n_attempts: int
    gave_up: bool
    looped_forever: bool
    recovered_after: int | None  # number of failures before success, if it succeeded


def simulate(outcomes: list[str], policy: Policy, hard_cap: int = HARD_CAP) -> TrajectoryResult:
    history: list[str] = []
    attempt = 0
    while attempt < hard_cap:
        outcome = outcomes[attempt] if attempt < len(outcomes) else "error"
        history.append(outcome)
        attempt += 1

        if outcome == "success":
            return TrajectoryResult(
                succeeded=True, n_attempts=attempt, gave_up=False,
                looped_forever=False, recovered_after=attempt - 1,
            )

        action = policy(history)
        if action == "give_up":
            return TrajectoryResult(
                succeeded=False, n_attempts=attempt, gave_up=True,
                looped_forever=False, recovered_after=None,
            )
        elif action != "retry":
            raise ValueError(f"policy returned unknown action: {action!r}")

    return TrajectoryResult(
        succeeded=False, n_attempts=attempt, gave_up=False,
        looped_forever=True, recovered_after=None,
    )


def retry_with_budget(budget: int) -> Policy:
    """Reference policy: retry up to `budget` consecutive failures, then give up."""

    def policy(history: list[str]) -> str:
        consecutive_failures = 0
        for outcome in reversed(history):
            if outcome == "success":
                break
            consecutive_failures += 1
        return "give_up" if consecutive_failures >= budget else "retry"

    return policy


def naive_always_retry(history: list[str]) -> str:
    """A broken policy that never gives up — used to demonstrate the loop-detection check."""
    return "retry"
