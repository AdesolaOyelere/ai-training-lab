"""Run every scripted scenario and grade its trajectory against expectations."""
from __future__ import annotations

from scenarios import SCENARIOS
from simulator import naive_always_retry, retry_with_budget, simulate


def run_eval(scenarios: list[dict] | None = None) -> dict:
    scenarios = SCENARIOS if scenarios is None else scenarios
    items = []
    n_matched = 0
    n_needed_retry = 0
    n_recovered = 0

    for s in scenarios:
        policy = retry_with_budget(s["budget"]) if s["policy"] == "reference" else naive_always_retry
        result = simulate(s["outcomes"], policy)
        matched = (
            result.succeeded == s["expect_succeeded"]
            and result.gave_up == s["expect_gave_up"]
            and result.looped_forever == s["expect_looped_forever"]
        )
        n_matched += matched

        needed_retry = s["outcomes"][0] != "success"
        n_needed_retry += needed_retry
        n_recovered += needed_retry and result.succeeded

        items.append({
            "id": s["id"],
            "policy": s["policy"],
            "succeeded": result.succeeded,
            "gave_up": result.gave_up,
            "looped_forever": result.looped_forever,
            "n_attempts": result.n_attempts,
            "recovered_after": result.recovered_after,
            "matched": matched,
        })

    n = len(scenarios)
    return {
        "n_scenarios": n,
        "label_match_rate": round(n_matched / n, 4) if n else 0.0,
        "recovery_rate": round(n_recovered / n_needed_retry, 4) if n_needed_retry else None,
        "n_needed_retry": n_needed_retry,
        "n_looped_forever": sum(1 for it in items if it["looped_forever"]),
        "items": items,
    }
