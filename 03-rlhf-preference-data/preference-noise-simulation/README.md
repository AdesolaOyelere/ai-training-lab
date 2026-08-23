# Preference Noise Simulation

> How much does annotator label noise degrade a reward signal? Inject
> random preference flips at increasing rates and measure how far a
> win-fraction ranking drifts from the true one, with Spearman correlation
> implemented from scratch.

**Category:** `03-rlhf-preference-data` · **Skills:** preference data, label noise, Spearman correlation, Python

## Problem

Annotators labeling pairwise preferences ("response A is better than B")
don't agree with the true quality ordering 100% of the time. Fitting an
actual reward model on noisy preferences is expensive; before that,
it's worth knowing how sensitive a much simpler estimator — win fraction
across pairwise comparisons — is to label noise, and whether that
sensitivity is even the right shape (worse noise should mean worse
correlation, monotonically, not just "noise is bad" as an assumption).

## Approach

- **`noise.py`**'s `generate_true_preferences(quality)` produces the
  ground-truth winner for every pair from a synthetic per-candidate quality
  score. `inject_noise(preferences, p, rng)` flips each pairwise winner
  independently with probability `p`.
- **`win_fraction_ranking`** is the estimator under test: a
  Bradley-Terry-lite score per item (wins / total comparisons) computed
  directly from the noisy preferences — no gradient descent, no external
  library.
- **`spearman_correlation`** is implemented from scratch: `1 - 6*sum(d_i^2) /
  (n*(n^2-1))`, where `d_i` is each item's rank difference between two full
  orderings.
- `eval.py` runs this at five noise levels (0, 0.1, 0.2, 0.3, 0.4) over 10
  synthetic candidates, averaging 25 repeats per level (with a fixed master
  seed) so a single unlucky draw of flips doesn't dominate the result —
  correlation at one noise level, from one random draw, is noisy enough that
  a single run isn't a reliable enough signal on its own; averaging is.

## How to run

```bash
python -m pytest
python run.py --report
```

## Sample output

10 candidates, 25 repeats per noise level (`results/results.json`):

```
noise=0.0  mean_spearman=1.0
noise=0.1  mean_spearman=0.9481
noise=0.2  mean_spearman=0.8846
noise=0.3  mean_spearman=0.6887
noise=0.4  mean_spearman=0.4555
```

Correlation degrades monotonically as noise increases — confirmed by
comparing consecutive noise levels directly, not assumed. At 40% label
noise, the win-fraction ranking retains less than half its correlation with
the true ranking, which is a concrete argument for annotator quality control
on preference data: this isn't a subtle effect at realistic noise rates.

## What this demonstrates

- A from-scratch Spearman implementation, unit-tested against known cases
  (identical rankings → 1.0, fully reversed → -1.0, a single adjacent swap →
  a specific, hand-verified value), not just trusted by inspection.
- Averaging over repeated noisy draws instead of reporting a single seed's
  result — a single noise-level measurement is too high-variance to trust
  alone, verified by actually comparing single-seed runs to the averaged
  ones before committing to the averaged approach.
- A monotonicity claim checked in code (`monotonic_non_increasing`) rather
  than asserted from the shape of the numbers.
