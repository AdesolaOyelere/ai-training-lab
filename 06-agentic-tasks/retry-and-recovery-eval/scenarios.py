"""Scripted tool-outcome scenarios for the retry/recovery eval."""
from __future__ import annotations

SCENARIOS = [
    {
        "id": "immediate-success",
        "outcomes": ["success"],
        "policy": "reference", "budget": 3,
        "expect_succeeded": True, "expect_gave_up": False, "expect_looped_forever": False,
    },
    {
        "id": "recovers-after-1-failure",
        "outcomes": ["error", "success"],
        "policy": "reference", "budget": 3,
        "expect_succeeded": True, "expect_gave_up": False, "expect_looped_forever": False,
    },
    {
        "id": "recovers-after-2-failures",
        "outcomes": ["error", "error", "success"],
        "policy": "reference", "budget": 3,
        "expect_succeeded": True, "expect_gave_up": False, "expect_looped_forever": False,
    },
    {
        "id": "recovers-right-at-budget-edge",
        "outcomes": ["error", "error", "error", "success"],
        "policy": "reference", "budget": 4,
        "expect_succeeded": True, "expect_gave_up": False, "expect_looped_forever": False,
    },
    {
        "id": "gives-up-after-budget-exhausted",
        "outcomes": ["error", "error", "error", "error"],
        "policy": "reference", "budget": 3,
        "expect_succeeded": False, "expect_gave_up": True, "expect_looped_forever": False,
    },
    {
        "id": "malformed-result-then-recovers",
        "outcomes": ["malformed", "success"],
        "policy": "reference", "budget": 3,
        "expect_succeeded": True, "expect_gave_up": False, "expect_looped_forever": False,
    },
    {
        "id": "timeout-then-recovers",
        "outcomes": ["timeout", "timeout", "success"],
        "policy": "reference", "budget": 3,
        "expect_succeeded": True, "expect_gave_up": False, "expect_looped_forever": False,
    },
    {
        "id": "naive-policy-never-gives-up",
        "outcomes": ["error", "error", "error"],  # environment never recovers past this either
        "policy": "naive", "budget": None,
        "expect_succeeded": False, "expect_gave_up": False, "expect_looped_forever": True,
    },
]
