# Pairwise Model Comparison Arena

> Turn a log of pairwise win/loss/tie judgments — from an LLM judge or human
> raters — into Elo ratings and a leaderboard, deterministic given the
> judgment order.

**Category:** `01-llm-evaluations` · **Skills:** Elo rating, pairwise comparison, leaderboard, Python

## Problem

[`llm-as-judge-harness`](../llm-as-judge-harness/) in this repo produces
individual debiased pairwise verdicts; turning a *log* of those verdicts
across many candidates into one ranked leaderboard is a separate aggregation
step — the standard approach (used by LMSYS Chatbot Arena and others) is
Elo, the same rating system chess uses.

## Approach

- **`elo.py`** implements the standard Elo update: `expected_score(a, b)` is
  the logistic win probability from the rating gap, and `update_ratings`
  moves both ratings toward the observed outcome, scaled by `k`. A tie counts
  as `score_a = 0.5`.
- **`compute_elo(judgments)`** processes a judgment log — `{"a": name, "b":
  name, "winner": "a"|"b"|"tie"}` — strictly in list order, so the same log
  always produces the same ratings; unseen candidates start at a shared
  initial rating (1500 by default).
- **`leaderboard(ratings)`** sorts descending, breaking ties by name for a
  fully deterministic order.
- **`judgments.jsonl`** is a synthetic 40-judgment round-robin among 5
  candidates (4 games per pair, alternating who's listed as `a` so position
  isn't confounded with skill) generated from fixed "true skill" values with
  a seeded Bradley-Terry win-probability model — the Elo estimator itself
  never sees those true skills, only the resulting win/loss outcomes.

## How to run

```bash
python -m pytest
python run.py --report
```

## Sample output

40 judgments among 5 synthetic candidates (`results/results.json`):

```
1. model-a  1575.2
2. model-c  1554.7
3. model-b  1485.5
4. model-d  1468.8
5. model-e  1415.8
```

The candidates were generated with true skill ordering a > b > c > d > e.
Elo recovers the top (`model-a`) and bottom (`model-e`) correctly, but with
only 4 games per pair, `model-c` (true rank 3) outranks `model-b` (true rank
2) — sampling noise at this game count is enough to invert a middle-of-the-pack
ranking. `model-a` itself isn't even undefeated (11 wins, 5 losses across the
log) — it's ranked first because it wins more *and* wins against stronger
opponents, not because Elo requires a perfect record.

## What this demonstrates

- A from-scratch, correctly-implemented Elo system (expected score,
  zero-sum update, tie handling) rather than a black-box library call.
- A correctness invariant verified directly: a candidate that wins every
  judgment against everyone else always ends up strictly highest-rated,
  tested against a hand-built all-wins scenario separate from the noisy
  synthetic demo data.
- An honest account of Elo's small-sample noise: it recovers the extremes
  reliably and can still invert a middle ranking at only 4 games per pair.
