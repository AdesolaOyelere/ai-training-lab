"""Unbiased pass@k estimator, from the Codex paper (Chen et al., 2021).

Naively estimating pass@k by drawing k samples per problem and checking if any
pass is a *biased, high-variance* estimator. The paper's fix: draw n >= k
samples, count how many pass (c), and compute the probability that at least
one of a random k-subset of those n samples passes, in closed form:

    pass@k = E_problems[ 1 - C(n-c, k) / C(n, k) ]

C(n-c, k) / C(n, k) is the probability that all k chosen samples land among
the (n-c) failing ones; its complement is "at least one passes."
"""
from __future__ import annotations

from math import comb


def pass_at_k(n: int, c: int, k: int) -> float:
    """Probability at least one of k samples (drawn from n, c correct) passes.

    n: total samples for the problem. c: how many of them passed. k: subset size.
    Requires 0 <= c <= n and 1 <= k <= n.
    """
    if not 0 <= c <= n:
        raise ValueError(f"c must be in [0, n]: c={c}, n={n}")
    if not 1 <= k <= n:
        raise ValueError(f"k must be in [1, n]: k={k}, n={n}")
    if n - c < k:
        return 1.0  # fewer than k failures exist, so every k-subset has a pass
    return 1.0 - comb(n - c, k) / comb(n, k)


def mean_pass_at_k(results: list[tuple[int, int]], k: int) -> float:
    """Average pass@k over problems, each given as (n, c)."""
    if not results:
        return 0.0
    return sum(pass_at_k(n, c, k) for n, c in results) / len(results)
