# Code Generation Unit-Test Eval

> Score generated code against hidden unit tests in a timeout- and
> resource-limited sandbox, and report pass@k with the unbiased estimator
> from the Codex paper — not the naive, high-variance "any of k passed"
> count.

**Category:** `01-llm-evaluations` · **Skills:** code eval, pass@k, sandboxing, statistics, Python

## Problem

Evaluating whether a model can write correct code means running its output
against tests it never saw, and doing that safely: a candidate can be
malformed, infinite-loop, or blow up memory, and none of that should be able
to take down the eval harness itself. Reporting the result also needs care —
drawing k samples and checking "did any pass" is a biased, high-variance
estimate of the underlying pass rate.

## Approach

- **`sandbox.py`** runs each candidate as a separate subprocess (`python -I`,
  isolated from user/site config) with a wall-clock timeout and, on POSIX,
  CPU-time and address-space `RLIMIT`s. A hang, crash, or resource blowup in
  the candidate is contained and reported as a fail, never propagated.
- **`pass_at_k.py`** implements the closed-form unbiased estimator: draw
  `n >= k` samples per problem, count how many pass (`c`), and compute
  `1 - C(n-c, k) / C(n, k)` — the probability that a random k-subset of the
  n samples contains at least one pass.
- **`eval.py`** ties them together: load problems (prompt, hidden test,
  canonical solution, candidate samples) from `dataset.jsonl`, run every
  candidate through the sandbox, and aggregate into pass@k.
- **`dataset.jsonl`** has 5 small problems, each with 5 committed candidate
  solutions — a deliberate mix of correct implementations (different
  approaches: iterative, recursive, two-pointer) and realistic bugs (off-by-one
  bounds, a dropped first/last digit, an unstripped case check) so pass@1 and
  pass@5 differ meaningfully instead of trivially being 0 or 1.

## How to run

```bash
python -m pytest
python run.py --k 1,5 --report   # mock candidates (offline, reproducible)
python run.py --live --k 1,5     # live Anthropic model, n fresh samples/problem
```

Set `ANTHROPIC_API_KEY` to run against a live model. Without it, the mock
provider replays the committed candidate samples.

## Sample output

5 problems, 5 candidates each (`results/results.json`):

```
pass@1: 0.68
pass@5: 1.0
```

| Problem | n | passed | pass@1 | pass@5 |
|---|---|---|---|---|
| `sum_digits` | 5 | 3 | 0.600 | 1.000 |
| `is_palindrome` | 5 | 3 | 0.600 | 1.000 |
| `two_sum` | 5 | 3 | 0.600 | 1.000 |
| `flatten` | 5 | 4 | 0.800 | 1.000 |
| `is_prime` | 5 | 4 | 0.800 | 1.000 |

pass@5 hits 1.0 across the board because every problem has at least one
correct candidate among its 5 — with n == k, pass@k is 1.0 as soon as c >= 1.
pass@1 is the more honest single-sample signal, and it's exactly the
per-problem correct fraction (`c/n`), which the estimator formula reduces to
at k=1.

## What this demonstrates

- A sandboxed executor for untrusted, model-generated code: subprocess
  isolation, wall-clock timeout, and POSIX resource limits, with each failure
  mode (syntax error, wrong answer, infinite loop) under direct test.
- The unbiased pass@k estimator implemented and unit-tested against known
  closed-form values, not just eyeballed against sample output.
- A small, honest dataset where the "bugs" are real implementation mistakes
  (verified by actually executing every candidate, not asserted by hand).
