# Constraint Satisfaction Puzzles

> A general backtracking CSP solver — variables, domains, constraints as
> plain callables — applied to 4x4 Latin-square puzzles, with a solution
> checker that re-verifies independently of the solver's own search path.

**Category:** `09-reasoning-datasets` · **Skills:** CSP, backtracking search, algorithms, Python

## Problem

Some reasoning puzzles are small enough to brute-force by permutation (this
repo's [`logic-puzzles-with-checkers`](../logic-puzzles-with-checkers/)
enumerates all 4! = 24 orderings of 4 items and filters). A Latin-square-style
puzzle with 16 independent cells and 4 candidate values each has 4^16 ≈ 4.3
billion full assignments — permutation enumeration doesn't scale, and the
puzzle needs a real search algorithm that prunes as it goes.

## Approach

- **`csp.py`** is a generic backtracking solver: `CSP(variables, domains,
  constraints)`, where a `Constraint` names the variables it depends on and a
  `check(*values)` function. The search assigns one variable at a time and
  only evaluates a constraint once every variable it needs is assigned,
  pruning a branch the moment any becomes violated instead of waiting for a
  full assignment.
- **`verify_solution`** independently re-checks a claimed solution against
  every constraint and domain — it doesn't reuse the solver's own pruning
  path, so a bug in the search couldn't produce a wrong answer that looks
  solved without this catching it.
- **`puzzles.py`** builds a 4x4 Latin square (each row and column contains
  1-4 exactly once) as a CSP: 16 cell variables, pairwise not-equal
  constraints within each row and column, and given clue cells fixed to a
  single-value domain. Five instances: four solvable (2, 4, 4, and 8 given
  clues) and one deliberately over-constrained (two clues in the same row
  forced to the same value — no valid row can hold both).

## How to run

```bash
python -m pytest
python run.py --report
```

## Sample output

5 puzzles (`results/results.json`):

```
puzzles: 5
accuracy: 1.0
```

| Puzzle | Clues | Solved | Verified | Time (ms) |
|---|---|---|---|---|
| `easy-one-clue-per-row` | 4 | True | True | 0.589 |
| `diagonal-and-corner` | 4 | True | True | 1.085 |
| `sparse-two-clues` | 2 | True | True | 0.797 |
| `dense-eight-clues` | 8 | True | True | 0.774 |
| `unsolvable-row-conflict` | 2 | False | — | 0.017 |

Every solvable puzzle is found and independently re-verified in under 1.1ms;
the unsolvable one is correctly rejected in 0.017ms rather than hanging or
raising — the solver notices the row conflict on the second variable it
tries to assign, long before it would ever reach a full assignment.

## What this demonstrates

- A reusable search algorithm (backtracking with constraint pruning), not a
  brute-force filter — the right tool once the search space is too large to
  enumerate, as it already is at 16 variables.
- A solution checker that's structurally independent of the solver, so a
  search bug that returns a wrong "solution" would be caught rather than
  silently trusted.
- Correct handling of the unsolvable case: no hang, no crash, a fast and
  correct "no solution."
