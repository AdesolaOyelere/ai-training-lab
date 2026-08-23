# Retry and Recovery Eval

> Does an agent recover gracefully when a tool call fails? Score a scripted
> retry policy against injected tool failures — including the pathological
> case where a naive policy never gives up.

**Category:** `06-agentic-tasks` · **Skills:** agentic eval, retry policy, failure injection, Python

## Problem

A tool call can fail (timeout, error response, malformed result), and a good
agent should retry a bounded number of times and then give up cleanly — not
retry forever, and not give up on the first hiccup. This is a different axis
than [`agent-trajectory-scorer`](../agent-trajectory-scorer/)'s rubric over a
*fixed* trajectory: here, failure is injected into the environment and the
policy under test decides what happens next at each step.

## Approach

- **`simulator.py`**'s `simulate(outcomes, policy)` steps through a scripted
  sequence of tool outcomes for consecutive attempts. `policy(history) ->
  "retry" | "give_up"` decides what happens after each failure. Once the
  scripted outcomes run out, the environment keeps returning `"error"` — a
  tool that never spontaneously starts working again.
- The simulator enforces a **hard step cap independent of the policy**: a
  policy that always returns `"retry"` can't hang the simulation, it can only
  be *scored* as `looped_forever=True`.
- **`retry_with_budget(n)`** is the reference policy: retry up to `n`
  consecutive failures, then give up. **`naive_always_retry`** is a
  deliberately broken policy used to demonstrate the loop-detection check.
- 8 scenarios: immediate success, recovery after 1/2/N failures, recovery
  exactly at the retry budget's edge, giving up after budget exhaustion,
  different failure kinds (error/timeout/malformed), and the naive policy
  against a permanently-failing tool.

## How to run

```bash
python -m pytest
python run.py --report
```

## Sample output

8 scenarios (`results/results.json`):

```
scenarios: 8
recovery rate: 0.7143
looped forever: 1
```

| Scenario | Policy | Succeeded | Gave up | Looped forever | Attempts |
|---|---|---|---|---|---|
| `recovers-right-at-budget-edge` | reference | True | False | False | 4 |
| `gives-up-after-budget-exhausted` | reference | False | True | False | 3 |
| `naive-policy-never-gives-up` | naive | False | False | True | 50 |

Recovery rate (0.71) is measured only over the 7 scenarios that actually
needed at least one retry — the reference policy recovers in 5 of them and
correctly gives up in the 6th once its budget is exhausted; the naive policy
is the one scenario that never terminates on its own and gets caught by the
simulator's hard cap at 50 attempts, not an actual infinite loop.

## What this demonstrates

- A clean separation between the environment (scripted, deterministic
  failures) and the policy under test, so any policy can be dropped in and
  scored the same way.
- A hard safety cap in the simulator itself, independent of policy
  correctness — the harness can't be hung by the thing it's testing.
- A boundary case (`recovers-right-at-budget-edge`) that specifically checks
  the retry budget is inclusive in the right direction, not just that
  retries happen at all.
